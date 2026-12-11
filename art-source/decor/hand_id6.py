"""ID6 (note 115): a gentle flicker on the two lamp posts and the gourd lantern.

Owner ruling (2026-12-10): slower and smaller than the batch 1 fire, 3 or 4 frames, only the core
and the glow changing a little; the lightning rod gets no loop. These lights burn all the time, so
the loops always play. Frame 0 is the approved ID5 still from `hand_id5.py`; every other frame is
typed by hand as whole cell rows that replace the still's rows, as in `hand_id4.py`. The script
asserts per frame: only light pixels change (lamp glass and flame `f g h Y @`, the gourd's face
`y Y @`) and they stay light, so the glass and the face never change shape; the lamp flame (`Y @`)
stays one connected mass; no frame repeats; frame 0 equals the still. No sparks.

ID8e (2026-12-10): the owner saw no flicker on the gourd, so it now breathes: on some frames every
face pixel steps along `RAMP` together (a new dim step `e`, `wall` 4, under the edge), and the cap
of 4 pixels a frame is replaced for it by `check_breaths` (shape kept, no pixel more than one step
from the frame before it in play order, the core never below `Y`). `hand_id8c.py` uses the same
helpers for the hollow lantern. The lamp posts keep the ID6 rules.

ID8f (2026-12-10): the owner found the breathing off (a pulse, not a candle). The gourd, the hollow
and the keepsake lantern now flicker as a candle: the still is the resting light and holds most of
the loop, the light only dips briefly and the core flutters a pixel (`check_candle`).

ID8g (2026-12-10): a candle flame shows through each opening and moves like the torch flame (the
tip sways and licks up, the body leans), with the ID8f dips kept (`check_flame`, in place of
`check_breaths` and `check_candle`). The lamps' frames are typed as their glass window
(`wood`, `iron`), the gourd's as its open smile (`gourd`).

    python3 art-source/decor/hand_id6.py [--export] [--review]

`--export` writes the one combined light export, the four ID4 fire loops unchanged followed by
these three, then the ID8c lanterns: `art/placed/placed-decor-working.png` and `.json` and
`src/content/decor-loops.json` (`hand_id4.py --export` writes the same). `--review` writes the
ID8g review (`hand_id8g.py`).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id4 as h4  # noqa: E402
import hand_id5 as h5  # noqa: E402

dt, hk, px, rs, w = h4.dt, h4.hk, h4.px, h4.rs, h4.w

# ID8e (kept): a frame is the still with rows typed over it, then every light pixel moved `by`
# steps along the piece's ramp (clamped), the core (`@`) moved `core` steps if given. A dip is a
# whole-light step down with the core holding.
RAMP = "eyY@"  # the gourd's face, dimmest first: wall 4, wall 5, bloom 2, gold 4
DIM = ("wall", 4)


def breath(rows=None, by=0, core=None):
    """A frame: the still with `rows` typed over it, then every light pixel moved `by` steps along
    the ramp (clamped), the core (`@`) moved `core` steps if given."""
    return dict(rows=rows or {}, by=by, core=by if core is None else core)


def breathe(still, spec, ramp=RAMP):
    g = list(still)
    for y, row in spec["rows"].items():
        assert len(row) == dt.W, (y, row)
        g[y] = row
    out = []
    for row in g:
        r = ""
        for ch in row:
            if ch in ramp:
                n = ramp.index(ch) + (spec["core"] if ch == "@" else spec["by"])
                ch = ramp[max(0, min(len(ramp) - 1, n))]
            r += ch
        out.append(r)
    return out


def flame_connected(grid, cells_of):
    cells = {(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if cells_of(x, y, c)}
    if not cells:
        return True
    seen, stack = set(), [next(iter(cells))]
    while stack:
        p = stack.pop()
        if p in seen:
            continue
        seen.add(p)
        x, y = p
        stack += [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                  if (x + dx, y + dy) in cells]
    return seen == cells


def check_flame(pid, still, frames, order, durs, ramp, flame, windows):
    """ID8g asserts for a candle flame seen through an opening (the five lamps and lanterns).

    The opening is every pixel on `ramp` in the still (glass, face, paper or cut out, and the
    flame). Frame 0 is the still; every pixel outside the opening never changes and the opening
    keeps its shape (light stays light); in each window (rows lo to hi) the flame (ramp steps from
    `flame` up) is one connected mass and never goes out (at least one pixel at `Y` or above); no
    frame repeats; no pixel moves more than one ramp step from the frame before it in play order,
    the wrap included. Timing: 60 to 320 ms per played frame; a dip (the light more than 4 ramp
    steps under the still in all) lasts at most 130 ms and all dips together at most a quarter of
    the loop; the still (the resting flame) holds at least a quarter; nothing swells more than 4
    steps above the still."""
    lo_flame = ramp.index(flame)

    def level(g):
        return sum(ramp.index(c) for r in g for c in r if c in ramp)

    assert frames[0] == still, pid
    for i, g in enumerate(frames):
        for y in range(dt.H):
            for x in range(dt.W):
                a, b = still[y][x], g[y][x]
                assert (a in ramp) == (b in ramp), (pid, i, y, x, a, b, "the opening changed")
                assert a in ramp or a == b, (pid, i, y, x, a, b, "a shape changed")
        for lo, hi in windows:
            assert any(c in ramp and ramp.index(c) >= ramp.index("Y") for r in g[lo:hi]
                       for c in r), (pid, i, lo, "the flame went out")
            assert flame_connected(g, lambda x, y, c: lo <= y < hi and c in ramp
                                   and ramp.index(c) >= lo_flame), (pid, i, lo, "flame floats")
        assert g not in frames[:i], (pid, i, "repeats a frame")
        assert level(g) <= level(still) + 4, (pid, i, "a swell above rest")
    for k in range(len(order)):
        a, b = frames[order[k]], frames[order[(k + 1) % len(order)]]
        for y in range(dt.H):
            for x in range(dt.W):
                if a[y][x] in ramp:
                    step = abs(ramp.index(a[y][x]) - ramp.index(b[y][x]))
                    assert step <= 1, (pid, order[k], order[(k + 1) % len(order)], y, x, step)
    assert len(order) == len(durs) and all(60 <= d <= 320 for d in durs), pid
    dips = [d for i, d in zip(order, durs) if level(frames[i]) < level(still) - 4]
    assert all(d <= 130 for d in dips), (pid, "a dip lingers")
    assert sum(dips) <= 0.25 * sum(durs), (pid, "too many dips")
    assert sum(d for i, d in zip(order, durs) if i == 0) >= 0.25 * sum(durs), (pid, "unsteady")


# ID8g (2026-12-10): owner ruling, the lamps and lanterns show a small candle flame through each
# opening that moves like the torch flame (the tip sways and licks up, the body leans), with the
# ID8f dips kept. Frame 0 is the new still (hand_id5): a flame of `%` (wall 5), `Y` and `@` on a
# candle stub, a halo `h` round it on darker glass `f g`. Frames are typed as the glass window
# only (rows 6 to 9), as `wood(...)` and `iron(...)` build the whole rows.
LAMP_RAMP = "fgh%Y@"  # glass edge, glass, halo, flame edge, flame body, core


def wood(r6, r7, r8, r9, by=0, core=None):
    """The wood lamp's glass window (x 6 to 9, rows 6 to 9) between its corner posts."""
    return breath({6: "...OHO" + r6 + "O3O...", 7: "...O4O" + r7 + "O3O...",
                   8: "...O4O" + r8 + "O3O...", 9: "...O4O" + r9 + "O2O..."}, by, core)


def iron(r6, r7, r8, r9, by=0, core=None):
    """The iron lamp's glass window (x 5 to 10, rows 6 to 8; x 6 to 9, row 9) in its frame."""
    return breath({6: "...Oa" + r6 + "kO...", 7: "...Oa" + r7 + "kO...",
                   8: "...Oa" + r8 + "kO...", 9: "....Oa" + r9 + "kO...."}, by, core)


WOOD = [  # still: fghf gh%h g%Yh h@Yh, the tip leaning right
    wood("fhgf", "h%hg", "hY%g", "h@%g"),  # 1 the body leans left, the tip with it
    wood("fg%f", "ghYh", "g%Yh", "h@Yh"),  # 2 the tip licks up a row
    wood("fghg", "ggh%", "ghY%", "gY@h"),  # 3 the body leans right, the core slides right
    breath(by=-1, core=0),  # 4 a dip: the flame shrinks to its core, the glass a step down
    breath(by=-2, core=-1),  # 5 a deep dip (only through 4): a low ember of a flame
    wood("f%gf", "hYhg", "hY%g", "h@%g"),  # 6 leaning left, the tip licks up (only beside 1)
]

IRON = [  # still: fgghgf gh%hgf gh%Yhf hY@h, the tip leaning left
    iron("fggghf", "ggh%hf", "ghhY%f", "hY@%"),  # 1 the body leans right
    iron("fgg%gf", "ghYhgf", "gh%Yhf", "hY@h"),  # 2 the tip licks up, curling right
    iron("fhgggf", "h%hggf", "g%Y%gf", "%@Yh"),  # 3 a lean far left, the core slides left
    breath(by=-1, core=0),  # 4 a dip
    breath(by=-2, core=-1),  # 5 a deep dip (only through 4)
]


def gourd(r27, r28, r29, by=0, core=None):
    """The gourd's open smile (row 27 x 3 to 12, row 28 x 4 to 11, row 29 x 6 to 9)."""
    return breath({27: "Ogg" + r27 + "qqO", 28: "Oggg" + r28 + "qqqO",
                   29: "Oqgqgg" + r29 + "gqqqQO"}, by, core)


GOURD = [  # still: yeeeyYyeey yeyYYyey y@@y, the tip right of centre under the lip
    gourd("yeeyYyeeey", "yyYYyeey", "Y@Yy"),  # 1 the flame leans left
    gourd("yeeeeyYyey", "yeeyYYyy", "yY@Y"),  # 2 it leans right, the core slides right
    gourd("yeeeeYeeey", "yeeYYeey", "y@@y"),  # 3 a tall thin flick, the halo gone
    breath(by=-1, core=0),  # 4 a dip: the face and the flame a step down, the core holding
    breath(by=-2, core=-1),  # 5 a deep dip (only through 4)
]

# id: (still name in hand_id5, frame edits, play order, ms per played frame, sparks).
# A candle: slower than the fire (60 to 320 ms against about 105 to 210), the still between most
# frames (the tip sways out and back), brief dips, and each piece its own order and loop length.
PIECES = {
    "wood-lamp-post": ("light-wood-lamp-post", WOOD,
                       [0, 1, 6, 1, 0, 3, 0, 2, 0, 4, 0, 1, 0, 4, 5, 4, 0, 3, 0, 2],
                       [280, 200, 140, 160, 300, 220, 260, 150, 320, 80, 240, 210, 290, 70, 90,
                        60, 310, 190, 230, 170], None),
    "iron-lamp-post": ("light-iron-lamp-post", IRON,
                       [0, 3, 0, 1, 0, 2, 0, 4, 5, 4, 0, 1, 0, 3, 0, 2, 0, 4],
                       [300, 210, 260, 230, 280, 140, 250, 90, 70, 80, 320, 200, 270, 180, 300,
                        150, 240, 100], None),
    "gourd-lantern": ("light-gourd-lantern", GOURD,
                      [0, 1, 0, 2, 0, 3, 0, 4, 0, 2, 0, 1, 0, 4, 5, 4, 0, 3],
                      [310, 220, 270, 240, 290, 150, 260, 80, 300, 200, 250, 230, 280, 70, 100,
                       60, 320, 160], None),
}
# ramp, the flame's lowest step, windows (cell rows lo to hi) that each keep a flame.
FLAMES = {
    "wood-lamp-post": (LAMP_RAMP, "%", [(6, 10)]),
    "iron-lamp-post": (LAMP_RAMP, "%", [(6, 10)]),
    "gourd-lantern": (RAMP, "Y", [(27, 30)]),
}


def still_grid(name):
    rows, _ = h5.PIECES[name]
    return ["." * dt.W] * (dt.H - len(rows)) + rows


def frames_of(pid):
    name, edits, order, durs, _ = PIECES[pid]
    still = still_grid(name)
    assert sorted(set(order)) == list(range(len(edits) + 1)), pid
    assert all(order[k] != order[(k + 1) % len(order)] for k in range(len(order))), pid
    ramp, flame, windows = FLAMES[pid]
    out = [still] + [breathe(still, e, ramp) for e in edits]
    check_flame(pid, still, out, order, durs, ramp, flame, windows)
    return out


def built():
    loops = [sum(p[3]) for p in PIECES.values()]
    orders = [tuple(p[2]) for p in PIECES.values()]
    assert len(set(loops)) == len(loops) and len(set(orders)) == len(orders), "pieces in step"
    out = {}
    for pid, (name, *_rest) in PIECES.items():
        _, key = h5.PIECES[name]
        fr = [h4.h3.build(g, key) for g in frames_of(pid)]
        assert np.array_equal(fr[0], h4.h3.build(h5.PIECES[name][0], key)), pid  # still
        out[pid] = fr
    return out


def loop_table(b):
    return {pid: dict(frames=len(fr), order=PIECES[pid][2], durs=PIECES[pid][3],
                      cellWidth=dt.W, particles=None) for pid, fr in b.items()}


def export_all(pal):
    """The one light export: the ID4 fire loops first (unchanged), these three, then ID8c's two."""
    import hand_id8c  # the batch 4 lanterns (ID8c) join the same export

    fire, glow, more = h4.built(), built(), hand_id8c.built()
    h4.export({**fire, **glow, **more},
              {**h4.loop_table(fire, pal), **loop_table(glow), **hand_id8c.loop_table(more)})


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


TILES = {"wood-lamp-post": (7, 5), "iron-lamp-post": (8, 5), "gourd-lantern": (9, 5)}


def phase_speed(tile, loop):
    hsh = w.tile_hash(*tile)
    return hsh % loop, 0.9 + 0.2 * ((hsh >> 8) & 0xFF) / 255


def main():
    pal = px.variant_palette("home")
    b = built()
    for pid, fr in b.items():
        print(pid, len(fr), "frames, loop", loop_ms(pid), "ms")
    if "--export" in sys.argv:
        export_all(pal)
    if "--review" in sys.argv:
        import hand_id8g  # ID8g: one review of the five flames and the torch

        hand_id8g.review(pal)


if __name__ == "__main__":
    main()
