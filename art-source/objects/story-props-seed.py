#!/usr/bin/env python3
"""story-props-seed: the things story scenes move about (note 143 A1, note 144).

Each prop is one small indexed picture, objects/story-<kind>.png, standing on its bottom
centre; scripts/art/export_story.py packs them as `story-prop-<kind>` and
src/scenes/story-props.ts then uses the picture in place of its rectangles. One letter a
pixel below. A shape pass (story-props-shape-pass.py) follows. Run from art-source/:
    python3 objects/story-props-seed.py --force && python3 objects/story-props-shape-pass.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF


def ramp(name, chars, first=0):
    return {c: I[(name, first + i)] for i, c in enumerate(chars)}


INK = {".": 0}
INK.update(ramp("stone", "kKsSW"))  # k the outline, W the lit stone
INK.update(ramp("timber", "tTuUv"))  # weathered grey brown wood
INK.update(ramp("siding", "hijmnopq"))  # warm wood
INK.update(ramp("linen", "abcde"))
INK.update(ramp("gold", "01234"))
INK.update(ramp("leaf", "xyz", 1))


def pic(rows):
    w = len(rows[0])
    assert all(len(r) == w for r in rows), [len(r) for r in rows]
    a = np.zeros((len(rows), w), np.uint8)
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            a[y, x] = INK[c]
    return a


PROPS = {
    # The crown stone: a coping end above one course of face, a lamp cut into it (14 by 13).
    "keystone": [
        "kkkkkkkkkkkkkk",
        "kWWWWWWWWWWWWk",
        "kWWWWWWWWWWWSk",
        "kSSSSSSSSSSSsk",
        "kKKKKKKKKKKKKk",
        "kSSSSSkkSSSSsk",
        "kSSSSkWWkSSSsk",
        "kSSSSkWWkSSSsk",
        "kSSSSSkkSSSSsk",
        "kSSSSkkkkSSSsk",
        "kSSSSSSSSSSSsk",
        "kssssssssssssk",
        "kkkkkkkkkkkkkk",
    ],
    # A cap off an acorn, big enough for a very small head (9 by 8).
    "acorncap": [
        "....hh...",
        "....h....",
        "..hhhhh..",
        ".hnonmnh.",
        "hnmnmnmjh",
        "hmnmnmjmh",
        "hhhhhhhhh",
    ],
    # The lamp post at the far end: a squared timber post, an arm, a little roof over the lamp.
    "lamppost": [
        ".....ttt....",
        "...ttUvUtt..",
        ".ttUUUUTTTt.",
        "tttttttttttt",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        ".t........t.",
        "tUvvvvUUUTTt",
        "tTTTTTTTTTTt",
        ".ttttUTttt..",
        "....tUTt....",
        "....tUTt....",
        "....tvTt....",
        "....tUTt....",
        "....tUTt....",
        "....tUTt....",
        "....tUTt....",
        "....tUTt....",
        "...xtUTtz...",
        "..KSSSSSSk..",
        "..kKKKKKKk..",
    ],
    # The lantern itself: an iron frame and a flame (8 by 12, the flicker scales it).
    "lamp": [
        "...kk...",
        "..kKKk..",
        ".kKSSKk.",
        "kkkkkkkk",
        ".k3443k.",
        ".k3443k.",
        ".k2342k.",
        ".k2342k.",
        ".k1231k.",
        "kkkkkkkk",
        ".kKKKKk.",
        "..kkkk..",
    ],
    # A rail fence long enough to sit on (36 by 13), posts of the square's fence.
    "fence": [
        ".ttt............ttt............ttt..",
        "tvvTt..........tvvTt..........tvvTt.",
        "tvUTt..........tvUTt..........tvUTt.",
        "tvUTt..........tvUTt..........tvUTt.",
        "tvUTttttttttttttvUTttttttttttttvUTtt",
        "tvUTUvvvvvvvvvUtvUTUvvvvvvvvvUtvUTUv",
        "tvUTTTTTTTTTTTTtvUTTTTTTTTTTTTtvUTTT",
        "tvUTttttttttttttvUTttttttttttttvUTtt",
        "tvUTt..........tvUTt..........tvUTt.",
        "tvUTttttttttttttvUTttttttttttttvUTt.",
        "tvUTTTTTTTTTTTTtvUTTTTTTTTTTTTtvUTt.",
        "tvUTt..........tvUTt..........tvUTt.",
        "xtTTty.........ytTTtx........xtTTty.",
    ],
    # A chalk candle: the flame, the wick, the stick. Drawn by a quick hand on a board.
    "chalk": [
        "...d...",
        "..ded..",
        "..d.d..",
        "...d...",
        ".......",
        ".dedde.",
        ".d...d.",
        ".d..cd.",
        ".e...e.",
        "cdddde.",
    ],
    # A flat stone with a folded note pinned under it (16 by 11).
    "notestone": [
        "................",
        "........cccccca.",
        ".....kkkkeeeeec.",
        "...kkWWWWkdccec.",
        "..kWWWWWWSkeeec.",
        ".kWWSSSSSSSkddc.",
        "kWSSSSSSSsSSkaa.",
        "kSSSSSsssSSSsk..",
        "kssssssssssssKk.",
        "xkKKKKKKKKKKKky.",
        ".zykkkkkkkkkyx..",
    ],
    # The handcart, handles to the west where its pushers walk, the load sits in the box.
    "handcart": [
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "........hh....................hh",
        "hhhhhh..hph..................hph",
        "hppppphhhohhhhhhhhhhhhhhhhhhhhoh",
        "hhhhhhhhhoppppppppppppppppppppoh",
        "......hhnnnnnnnnnnnnnnnnnnnnnnmh",
        "........hmmmmmmmkkkkkkmmmmmmmmmh",
        "........hjjjjjkkSSWSSSkkjjjjjjjh",
        "........hhhhhhkSkKhKhkKSkhhhhhhh",
        "..............kSKKmmmKKSk...ih..",
        "..............kSKhmkmhKSk...ih..",
        "..............kSKKmmmKKSk...ih..",
        "..............kKkKhKhkKKk...ih..",
        "...............kkKSSSKkk...hjjh.",
        ".................kkkkk..........",
    ],
}

if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("the story-*.png are the source after the shape pass; --force to reseed")
    for name, rows in PROPS.items():
        px.write_indexed(pic(rows), os.path.join(HERE, f"story-{name}.png"))
    print("wrote", ", ".join(f"story-{n}.png" for n in PROPS))
