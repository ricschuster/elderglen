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
    # The lamp post at the far end (16 by 30): a stout post on the right, a short arm to the
    # left that the lantern hangs under.
    "lamppost": [
        "............kkk.",
        "......kkkkkkUUTk",
        "......kvvvvvUUTk",
        "......kkkkkkUUTk",
        ".......k...kUUTk",
        "..........kTUUTk",
        ".........kTkUUTk",
        "........kk.kUUTk",
        "...........kUUTk",
        "...........kvUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUTTk",
        "...........kvUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUTTk",
        "...........kUUTk",
        "...........kvUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUUTk",
        "...........kUTTk",
        "..........kkUUTk",
        "..........kSSSSK",
        ".........kWSSSSs",
        ".........kkkkkkk",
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
        ".ttt............ttt............ttt.",
        "tvvTt..........tvvTt..........tvvTt",
        "tvUTt..........tvUTt..........tvUTt",
        "tvUTt..........tvUTt..........tvUTt",
        "tvUTttttttttttttvUTttttttttttttvUTt",
        "tvUTUvvvvvvvvvUtvUTUvvvvvvvvvUtvUTU",
        "tvUTTTTTTTTTTTTtvUTTTTTTTTTTTTtvUTT",
        "tvUTttttttttttttvUTttttttttttttvUTt",
        "tvUTt..........tvUTt..........tvUTt",
        "tvUTttttttttttttvUTttttttttttttvUTt",
        "tvUTTTTTTTTTTTTtvUTTTTTTTTTTTTtvUTt",
        "tvUTt..........tvUTt..........tvUTt",
        "xtTTty.........ytTTtx........xtTTty",
    ],
    # A chalk candle, drawn by a quick hand on a board: a narrow stick, a pointed flame
    # that leans a little (5 by 11).
    "chalk": [
        "...d.",
        "..ee.",
        "..ede",
        ".cee.",
        "..d..",
        ".eee.",
        ".e.e.",
        ".e.e.",
        ".d.e.",
        ".e.e.",
        ".eee.",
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
    # The handcart (32 by 18), shafts to the west where its pushers walk: the far side, the
    # bed seen from above, the near side, a leg by the shafts; the wheel is the shape pass's.
    "handcart": [
        "................................",
        "................................",
        "................................",
        "........tttttttttttttttttttttttt",
        "........tvvvvvvvvvvvvvvvvvvvvvvt",
        "........tTttttttttttttttttttttUt",
        "........tUtTTTTTtTTTTTtTTTTTTtUt",
        "tttttt..tUtTTTTTtTTTTTtTTTTTTtUt",
        "tvvvUUttttttttttttttttttttttttUt",
        "ttttttttvvvvvvvvvvvvvvvvvvvvvvvt",
        "....ttt.tUUTUUUUUUUUUUUUUUUTUUUt",
        "ttttttttttttttttttttttttttttttt.",
        "tvvvUUUUtUUTUUUUUUUUUUUUUUUTUUt.",
        "ttttttt.ttttttttttttttttttttttt.",
        ".........tt.....................",
        ".........tt.....................",
        ".........tt.....................",
        "........tttt....................",
    ],
}

if __name__ == "__main__":
    if "--force" not in sys.argv:
        sys.exit("the story-*.png are the source after the shape pass; --force to reseed")
    for name, rows in PROPS.items():
        px.write_indexed(pic(rows), os.path.join(HERE, f"story-{name}.png"))
    print("wrote", ", ".join(f"story-{n}.png" for n in PROPS))
