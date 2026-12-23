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
SNOW = (px.INDEX_OF[("lawn", 7)], px.INDEX_OF[("lawn", 6)])


def edit(name, edits):
    path = os.path.join(HERE, f"story-{name}.png")
    a = px.read_indexed(path)
    for x, y, rows in edits:
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != " " and x + dx < a.shape[1]:
                    a[y + dy, x + dx] = INK[c]
    px.write_indexed(a, path)


# The wheel, drawn over the near side: a dark iron rim, spokes with the dark between, a hub.
edit("handcart", [
    (18, 8, [
        "   kkkkk   ",
        " kkUUUUUkk ",
        " kUtkvktUk ",
        "kUktkvktkUk",
        "kUkktvtkkUk",
        "kUvvvKvvvUk",
        "kUkktvtkkUk",
        "kUktkvktkUk",
        " kUtkvktUk ",
        "  kkUUUkk  ",
    ]),
])
# The stone's grain and a moss fleck; the note's two lines of writing.
edit("notestone", [
    (4, 5, ["WW"]), (8, 7, ["s", " s"]), (3, 8, ["yz"]), (10, 3, ["b b"]),
])
# The chalk line breaks where the hand lifted.
edit("chalk", [(1, 7, ["d"]), (3, 9, ["d"])])
# The post: grain and a split, a tuft at its foot.
edit("lamppost", [(13, 11, ["t", "t", "t"]), (14, 19, ["t", "t"]), (9, 27, ["y"]), (8, 28, ["z"])])
# No rail runs out past the last post.
edit("fence", [(34, 4, ["t."] * 8)])
# The fence: weathering cracks and a nail in each post, no two posts alike.
edit("fence", [
    (2, 2, ["t", "t"]), (18, 7, ["t", "t"]), (32, 3, ["t"]),
    (2, 5, ["K"]), (17, 5, ["K"]), (32, 5, ["K"]),
    (9, 5, ["U"]), (24, 9, ["t"]),
])
snowy = px.read_indexed(os.path.join(HERE, "story-notestone.png"))
for x in range(snowy.shape[1]):
    ys = [y for y in range(snowy.shape[0]) if snowy[y, x] not in (0, INK["k"])]
    if ys and x not in (0, 1, 15):
        for n in range(1 + (3 <= x <= 7) + (x == 5)):
            snowy[ys[0] + n, x] = SNOW[1 if n else 0]
px.write_indexed(snowy, os.path.join(HERE, "story-notestone-winter.png"))
print("shape pass done: story-*.png")
