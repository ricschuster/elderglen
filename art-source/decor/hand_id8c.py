"""ID8c (note 115): a gentle flicker on the keepsake lantern and the hollow lantern.

Owner ruling (2026-12-10): the two batch 4 lanterns "need some light/flicker", in the ID6 way.
Frame 0 is the approved ID8 still from `hand_id8.py`; every other frame is typed by hand as whole
cell rows that replace the still's rows, as in `hand_id6.py`. The script asserts per frame: only
light pixels change and they stay light (keepsake paper and glow `f g h Y @`, hollow cut outs
`y Y @`), so the paper and the moon and star never change shape; at most 4 pixels; the core never
vanishes (the hollow lantern keeps a core in the moon and in the star); no frame repeats; frame 0
equals the still; 180 to 320 ms; no two light loops share an order or a loop length. No sparks.

ID8e (2026-12-10): the hollow lantern's flicker did not read, so it now breathes like the gourd
(`hand_id6.breath` and `check_breaths`, 120 to 320 ms, no pixel cap). The keepsake is unchanged.

ID8f (2026-12-10): all three lanterns flicker as a candle (`hand_id6.check_candle`): long rests on
the still, brief dips (60 to 130 ms) and flutters of the core. The keepsake joins them (`KEEP_RAMP`).

ID8g (2026-12-10): a candle flame in each (`hand_id6.check_flame`): seen as a brighter flame
shape through the keepsake's paper, and in the hollow lantern's moon (the star is too small for
a flame and only glows and dips).

    python3 art-source/decor/hand_id8c.py [--export] [--review]

`--export` writes the one combined light export (`hand_id6.export_all`: the four fire loops, the
three ID6 loops, then these two). `--review` writes the ID8g review (`hand_id8g.py`).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_id4 as h4  # noqa: E402
import hand_id6 as h6  # noqa: E402
import hand_id8 as h8  # noqa: E402

dt, hk, px, rs, w = h4.dt, h4.hk, h4.px, h4.rs, h4.w

PAPER = set("rghY@")
CUTS = set("eyY@")

# Frames 1.. over the still from hand_id8 (cell row = grid row + 12).
# ID8g (2026-12-10): owner ruling, a candle flame shows through each opening and moves like the
# torch flame, with the ID8f dips kept (see hand_id6.WOOD). The keepsake's flame (`Y`, core `@`)
# glows through paper `g` with a halo `h` and ribs `r`; `f`, the paper's edge, never changes.
KEEP_RAMP = "rghY@"
B = h6.breath


def keep(r18=None, r19=None, r20=None, r21=None, r22=None, by=0, core=None):
    """The keepsake's paper round the flame (row 18 x 4 to 6, rows 19 to 22 x 3 to 7)."""
    rows = {}
    if r18:
        rows[18] = "...f" + r18 + "f..OH3O.."
    for y, r, tail in [(19, r19, "f.O43O.."), (20, r20, "f.O43O.."), (21, r21, "f.O4mO.."),
                       (22, r22, "f.O43O..")]:
        if r:
            rows[y] = "..f" + r + tail
    return B(rows, by, core)


KEEPSAKE = [  # still: ggg ghYhg rhYhr gY@Yg rhYhr, an upright flame on the wick
    keep(r19="hYhgg", r20="rYYgr", r21="hY@hg"),  # 1 the flame leans left
    keep(r19="gghYh", r20="rgYYr", r21="ghY@h"),  # 2 it leans right, the core slides right
    keep(r18="ghg", r20="rh@hr", r21="gYYYg"),  # 3 it stretches, the core lifting
    B(by=-1, core=0),  # 4 a dip: the paper and the flame a step down, the core holding
    B(by=-2, core=-1),  # 5 a deep dip (only through 4)
    keep(r18="gYg", r20="rh@hr", r21="gYYYg"),  # 6 the tip licks up a row (only beside 3)
]


def moon(r21, r22, r23, extra=None):
    """The hollow lantern's moon window (x 5 to 7, rows 21 to 24; bark at its ends)."""
    rows = {21: "...OH" + r21 + "hhmnO...", 22: "...OH" + r22 + "hhmnO...",
            23: "...OH" + r23 + "hhmnO..."}
    return B({**rows, **(extra or {})})


# The hollow lantern: the flame stands in the thick of the moon, its tip reaching for the upper
# horn; the star is too small for a flame (5 px) and only glows and dips with it.
HOLLOW = [  # still: hYe YYm @Ym hye, the tip under the upper horn
    moon("hYy", "yYm", "Y@m"),  # 1 the flame leans right, the core slides right
    moon("hye", "@Ym", "YYm"),  # 2 it ducks, the core lifting
    moon("hYe", "YYm", "@ym", {25: "...OHhhmhYmnO..."}),  # 3 the base leans left, the star flutters
    B(by=-1, core=0),  # 4 a dip: the cut outs a step down, the cores holding
    B(by=-2, core=-1),  # 5 a deep dip (only through 4)
    moon("hyY", "yYm", "Y@m"),  # 6 the tip licks up into the horn (only beside 1)
]

# id: (still name in hand_id8, frame edits, light characters, play order, ms per played frame).
# A candle (see hand_id6.PIECES); orders and loop lengths differ from every other light loop.
PIECES = {
    "keepsake-lantern": ("farmdecor-keepsake-lantern", KEEPSAKE, PAPER,
                         [0, 1, 0, 3, 6, 3, 0, 2, 0, 4, 0, 1, 0, 4, 5, 4, 0, 2],
                         [290, 230, 250, 180, 130, 170, 310, 210, 270, 90, 300, 240, 260, 80, 60,
                          90, 280, 200]),
    "hollow-lantern": ("farmdecor-hollow-lantern", HOLLOW, CUTS,
                       [0, 2, 0, 1, 6, 1, 0, 4, 0, 3, 0, 1, 0, 4, 5, 4, 0, 2, 0, 3],
                       [300, 200, 260, 190, 140, 170, 280, 90, 310, 220, 250, 180, 290, 70, 100,
                        60, 270, 210, 240, 160]),
}
# ramp, the flame's lowest step, windows (cell rows lo to hi) that each keep a flame.
FLAMES = {
    "keepsake-lantern": (KEEP_RAMP, "Y", [(18, 24)]),
    "hollow-lantern": (h6.RAMP, "Y", [(21, 25), (25, 28)]),
}


def still_grid(name):
    rows, _ = h8.PIECES[name]
    return ["." * dt.W] * (dt.H - len(rows)) + rows


def frames_of(pid):
    name, edits, light, order, durs = PIECES[pid]
    still = still_grid(name)
    assert sorted(set(order)) == list(range(len(edits) + 1)), pid
    assert all(order[k] != order[(k + 1) % len(order)] for k in range(len(order))), pid
    ramp, flame, windows = FLAMES[pid]
    assert set(ramp) == light, pid
    out = [still] + [h6.breathe(still, e, ramp) for e in edits]
    h6.check_flame(pid, still, out, order, durs, ramp, flame, windows)
    return out


def built():
    others = list(h4.PIECES.values()) + list(h6.PIECES.values())
    loops = [sum(p[3]) for p in others] + [sum(p[4]) for p in PIECES.values()]
    orders = [tuple(p[2]) for p in others] + [tuple(p[3]) for p in PIECES.values()]
    assert len(set(loops)) == len(loops) and len(set(orders)) == len(orders), "lights in step"
    out = {}
    for pid, (name, *_rest) in PIECES.items():
        rows, key = h8.PIECES[name]
        fr = [h4.h3.build(g, key) for g in frames_of(pid)]
        assert np.array_equal(fr[0], h4.h3.build(rows, key)), pid  # frame 0 is the still
        out[pid] = fr
    return out


def loop_table(b):
    return {pid: dict(frames=len(fr), order=PIECES[pid][3], durs=PIECES[pid][4],
                      cellWidth=dt.W, particles=None) for pid, fr in b.items()}


def loop_ms(pid):
    return sum(PIECES[pid][4])


def frame_at(fr, pid, local):
    t = local % loop_ms(pid)
    _, _, _, order, durs = PIECES[pid]
    for i, d in zip(order, durs):
        if t < d:
            return fr[i]
        t -= d
    return fr[order[-1]]


TILES = {"keepsake-lantern": (10, 5), "hollow-lantern": (11, 5)}


def main():
    pal = px.variant_palette("home")
    b = built()
    for pid, fr in b.items():
        print(pid, len(fr), "frames, loop", loop_ms(pid), "ms")
    if "--export" in sys.argv:
        h6.export_all(pal)
    if "--review" in sys.argv:
        import hand_id8g  # ID8g: one review of the five flames and the torch

        hand_id8g.review(pal)


if __name__ == "__main__":
    main()
