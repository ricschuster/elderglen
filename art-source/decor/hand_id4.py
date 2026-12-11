"""ID4a (note 115): fire loop frames for the four approved fire pieces.

The owner approved decor batch 1 (ID3, ID3b) and ruled "Fire needs animation" (2026-12-10). These
lights burn all the time, so their loops always play. They reuse the machine working loop system
(IR16w-A): the same sheet layout (frame 0 the approved still), the same loop table format and the
same tile hash phase and speed in `src/core/machineloop.ts`.

Each frame is typed by hand, one character per pixel, as whole cell rows (0 to 31) that replace
the still's rows; every other row is the still. Only the flame changes (and a fire light pixel on
the campfire's embers); outline, base and height never move. The script asserts that per frame.

    python3 art-source/decor/hand_id4.py [--export] [--review]

`--export` writes `art/placed/placed-decor-working.png` and `.json` (16x32 cells, 16 to a row,
names `light-<id>-work-<n>`) and `src/content/decor-loops.json` (the machine-loops.json format),
the fire loops first and then the ID6 lamp and gourd loops from `hand_id6.py`.
`--review` writes `art-source/build/review/id4-fire.gif` (the four at 4x beside the player on a
light floor at real timing, each on its own tile phase, and a 1x strip on grass) and
`art-source/build/review/id4-fire-frames.png` (every frame at 8x, one row per piece).
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id3 as h3  # noqa: E402

sys.path.insert(0, os.path.join(HERE, "..", "placed-machines", "redraw"))
import draw_machines_tall as dt  # noqa: E402
import hand_keg_c14 as hk  # noqa: E402
import review_shadow as rs  # noqa: E402
import shapes_ir16w as w  # noqa: E402

px = dt.px
OUT = os.path.join(dt.ROOT, "art", "placed", "placed-decor-working")
LOOPS = os.path.join(dt.ROOT, "src", "content", "decor-loops.json")
GIF = os.path.join(dt.ROOT, "art-source", "build", "review", "id4-fire.gif")
FRAMES_PNG = os.path.join(dt.ROOT, "art-source", "build", "review", "id4-fire-frames.png")

FLAME = set("R#&%Y@")
GLOW = {("d", "e")}  # still char -> frame char allowed off the flame: embers flaring
RISE = 2  # a tongue may reach at most this many rows above the still's top

# Frames 1.. as {cell row: row}. Frame 0 is the still from hand_id3.
TORCH = [
    {  # 1 the tongue leans further right and stretches a row, the lick folds in
        20: ".........R......",
        21: "........#&......",
        22: ".......#%#......",
        23: "......#&%#......",
        25: ".....#Y@%&......",
    },
    {  # 2 it ducks a row; the left lick stands up, lower and dark
        21: "................",
        22: "........R.......",
        23: ".....#.#&#......",
        24: ".....#&%Y#......",
    },
    {  # 3 the tongue swings back to the middle, the lick merges
        21: ".......R........",
        22: "......#&#.......",
        23: ".....#&%#.......",
        25: ".....#Y@%&......",
    },
    {  # 4 a tall thin flick, no red
        20: "........#.......",
        21: "........#.......",
        22: ".......#&#......",
        23: "......#&%#......",
    },
]

CAMPFIRE = [
    {  # 1 the tongue stretches up and a red lick peels off right
        19: "........R.......",
        20: "........#R......",
        21: ".......#&#......",
        22: "......#&%&#.....",
        23: "......#&Y%&#.OO.",
        24: ".OO.OO#%YY%#OH4O",
    },
    {  # 2 it ducks; a red lick on the right, the core slides right
        20: "................",
        21: ".........R......",
        22: "......#.#&#R....",
        25: "OH4ODe#&Y@%#O43O",
        26: "O43Otu&Y@Y%edOO.",
    },
    {  # 3 a hard lean right, the tongue over the right log
        20: "..........R.....",
        21: ".........#&.....",
        22: ".......#.#%#....",
    },
    {  # 4 a low breath; the embers flare
        20: "................",
        21: "........R.......",
        22: ".......#&#......",
        27: ".OOOdeeedOOOddd.",
    },
    {  # 5 a flick up with licks both sides, red only on the right one
        20: "........R.......",
        21: "........#&R.....",
        22: "......#.#%#.....",
    },
]

FIRE_WOOD = [
    {  # 1 the tongue sways left and stretches; the left lick sinks to a stub, no red
        7: ".......R........",
        8: ".......#........",
        9: ".......#&.......",
        10: "......#%&#......",
        11: "....#.#&%&#.....",
    },
    {  # 2 shorter, leaning right; a low dark stub on the left, the core spreads
        8: "................",
        9: ".........R......",
        10: "........#&#.....",
        11: "...#...#%&&#....",
        14: ".OHd#@@YY%%#d3O.",
    },
    {  # 3 leaning right, one red tip; the left lick low and dark
        8: "..........R.....",
        9: ".........#&.....",
        10: "........#&%#....",
        11: "....#&.#%Y&#....",
    },
    {  # 4 low and broad, the tongue left of centre
        8: "................",
        9: "................",
        10: ".......R........",
        11: ".....#&#%&#.#...",
        12: "...#&%#&Y%&&#...",
    },
]

FIRE_STONE = [
    {  # 1 the tongue stretches up, the right lick drops to a dark stub
        7: ".......R........",
        8: ".......#........",
        9: "......#&#.......",
        10: "......#&%#......",
        11: ".....#&%Y#..#&..",
    },
    {  # 2 the main tongue ducks, the right lick takes over and carries the red
        8: "................",
        9: "...........R....",
        10: "........#..#&...",
        11: ".....#&%&#.#&...",
        12: ".....#%YY%&&%#..",
        14: "OLBd#@YYY%%#dbwO",
    },
    {  # 3 a lean right, the two tongues touch; red on the main tip only
        8: ".........R......",
        9: "........#&......",
        10: ".......#&%#.#...",
        11: ".....#&%Y%##&...",
    },
    {  # 4 low; the right lick small and dark
        8: "................",
        9: ".......R........",
        10: "......#&#.......",
        11: ".....#&%Y#.#&...",
    },
]

# id: (still name in hand_id3, frame edits, play order, ms per played frame, sparks or None).
# Orders differ per piece and the loops differ in length, so no two pieces pulse together even
# before the tile phase. Sparks: (spawn points in cell pixels, every ms); size 1, short life.
SPARK = dict(kind="spark", size=1, rise=10, life=500, colour=("wall", 5))
PIECES = {
    "torch": ("light-torch", TORCH, [0, 1, 4, 3, 2, 3], [120, 90, 140, 80, 110, 100], None),
    "campfire": ("light-campfire", CAMPFIRE, [0, 3, 1, 5, 2, 4, 1],
                 [130, 90, 110, 80, 150, 100, 90], ([(8, 18), (10, 19)], 700)),
    "wood-brazier": ("light-wood-brazier", FIRE_WOOD, [0, 2, 4, 3, 1, 3],
                     [110, 140, 90, 120, 80, 130], ([(9, 6), (5, 8)], 900)),
    "stone-brazier": ("light-stone-brazier", FIRE_STONE, [0, 4, 2, 3, 1, 2],
                      [140, 80, 120, 100, 90, 160], ([(8, 6), (12, 8)], 1100)),
}

# Owner, 2026-12-10: "a tad fast". Every frame is held 1.3 times longer (about 105 to 210 ms).
SLOW = 1.3
PIECES = {k: (n, e, o, [round(d * SLOW / 5) * 5 for d in ds], sp)
          for k, (n, e, o, ds, sp) in PIECES.items()}


def still_grid(name):
    rows, _ = h3.PIECES[name]
    return ["." * dt.W] * (dt.H - len(rows)) + rows


def top(grid):
    return next(y for y, r in enumerate(grid) if r.strip("."))


def flame_connected(grid):
    """Every flame pixel joins the flame mass (8-neighbour), so no pixel floats."""
    cells = {(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if c in FLAME}
    if not cells:
        return True
    seen, stack = set(), [max(cells, key=lambda p: p[1])]
    while stack:
        p = stack.pop()
        if p in seen:
            continue
        seen.add(p)
        x, y = p
        stack += [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                  if (x + dx, y + dy) in cells]
    return seen == cells


def frames_of(pid):
    name, edits, order, durs, _ = PIECES[pid]
    still = still_grid(name)
    out = [still]
    for i, e in enumerate(edits, 1):
        g = list(still)
        for y, row in e.items():
            assert len(row) == dt.W, (pid, i, y, row)
            g[y] = row
        for y in range(dt.H):
            for x in range(dt.W):
                a, b = still[y][x], g[y][x]
                if a == b:
                    continue
                ok = (a in FLAME or a == ".") and (b in FLAME or b == ".")
                assert ok or (a, b) in GLOW, (pid, i, y, x, a, b)
        assert top(g) >= top(still) - RISE, (pid, i, "rises too high")
        assert flame_connected(g), (pid, i, "a flame pixel floats")
        assert g != out[-1] and g not in out, (pid, i, "repeats a frame")
        out.append(g)
    assert 4 <= len(out) <= 6, pid
    assert len(order) == len(durs) and sorted(set(order)) == list(range(len(out))), pid
    assert all(order[k] != order[(k + 1) % len(order)] for k in range(len(order))), pid
    assert all(100 <= d <= 210 for d in durs) and len(set(durs)) > 2, pid
    return out


def built():
    out = {}
    for pid, (name, *_rest) in PIECES.items():
        _, key = h3.PIECES[name]
        fr = [h3.build(g, key) for g in frames_of(pid)]
        assert np.array_equal(fr[0], h3.build(h3.PIECES[name][0], key)), pid  # frame 0 = still
        out[pid] = fr
    return out


def loop_ms(pid):
    return sum(PIECES[pid][3])


def frame_at(fr, pid, local):
    t = local % loop_ms(pid)
    _, _, order, durs, _ = PIECES[pid]
    for i, d in zip(order, durs):
        if t < d:
            return fr[i]
        t -= d
    return fr[order[-1]]


def spark_spec(pid, pal):
    sp = PIECES[pid][4]
    if not sp:
        return None
    spawn, every = sp
    q = {k: v for k, v in SPARK.items() if k != "colour"}
    q["every"] = every
    q["colour"] = [int(c) for c in pal[dt.I(*SPARK["colour"])][:3]]
    q["spawn"] = [list(p) for p in spawn]
    return q


def sparks(d, q, t, x0, y0, k):
    """Sparks alive at local time t, as machineloop's particleAt: one born every `every` ms."""
    if not q:
        return
    for i in range(math.floor((t - q["life"]) / q["every"]) + 1, math.floor(t / q["every"]) + 1):
        age = t - i * q["every"]
        if not 0 <= age < q["life"] or i < 0:
            continue
        sx, sy = q["spawn"][i % len(q["spawn"])]
        y = sy - round(q["rise"] * age / q["life"])
        d.rectangle((x0 + sx * k, y0 + y * k, x0 + (sx + 1) * k - 1, y0 + (y + 1) * k - 1),
                    fill=tuple(q["colour"]))


def loop_table(b, pal):
    return {pid: dict(frames=len(fr), order=PIECES[pid][2], durs=PIECES[pid][3], cellWidth=dt.W,
                      particles=spark_spec(pid, pal)) for pid, fr in b.items()}


def export(b, loops):
    """Writes the light sheet and loop table for every piece in `b` (fire first, then ID6)."""
    cells, names = [], []
    for pid, fr in b.items():
        for i, a in enumerate(fr):
            cells.append(a)
            names.append(f"light-{pid}-work-{i}")
    pal = px.variant_palette("home")
    cols = 16
    rows = -(-len(cells) // cols)
    sheet = np.zeros((rows * dt.H, cols * dt.W, 4), np.uint8)
    for k, c in enumerate(cells):
        x, y = (k % cols) * dt.W, (k // cols) * dt.H
        sheet[y:y + dt.H, x:x + dt.W] = px.to_rgba(c, pal)
    Image.fromarray(sheet, "RGBA").save(OUT + ".png", optimize=False)
    with open(OUT + ".json", "w") as f:
        json.dump({"cell": [dt.W, dt.H], "names": names}, f, indent=2)
        f.write("\n")
    with open(LOOPS, "w") as f:
        json.dump(loops, f, indent=2)
        f.write("\n")
    print("exported", len(names), "frames of", len(loops), "lights")


def frames_png(b, pal):
    k, gap = 8, 16
    light = (224, 218, 200, 255)
    per = max(len(f) for f in b.values())
    out = Image.new("RGBA", (gap + per * (dt.W * k + gap), gap + len(b) * (dt.H * k + gap)),
                    (60, 60, 60, 255))
    for r, fr in enumerate(b.values()):
        for i, a in enumerate(fr):
            x, y = gap + i * (dt.W * k + gap), gap + r * (dt.H * k + gap)
            out.paste(Image.new("RGBA", (dt.W * k, dt.H * k), light), (x, y))
            out.alpha_composite(w.rgba(a, pal, k), (x, y))
    out.save(FRAMES_PNG)


# Each piece on its own tile, so the tile hash gives each its own phase and speed.
TILES = {"torch": (3, 5), "campfire": (4, 5), "wood-brazier": (5, 5), "stone-brazier": (6, 5)}
GIF_MS, TICK = 3000, 20


def review_gif(b, pal):
    big, small = 4, 1
    light, grass = (224, 218, 200, 255), (120, 140, 70, 255)
    player = hk.player()
    specs = {pid: spark_spec(pid, pal) for pid in b}
    gap = 8 * big
    w4 = gap + 5 * (dt.W * big + gap)
    h4 = 40 * big
    strip_h = 48
    frames, durs = [], []
    for t in range(0, GIF_MS, TICK):
        out = Image.new("RGBA", (w4, h4 + strip_h), light)
        d = ImageDraw.Draw(out)
        d.rectangle((0, h4, w4, h4 + strip_h), fill=grass)
        for row, (k, ground, tint) in enumerate([(big, h4 - 2 * big, "grass"),
                                                 (small, h4 + strip_h - 6, "grass")]):
            x = gap if k == big else 8
            step = dt.W * k + (gap if k == big else 8)
            pl = player.resize((player.width * k, player.height * k), Image.NEAREST)
            rs.under(out, x + pl.width // 2, ground, rs.figure_size(), tint, k)
            out.alpha_composite(pl, (x, ground - pl.height))
            x += step
            for pid, fr in b.items():
                phase, speed = w.tile_hash(*TILES[pid]) % loop_ms(pid), \
                    0.9 + 0.2 * ((w.tile_hash(*TILES[pid]) >> 8) & 0xFF) / 255
                local = phase + t * speed
                rs.under(out, x + dt.W * k // 2, ground, rs.prop_size(16), tint, k)
                out.alpha_composite(w.rgba(frame_at(fr, pid, local), pal, k),
                                    (x, ground - dt.H * k))
                sparks(d, specs[pid], local, x, ground - dt.H * k, k)
                x += step
        w.add_frame(frames, durs, out, TICK)
    w.save_gif(frames, durs, GIF)
    return len(frames)


def main():
    pal = px.variant_palette("home")
    b = built()
    for pid, fr in b.items():
        print(pid, len(fr), "frames, loop", loop_ms(pid), "ms")
    if "--export" in sys.argv:
        import hand_id6  # the one light export also holds the ID6 lamp and gourd loops

        hand_id6.export_all(pal)
    if "--review" in sys.argv:
        os.makedirs(os.path.dirname(GIF), exist_ok=True)
        frames_png(b, pal)
        print("review", FRAMES_PNG)
        print("review", GIF, review_gif(b, pal), "gif frames")


if __name__ == "__main__":
    main()
