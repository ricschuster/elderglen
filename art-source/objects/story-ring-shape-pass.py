#!/usr/bin/env python3
"""story-ring-shape-pass: the hand pass over the beach ring (note 143 A1).

Blades of darker grass where the ring has been, each tuft placed by hand (no even dots), sand
grains by the shells, and the winter sibling with snow on the caps. After it the PNGs are the
source. Run from art-source/:
    python3 objects/story-ring-seed.py --force && python3 objects/story-ring-shape-pass.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("seed", os.path.join(HERE, "story-ring-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
px, I = seed.px, seed.I

TUFT = ["g.G", "gGg"]
BLADE = ["G..", ".g."]
TUFTS = [(14, 8), (28, 9), (9, 15), (36, 16), (7, 21), (10, 29), (31, 31), (22, 9), (37, 29), (11, 34),
         (1, 30), (42, 24)]
BLADES = [(17, 11), (31, 5), (4, 13), (41, 15), (9, 24), (34, 36), (18, 34), (24, 30)]
SNOW = I[("lawn", 7)]
SHADE = I[("lawn", 6)]

path = os.path.join(HERE, "story-fairyring.png")
a = px.read_indexed(path)
for rows, spots in ((TUFT, TUFTS), (BLADE, BLADES)):
    for x, y in spots:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and y + dy < a.shape[0] and x + dx < a.shape[1] and not a[y + dy, x + dx]:
                    a[y + dy, x + dx] = seed.INK[ch]
px.write_indexed(a, path)
w = a.copy()
for rows, x, y in seed.TOADSTOOLS:
    wide = len(rows[0])
    for dx, deep in zip(range(2, wide - 2), (1, 2, 2, 2, 1) if wide == 9 else (2, 2, 1)):
        for n in range(deep):
            w[y + 1 + n, x + dx] = SHADE if n else SNOW
px.write_indexed(w, os.path.join(HERE, "story-fairyring-winter.png"))
print("shape pass done: story-fairyring.png")
