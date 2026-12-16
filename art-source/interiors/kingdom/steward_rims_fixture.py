"""V6l (note 136): the steward's rooms key frame's rule cells, for the picker's test.

    python3 art-source/interiors/kingdom/steward_rims_fixture.py

Runs the seed's `render` on `outpost-rooms.json` as `keyframe_steward.shell` does (the door at 5,19), with
every face one plain colour and the floor another, so what is left is the rule: rim classes and void.
Writes `tests/fixtures/kingdom-steward-rims.json` in the format of `outpost_rims_fixture.py`, plus the
face strip per face cell and the floor piece per floor cell (`keyframe_steward.shell`'s `face_at`
and `floor_at`) and the built-in lamps (picture, tile x,
foot row, lift) the key frame hangs. Reads the frozen PNGs only; writes no picture.
"""
import json
import os

import numpy as np

import keyframe_outpost as ko
import keyframe_steward as kst

ks, TS, ROOT = ko.ks, ko.TS, ko.ROOT
ds = ks.ds
OUT = os.path.join(ROOT, "tests", "fixtures", "kingdom-steward-rims.json")


def faces(grid, w, h):
    """The strip `shell`'s `face_at` names per face cell (x, y), before the hand pastes."""
    out = {}
    for x in range(w):
        for y in range(h):
            if grid[y][x] != "W" or y + 1 >= h or grid[y + 1][x] == ".":
                continue
            fy = y + 1
            while fy < h and grid[fy][x] == "W":
                fy += 1
            if fy >= h or grid[fy][x] != "F" or fy - y > 3:
                continue
            if x == 11 and (fy == 3 or y in (6, 7, 11, 12, 15, 16)):  # hand pasted: the pier and caps (built-ins)
                continue
            if fy == 3:
                s = "face-window" if x in kst.WINDOWS else "face-plain-%d" % ((x * 5) % 3)
            elif x == 11:
                s = "face-pier" if fy == 3 else "face-pier-s"
            elif fy == 11 and kst.inr(kst.SIT, x, 11):
                s = "tface-post" if x in (4, 7, 10) else "tface-plain-%d" % (x % 2)
            elif fy == 11 and kst.inr(kst.BED, x, 11):
                s = "bface-patch" if x == 16 else "bface-plain-%d" % (x % 2)
            else:
                s = "face-plain-%d" % ((x * 5 + y // 4) % 3)
            out[f"{x},{y}"] = s
    return out


def floors(grid, w, h):
    """The floor piece `shell`'s `floor_at` shows per floor cell: block and ninth, or the mat's ninth."""
    out = {}
    for y in range(h):
        for x in range(w):
            if grid[y][x] != "F" or (x, y) in ((5, 19), (11, 13), (11, 14)):  # the door; the split doorway
                continue
            if kst.inr(kst.SIT, x, y):
                hh = (x // 3 * 73856093 ^ y // 3 * 19349663) & 0xFFFF
                xx = x + (y // 3) * 2 + hh % 3
                out[f"{x},{y}"] = "plank-%s-%d" % ("abcd"[hh % 4], (y % 3) * 3 + xx % 3)
            elif kst.inr(kst.BED, x, y):
                out[f"{x},{y}"] = "mat-rush-steward@%d,%d" % ((x % 3) * TS, (y % 3) * TS)
            else:
                by = y // 3
                xx = x + by % 3
                out[f"{x},{y}"] = "flag-%s-%d" % ("abcd"[ko.pick(xx // 3, by)], (y % 3) * 3 + xx % 3)
    return out


def main():
    K = ds.K
    taken = {K(1), K(2), K(3), K(4), ds.Lw(4), ds.Lw(5), ds.O, ds.VOID}
    free = [i for i in (ds.I("sage", 3), ds.I("cloth", 3), ds.I("azure", 3), ds.I("wool", 3))
            if {i, ds.step_down(i)}.isdisjoint(taken) and ds.step_down(i) != i]
    s, sf = free[0], free[1]
    g, w, h = kst.load()
    grid = ["".join("." if g[y, x] == 0 else "W" if g[y, x] == kst.WALL else "F" for x in range(w)) for y in range(h)]
    tiles = {"face": np.full((3 * TS, TS), s, np.uint8), "doorway": np.full((TS, TS), sf, np.uint8)}
    out, _ = ks.render(grid, lambda x, y: "face", lambda x, y: np.full((TS, TS), sf, np.uint8), tiles, {(5, 19)})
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
    lamps = [[f + "-0", tx, row, lift] for st, f, tx, row, lift in kst.WALLP if f == "brimmer-wall-lamp"]
    lamps += [[f + "-0", tx, ty, 0] for st, f, tx, ty in kst.FURN if f == "hat-peg-lamp"]  # one row high
    with open(OUT, "w") as f:
        json.dump({"width": w, "height": h, "lamps": lamps, "faces": faces(grid, w, h),
                   "floors": floors(grid, w, h), "cells": cells}, f, indent=0)
        f.write("\n")
    bad = sum("?" in v for v in cells.values())
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(cells)} cells, {bad} with unknown codes")


if __name__ == "__main__":
    main()
