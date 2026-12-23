#!/usr/bin/env python3
"""story-props-shape-pass: the hand pass over story-props-seed.py's pictures (note 143 A1).

Edits pixels by hand, judged at 8x; after it the story-*.png are the source. Run from
art-source/: python3 objects/story-props-seed.py --force && python3 objects/story-props-shape-pass.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("seed", os.path.join(HERE, "story-props-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
px, INK = seed.px, seed.INK


def edit(name, edits):
    path = os.path.join(HERE, f"story-{name}.png")
    a = px.read_indexed(path)
    for x, y, rows in edits:
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != " ":
                    a[y + dy, x + dx] = INK[c]
    px.write_indexed(a, path)


# The cart: plank joints and iron corner straps on the box, a wrapped grip on the handle.
edit("handcart", [
    (7, 12, ["i"]), (13, 12, ["j", "j", "j"]), (19, 12, ["j"]), (25, 12, ["j", "j", "j"]),
    (9, 12, ["S", "s", "K"]), (30, 12, ["S", "s", "K"]),
    (16, 11, ["qqqq"]), (25, 11, ["qq"]),
    (0, 9, ["hhh", "hih", "hhh"]),
    (19, 16, ["W"]), (17, 18, ["W"]),
])
# The stone's grain and a moss fleck; the note's two lines of writing.
edit("notestone", [
    (4, 5, ["WW"]), (8, 7, ["s", " s"]), (3, 8, ["yz"]), (10, 3, ["b b"]),
])
# A chalk candle must read as one: a teardrop flame, the stick with a run of wax.
edit("chalk", [
    (0, 0, [
        "...e...",
        "..eee..",
        "..ede..",
        "...d...",
        "...e...",
        ".eeeee.",
        ".e.d.e.",
        ".e...e.",
        ".e...e.",
        "deeeeed",
    ]),
])
# The post: the roof's eave lit, a brace under the lamp's shelf, a band on the shaft.
edit("lamppost", [
    (3, 2, ["UvvU"]), (2, 16, ["t"]), (9, 16, ["t"]), (3, 17, ["t"]), (8, 17, ["tt"]),
    (3, 22, ["tSSKt"]),
])
# The fence: weathering cracks and a nail in each post, no two posts alike.
edit("fence", [
    (2, 2, ["t", "t"]), (18, 7, ["t", "t"]), (32, 3, ["t"]),
    (2, 5, ["K"]), (17, 5, ["K"]), (32, 5, ["K"]),
    (9, 5, ["U"]), (24, 9, ["t"]),
])
print("shape pass done: story-*.png")
