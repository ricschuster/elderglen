"""V5e (note 136): the library key frame's rims and pilasters, for the picker's test.

    python3 art-source/interiors/dwarf/rims_fixture.py

Runs the key frame's shell (`keyframe_library.shell`, the seed's `render`) with the face strips one
plain colour and the floor another, so what is left is the rule: the rim classes, the void, the
pilaster shafts, capitals and bases, and the shade each throws (one ramp step down, `x`). Writes
`tests/fixtures/dwarf-library-rims.json`: per cell with any rule pixel, a run length string of 256
codes (`.` none, `a` K2, `b` K3, `d` K4, `o` outline, `v` void, `efg` Lw5, Lw4, K1, `x` shade, `_`
clear), and the pilaster lamps (px column, face floor row) the plan hangs its `lamp` built-ins on.
`tests/interior-dwarf.test.ts` compares them with `composeRooms` cell by cell. Reads the frozen
PNGs only; writes no picture.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "tests", "fixtures", "dwarf-library-rims.json")
sys.path.insert(0, os.path.join(HERE, ".."))

_spec = importlib.util.spec_from_file_location("kl", os.path.join(HERE, "keyframe_library.py"))
kl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kl)
ds, TS = kl.ds, kl.TS


def main():
    K, Lw = ds.K, ds.Lw
    taken = {K(1), K(2), K(3), K(4), Lw(4), Lw(5), ds.O, ds.VOID}
    free = [i for i in (ds.I("sage", 3), ds.I("cloth", 3), ds.I("azure", 3), ds.I("wool", 3))
            if {i, ds.step_down(i)}.isdisjoint(taken) and ds.step_down(i) != i]
    s, sf = free[0], free[1]  # the faces; the floor and the doorway

    class Plain(dict):
        def __missing__(self, k):
            if k.startswith("face-"):
                return np.full((3 * TS, TS), s, np.uint8)
            return np.full((3 * TS, 3 * TS), sf, np.uint8)

    g, w, h = kl.load()
    tiles = Plain(doorway=np.full((TS, TS), sf, np.uint8))
    out, pils = kl.shell(g, w, h, tiles)
    code = {s: ".", sf: ".", ds.step_down(sf): ".", K(2): "a", K(3): "b", K(4): "d", ds.O: "o", ds.VOID: "v",
            Lw(5): "e", Lw(4): "f", K(1): "g", ds.step_down(s): "x", 0: "_"}
    assert len({s, sf, ds.step_down(s), ds.step_down(sf)} | taken) == 12
    cells = {}
    for y in range(h):
        for x in range(w):
            a = out[y * TS:(y + 1) * TS, x * TS:(x + 1) * TS].ravel()
            chars = "".join(code.get(int(v), "?") for v in a)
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
    lamps = [[int(c), int(fy)] for c, fy in kl.lamps(pils)]
    with open(OUT, "w") as f:
        json.dump({"width": w, "height": h, "lamps": lamps, "cells": cells}, f, indent=0)
        f.write("\n")
    bad = sum("?" in v for v in cells.values())
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(cells)} cells, {len(lamps)} lamps, {bad} with unknown codes")


if __name__ == "__main__":
    main()
