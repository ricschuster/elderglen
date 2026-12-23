#!/usr/bin/env python3
"""story-heart-shape-pass: the hand pass over the heart event props (note 143 A1).

Small marks judged at 8x and at game size: nail heads in the rungs, grain, speckles on eggs,
crumbs, glints. A blank in an edit leaves the pixel alone. After it the PNGs are the source.
Run from art-source/:
    python3 objects/story-heart-seed.py --force && python3 objects/story-heart-shape-pass.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("seed", os.path.join(HERE, "story-heart-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
px, INK = seed.px, seed.INK


def edit(name, edits):
    path = os.path.join(HERE, f"story-{name}.png")
    a = px.read_indexed(path)
    for x, y, rows in edits:
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != " " and x + dx < a.shape[1] and y + dy < a.shape[0]:
                    a[y + dy, x + dx] = INK[c]
    px.write_indexed(a, path)


# Nail heads at both ends of each rung.
edit("rungs", [(2, y + 1, ["k        k"]) for y in (2, 11, 20, 29, 37)])
edit("climbbranch", [(8, 4, ["^^"]), (28, 6, ["^"])])
edit("nesteggs", [(4, 2, ["l"]), (8, 3, ["l"]), (10, 2, ["l"])])
edit("egg", [(2, 2, ["D"]), (3, 4, ["C"])])
edit("potato", [(6, 2, ["("]), (7, 5, ["["])])
edit("melon", [(2, 4, ["e"]), (3, 3, ["e"])])
edit("cake", [(3, 3, ["E"]), (9, 4, ["D"])])
edit("pie", [(3, 2, ["q"]), (10, 2, ["j"])])
edit("bench", [(5, 2, ["jj"]), (17, 3, ["j"])])
edit("trunk", [(3, 1, ["9999"]), (17, 9, ["7"])])
edit("boot", [(3, 7, ["j"]), (1, 8, ["j"])])
edit("hatblock", [(3, 3, ["q"]), (5, 5, ["m"])])
edit("oldchair", [(3, 9, ["UU"]), (11, 3, ["U"])])
edit("oar", [(3, 2, ["q", "q"]), (3, 18, ["n"])])
edit("post", [(1, 5, ["j"]), (1, 22, ["j"])])
edit("mirror", [(5, 4, ["F", "F"]), (4, 6, ["F"])])
# The limb's winter sibling: no leaves at the tip, a thin line of snow along the top.
limb = px.read_indexed(os.path.join(HERE, "story-climbbranch.png"))
bare = limb.copy()
leaves = [px.INDEX_OF[("leaf", n)] for n in range(7)]
for x in range(35, bare.shape[1]):
    for y in range(bare.shape[0]):
        if bare[y, x] in leaves or y < 2 or y > 5:
            bare[y, x] = 0
bare[:, 36:] = 0  # the leaves' outline would float beyond the tip
snow = [px.INDEX_OF[("bark", 5)]]
for x in range(bare.shape[1]):
    for y in range(bare.shape[0]):
        if bare[y, x] in snow:
            bare[y, x] = px.INDEX_OF[("lawn", 7)]
px.write_indexed(bare, os.path.join(HERE, "story-climbbranch-winter.png"))
print("shape pass done: heart event props")
