#!/usr/bin/env python3
"""hair-derive: hairstyles 1 to 15 of note 121 on the nine other bodies, from the human male.

After the shape pass (package H1b) the human male's sheets are the source:
art-source/people/walk/human-m/hair-<id>-back.png and hair-<id>-front.png, edited by hand
with px. This script writes the same style on the nine other bodies, the way package H1
seeded them (hair-seed.py, `measure`):
  1. A translation per cell, measured from the approved hair-short (0 for human and wizard,
     -3 rows for elves, +3 for halflings and dwarves). `measure` asserts that the translation
     plus the elf ear cut reproduces every body's hair-short pixel for pixel.
  2. The elf ear cut: the front layer is removed where the elf's pointed ear is, so the ear
     pokes through. Hair left touching the ear takes the outline tone (step 0), so the ear
     sits in the hair with a clean edge instead of reading as a hole.
  3. Per-body overrides (PATCHES below): long styles are shortened on the short bodies
     (halflings and dwarves), so they end round the shoulder blades instead of at the belt.

hair-short is never written (approved, its own sheets per body). The human male's sheets are
read, never written. Rerun after any edit to them: `python3 art-source/people/hair-derive.py`.
"""
import importlib.util
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("hair_seed", os.path.join(HERE, "hair-seed.py"))
hs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hs)
px = hs.px
H, W = hs.H, hs.W

STYLES = list(hs.STYLES)

# Per-body overrides: style -> (row, rows) on the human male cell. On the short bodies the
# hair loses `rows` rows starting at `row` (the straight run above the tips), and what was
# below moves up, so the tips keep their drawn shape. Applied before the translation.
SHORT_BODIES = ("halfling-m", "halfling-f", "dwarf-m", "dwarf-f")
PATCHES = {
    "long": (19, 3),
    "long-wavy": (19, 3),
    "braid": (19, 3),
    "braids-two": (19, 3),
}


# The hanging part of each swinging style, per view (0 down, 1 right, 2 up): the pixels of
# the idle cell from row `r0` down and in columns `c0` to `c1`. Only this part swings in
# frames 1 to 3 (hs.SWING); the rest is the head mass, which only bobs. `check_swing` asserts
# that the human male's shaped sheets keep the head mass solid: no idle pixel outside the
# tail (rows to hs.HEAD_BOT, columns 2 to 14) is empty in a later frame, after the bob.
TAILS = {
    "ponytail": {0: (6, 12, 15), 1: (14, 0, 5), 2: (17, 0, 15)},
    "low-tail": {1: (16, 0, 5), 2: (17, 0, 15)},
    "pigtails": {0: (17, 0, 15), 1: (16, 0, 6), 2: (18, 0, 15)},
    "braid": {1: (14, 0, 5), 2: (19, 0, 15)},
    "braids-two": {1: (14, 0, 6), 2: (19, 0, 15)},
}


def tail_mask(style, row):
    m = np.zeros((H, W), bool)
    if row in TAILS.get(style, {}):
        r0, c0, c1 = TAILS[style][row]
        m[r0:, c0:c1 + 1] = True
    return m


def check_swing(style, src):
    for lay, cs in src.items():
        for r in range(3):
            head = np.zeros((H, W), bool)
            head[:hs.HEAD_BOT + 1, 2:15] = True
            idle = (cs[(r, 0)] != 0) & head & ~tail_mask(style, r)
            for f in range(1, 4):
                now = np.roll(cs[(r, f)] != 0, -hs.BOB[f], 0)
                if (idle & ~now).any():
                    ys, xs = np.nonzero(idle & ~now)
                    raise SystemExit(f"{style} {lay} row {r} frame {f}: a hole in the head hair "
                                     f"at row {ys[0]} column {xs[0]} (only the tail may swing)")


def shorten(c, row, n):
    out = c.copy()
    out[row:H - n] = c[row + n:]
    out[H - n:] = 0
    return out


def ear_rim(c, cut):
    """Front hair touching the ear cut takes step 0."""
    near = np.zeros_like(cut)
    near[1:] |= cut[:-1]
    near[:-1] |= cut[1:]
    near[:, 1:] |= cut[:, :-1]
    near[:, :-1] |= cut[:, 1:]
    out = c.copy()
    out[near & (c != 0)] = hs.HAIR[0]
    return out


def derive():
    moves, ears = hs.measure()  # asserts hair-short is reproduced on every body
    n = 0
    for style in STYLES:
        src = {lay: hs.cells(hs.layer(f"hair-{style}-{lay}", hs.REF)) for lay in ("back", "front")}
        check_swing(style, src)
        for body in hs.BODIES:
            if body == hs.REF:
                continue
            for lay, cs in src.items():
                out = {}
                for k, c in cs.items():
                    if style in PATCHES and body in SHORT_BODIES:
                        c = shorten(c, *PATCHES[style])
                    dy, dx = moves[body][k]
                    c = hs.shift(c, dy, dx, f"{style} on {body} {k}")
                    if lay == "front" and ears[body][k].any():
                        c = ear_rim(np.where(ears[body][k], 0, c), ears[body][k])
                    out[k] = c
                px.write_indexed(hs.sheet(out), os.path.join(hs.WALK, body, f"hair-{style}-{lay}.png"))
                n += 1
    print(f"derived {n} sheets: {len(STYLES)} styles on {len(hs.BODIES) - 1} bodies from {hs.REF}")


if __name__ == "__main__":
    derive()
