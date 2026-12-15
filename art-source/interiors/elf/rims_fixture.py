"""V4e (note 136): the healer key frame's rims and ribs, for the picker's test.

    python3 art-source/interiors/elf/rims_fixture.py

Runs the key frame's shell (`keyframe_healer.shell`, the seed's `render`) with every picture one
plain colour, so what is left is the rule: the silver rim, the void, the arch tops and the grown
ribs with their knots and vines. Writes `tests/fixtures/elf-healer-rims.json`: per cell with any
rule pixel, a run length string of 256 codes (`.` none, `abcd` silver 2 to 5, `o` the outline,
`v` void, `efgh` needle 1 to 4, `_` clear), which `tests/interior-elf.test.ts` compares with
`composeRooms` cell by cell. Reads the frozen PNGs only; writes no picture.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "tests", "fixtures", "elf-healer-rims.json")
sys.path.insert(0, os.path.join(HERE, ".."))

_spec = importlib.util.spec_from_file_location("kh", os.path.join(HERE, "keyframe_healer.py"))
kh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kh)
es, TS = kh.es, kh.TS


def main():
    s = es.I("stone", 0)

    class Plain(dict):
        def __missing__(self, k):
            return np.full((3 * TS, 3 * TS) if k.startswith("board-") else (3 * TS, TS), s, np.uint8)

    g, w, h = kh.load()
    out = kh.shell(g, w, h, Plain(doorway=np.full((TS, TS), s, np.uint8)))
    code = {s: ".", es.O: "o", es.VOID: "v", 0: "_"}
    for i, c in enumerate("abcd"):
        code[es.S(2 + i)] = c
    for i, c in enumerate("efgh"):
        code[es.N(1 + i)] = c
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
    with open(OUT, "w") as f:
        json.dump({"width": w, "height": h, "cells": cells}, f, indent=0)
        f.write("\n")
    bad = sum("?" in v for v in cells.values())
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(cells)} cells, {bad} with unknown codes")


if __name__ == "__main__":
    main()
