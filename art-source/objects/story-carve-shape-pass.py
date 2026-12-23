#!/usr/bin/env python3
"""story-carve-shape-pass: the hand pass over the ten carvings (note 143 A1).

Edits pixels by hand, judged at 8x, then lays the winter snow on the tops of the five that
stand out of doors (objects/story-carve-<name>-winter.png). After it the PNGs are the source.
Run from art-source/:
    python3 objects/story-carve-seed.py --force && python3 objects/story-carve-shape-pass.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("seed", os.path.join(HERE, "story-carve-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
px, INK = seed.px, seed.INK
INK.update({"Y": px.INDEX_OF[("lawn", 7)], "y": px.INDEX_OF[("lawn", 6)]})


def path(name):
    return os.path.join(HERE, f"story-carve-{name}.png")


def edit(name, edits):
    a = px.read_indexed(path(name))
    for x, y, rows in edits:
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c != " " and x + dx < a.shape[1] and y + dy < a.shape[0]:
                    a[y + dy, x + dx] = INK[c]
    px.write_indexed(a, path(name))


# The door case: grain in the posts, a split in the beam, pegs where the braces meet it.
edit("lintel", [(2, 2, ["jj"]), (38, 2, ["ooqoo"]), (41, 7, ["jj"]), (1, 1, ["K"]), (44, 1, ["K"]),
                (15, 8, ["jjj"]), (30, 1, ["oo"]), (8, 25, ["j", "j", "j"]), (36, 34, ["j", "j"])])
# The hearth stone: a knocked corner and a crack up from the foot.
edit("plaque", [(12, 3, ["k", "k"]), (3, 12, ["s", "K"]), (10, 13, ["K"]), (11, 12, ["s"])])
# The pegs: the wood worn round them.
edit("nail", [(5, 1, ["jj"]), (14, 1, ["jj"]), (22, 2, ["    kk", "    Wk", "kkkkSk", "kWSSkk", "kkkkk ", " jjjj "])])
# The mine slab: a crack running up from the break, rubble at the foot.
edit("mine", [(10, 6, ["K"]), (9, 8, ["K"]), (13, 9, ["kk", "ksk"])])
edit("deep", [(2, 2, ["K"]), (13, 2, ["K"])])
# The oak slab: two bare flecks in the moss.
edit("oak", [(2, 1, ["O"]), (13, 3, ["O"])])
# The milestone: a thin chalk candle, its flame leaning, a tuft at the foot it leans into.
edit("milestone", [
    (6, 10, [" e", "e ", "e "]),
    (5, 14, ["eee", "e e", "e e", "eee"]),
    (0, 16, ["N", "ONM", "MNMk"]),
    (10, 17, ["NO", "MNM"]),
])
# The stack: folds in the cover, a tuft in the joints.
edit("stack", [(9, 2, ["7", "7"]), (15, 2, ["7", "7"]), (0, 14, ["M", "NO", "MN"])])
# The footbridge stone: a chip out of the cope, moss where the damp gets in.
edit("footbridge", [(10, 0, ["kk"]), (10, 1, ["Kk"]), (1, 11, ["N", "MN", "NMM"]), (12, 4, ["M"])])
# The mooring stone: a round ring hanging from its staple, the stone seen through it.
edit("delta", [(4, 9, ["  WW  ", "  kk  ", " kW k ", "kW   k", "k    k", " k  k ", "  kk  ", "  ss  "])])

# Snow lies on the tops only: per picture, (column, row, pixels down) by hand.
SNOW = {
    "oak": [(2, 0, 1), (3, 0, 2), (4, 0, 2), (5, 0, 3), (6, 0, 3), (7, 0, 2), (8, 0, 2), (9, 0, 3),
            (10, 0, 3), (11, 0, 2), (12, 0, 2), (13, 0, 1)],
    "milestone": [(4, 1, 2), (5, 1, 2), (6, 0, 3), (7, 0, 3), (8, 0, 2), (9, 0, 2), (10, 0, 2),
                  (11, 1, 1), (12, 2, 1)],
    "stack": [(x, 0, 1 + (7 <= x <= 16) + (9 <= x <= 12)) for x in range(4, 20)]
             + [(x, 10, 1) for x in (1, 2, 21, 22)],
    "footbridge": [(1, 0, 2), (2, 0, 3), (3, 0, 3), (4, 0, 2), (5, 0, 2), (6, 0, 1), (8, 0, 2),
                   (9, 0, 3), (11, 0, 2), (12, 0, 1), (14, 8, 1), (15, 8, 2), (16, 8, 1)],
    "delta": [(4, 0, 2), (5, 0, 3), (6, 0, 3), (7, 0, 2), (8, 0, 2), (9, 0, 2), (2, 2, 1), (3, 1, 2),
              (10, 1, 1), (11, 2, 1)],
}
for name, columns in SNOW.items():
    a = px.read_indexed(path(name))
    for x, y, deep in columns:
        while y < a.shape[0] - 1 and not a[y, x]:
            y += 1
        for n in range(deep):
            a[y + n, x] = INK["y"] if n == deep - 1 and deep > 1 else INK["Y"]
    px.write_indexed(a, path(f"{name}-winter"))
print("shape pass done: story-carve-*.png")
