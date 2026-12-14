"""V2 (note 136): the key frame's rim pixels of the general store, for the picker's test.

    python3 art-source/interiors/brimmer/rims_fixture.py

Runs the key frame's shell (`keyframe_store.shell`, the seed's `render`) with every picture
one plain colour, so what is left is the rim rule: the timber rim, the void and the cream rim
with its vault and rounded corners. Writes `tests/fixtures/brimmer-store-rims.json`: per cell
with any rim pixel, a run length string of 256 codes (`.` off the rim, `abcd` timber classes
0 to 3, `ABCD` cream 0 to 3, `o` the outline, `v` void), which
`tests/interior-brimmer.test.ts` compares with `composeRooms` cell by cell.
"""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "tests", "fixtures", "brimmer-store-rims.json")

_spec = importlib.util.spec_from_file_location("ks", os.path.join(HERE, "keyframe_store.py"))
ks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ks)
bs = ks.bs


def main():
    import numpy as np
    s = bs.I("stone", 0)
    ks.ROOMS[:] = [(n, r, lk, None) for n, r, lk, _ in ks.ROOMS]  # coverings do not move the rim

    class Plain(dict):
        def __missing__(self, k):
            return np.full((3 * bs.TS, 3 * bs.TS) if k[:5] in ("plank", "quarr") else (3 * bs.TS, bs.TS), s,
                           np.uint8)

    tiles = Plain(doorway=np.full((16, 16), s, np.uint8), step=np.full((16, 16), s, np.uint8))
    g, w, h = ks.load()
    out = ks.shell(g, w, h, tiles)
    code = {s: ".", bs.O: "o", bs.VOID: "v"}
    for i, c in enumerate("abcd"):
        code[bs.H(2 + i)] = c
        code[bs.C(i)] = c.upper()
    cells = {}
    for y in range(h):
        for x in range(w):
            a = out[y * 16:(y + 1) * 16, x * 16:(x + 1) * 16].ravel()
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
    with open(OUT, "w") as f:
        json.dump({"width": w, "height": h, "cells": cells}, f, indent=0)
        f.write("\n")
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(cells)} cells")


if __name__ == "__main__":
    main()
