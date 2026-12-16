"""V6k2 (note 136): the Outpost key frame's rule cells, for the picker's test.

    python3 art-source/interiors/kingdom/outpost_rims_fixture.py

Runs the key frame's shell (`keyframe_outpost.shell`, the seed's `render`) with the faces one plain
colour and the floor another, so what is left is the rule: rim classes and void. Writes
`tests/fixtures/kingdom-outpost-rims.json`: per cell with any rule pixel, a run length string of 256
codes (`.` none, `a` K2, `b` K3, `d` K4, `o` outline, `v` void, `_` clear), and the lamps (tile x,
face top row) the key frame hangs. `tests/interior-kingdom.test.ts` compares them with `composeRooms`
cell by cell. Reads the frozen PNGs only; writes no picture.
"""
import json
import os

import numpy as np

import keyframe_outpost as ko

ks, TS, ROOT = ko.ks, ko.TS, ko.ROOT
ds = ks.ds
OUT = os.path.join(ROOT, "tests", "fixtures", "kingdom-outpost-rims.json")


def main():
    K = ds.K
    taken = {K(1), K(2), K(3), K(4), ds.Lw(4), ds.Lw(5), ds.O, ds.VOID}
    free = [i for i in (ds.I("sage", 3), ds.I("cloth", 3), ds.I("azure", 3), ds.I("wool", 3))
            if {i, ds.step_down(i)}.isdisjoint(taken) and ds.step_down(i) != i]
    s, sf = free[0], free[1]

    class Plain(dict):
        def __missing__(self, k):
            if k.startswith("face-"):
                return np.full((3 * TS, TS), s, np.uint8)
            return np.full((3 * TS, 3 * TS), sf, np.uint8)

    g, w, h = ko.load()
    tiles = Plain(doorway=np.full((TS, TS), sf, np.uint8))
    out, _ = ko.shell(g, w, h, tiles)
    code = {s: ".", sf: ".", ds.step_down(sf): ".", K(2): "a", K(3): "b", K(4): "d", ds.O: "o", ds.VOID: "v", 0: "_"}
    cells = {}
    for y in range(h):
        for x in range(w):
            chars = "".join(code.get(int(v), "?") for v in out[y * TS:(y + 1) * TS, x * TS:(x + 1) * TS].ravel())
            if set(chars) == {"."}:
                continue
            rle, i = [], 0
            while i < 256:
                j = i
                while j < 256 and chars[j] == chars[i]:
                    j += 1
                rle.append(f"{chars[i]}{j - i}")
                i = j
            cells[f"{x},{y}"] = "".join(rle)
    with open(OUT, "w") as f:
        json.dump({"width": w, "height": h, "lamps": [list(l) for l in ko.LAMPS], "cells": cells}, f, indent=0)
        f.write("\n")
    bad = sum("?" in v for v in cells.values())
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(cells)} cells, {bad} with unknown codes")


if __name__ == "__main__":
    main()
