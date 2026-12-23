#!/usr/bin/env python3
"""story-hall-shape-pass: the hand pass over the hall scenes' props (note 143 A1).

Edits pixels by hand, judged at 8x and at game size: chisel marks on the crown stone, the
cheese's rind ring and stamp, nail heads in the crate, loose straws, soot dust, grain and
wear. A blank in an edit leaves the pixel alone, "." clears it. After it the PNGs are the
source. Run from art-source/:
    python3 objects/story-hall-seed.py --force && python3 objects/story-hall-shape-pass.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("seed", os.path.join(HERE, "story-hall-seed.py"))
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


# The crown stone on its side: chisel strokes, a speck of moss at the thin end.
edit("doorstop", [(5, 5, ["s"]), (6, 6, ["s"]), (9, 4, ["s"]), (1, 6, ["y"])])
# The wheel: holes of three sizes in the paste, so it is a cheese and no coin.
edit("cheese", [(3, 3, ["11", "12"]), (7, 5, ["112", "111", "11 "]), (4, 8, ["1"]), (8, 2, ["1"]), (3, 6, ["1"])])
edit("crate", [(2, 4, ["k"]), (11, 4, ["k"]), (2, 10, ["h"]), (11, 10, ["h"]), (5, 6, ["jj"]), (8, 8, ["j"])])
edit("broom", [(1, 19, [" "]), (5, 16, ["1"]), (2, 17, ["1"])])
edit("apron", [(4, 3, ["DD"]), (8, 9, ["C"])])
edit("shelf", [(12, 2, ["mmm"]), (44, 2, ["mm"]), (58, 1, ["q"])])
edit("hooks", [(14, 2, ["mm"]), (40, 2, ["mmm"])])
edit("rivermarks", [(6, 4, ["s", "s"]), (2, 13, ["s"])])
# Soot comes down in a cloud: paler dust round the black.
edit("soot", [(1, 0, ["t"]), (9, 8, ["t"]), (3, 3, ["t"]), (9, 2, ["tt"]), (6, 5, ["t"])])
edit("fire", [(2, 8, ["V"]), (18, 6, ["V"]), (7, 12, ["X"]), (14, 12, ["V"])])
edit("ladder", [(2, 7, ["j"]), (9, 18, ["j"]), (1, 13, ["q"])])
edit("chair", [(10, 2, ["j", "j"]), (3, 9, ["jj"])])
edit("stool", [(2, 1, ["qq"])])
edit("bulge", [(9, 3, ["r", "r"]), (15, 5, ["r"])])
edit("pegs", [(14, 3, ["jj"]), (38, 3, ["jj"])])
print("shape pass done: hall props")
