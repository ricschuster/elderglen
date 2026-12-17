#!/usr/bin/env python3
"""coop-hatch-closed: closed hen hatch pictures for the three coops (note 137 F2ch2, ruling 5).

Reads the six closed coop pictures at commit 6b7918fc (before any hatch work, so a rerun gives
the same result) with `git show` and writes coop.png, coop-winter.png, coop-big.png,
coop-big-winter.png, coop-deluxe.png and coop-deluxe-winter.png.

In the F1r pictures the hatch is a dark arch, so it already reads as open. Here the slide board
is down and covers the whole opening: the same oak board as the raised one in
coop-hatch-open.py (lit top edge, board joint, peg handle, dark underside line at the sill)
between the same kind of guide rails; the frame and the cleated ramp stay. Winter: a little
snow on the slide's top edge. Hand placed pixels only, no dither or noise.

Run from art-source/:  python3 objects/coop-hatch-closed.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "6b7918fc"
COOPS = {"coop": 45, "coop-big": 53, "coop-deluxe": 53}   # opening left x
LAST_ROW = 87                                              # the opening's lowest row
# siding steps down the board, top to bottom: lit edge, planks, joint, planks, shade, underside
BOARD8 = [5, 4, 4, 2, 4, 4, 3, 1]
BOARD7 = [5, 4, 4, 2, 4, 3, 1]
PEG_ROW = 2                       # board row of the peg handle (siding 1 then 2), at offset 5
RAIL_L = [3, 3, 2, 2]             # rail steps, repeated down the wall (left rail lit)
RAIL_R = [2, 1, 1, 1]
SNOW_CAP = [0, 1, 2, 5, 6]        # winter snow on the top edge (offsets, lawn 7)


def c(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def committed(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2ch2-src-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def close_hatch(img, ox, winter):
    img = img.copy()
    void = c("void", 0)
    top = next(y for y in range(70, LAST_ROW) if img[y, ox + 3] == void)
    board = BOARD8 if LAST_ROW - top + 1 == 8 else BOARD7
    assert len(board) == LAST_ROW - top + 1
    for dy, s in enumerate(board):
        for dx in range(8):
            img[top + dy, ox + dx] = c("siding", s)
    img[top + PEG_ROW, ox + 5] = c("siding", 1)
    img[top + PEG_ROW, ox + 6] = c("siding", 2)
    for i, y in enumerate(range(top - 1, LAST_ROW + 1)):
        img[y, ox - 2] = c("siding", RAIL_L[i % 4])
        img[y, ox + 9] = c("siding", RAIL_R[i % 4])
    if winter:
        for dx in SNOW_CAP:
            img[top, ox + dx] = c("lawn", 7)
    return img


def main():
    for stem, ox in COOPS.items():
        for sfx in ("", "-winter"):
            name = f"{stem}{sfx}.png"
            out = close_hatch(committed(name), ox, bool(sfx))
            px.write_indexed(out, os.path.join(HERE, name))
            print("wrote objects/" + name)


if __name__ == "__main__":
    main()
