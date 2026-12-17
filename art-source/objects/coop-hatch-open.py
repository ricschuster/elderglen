#!/usr/bin/env python3
"""coop-hatch-open: open hen hatch pictures for the three coops (note 137 F2ch, ruling 5).

Reads the six committed coop pictures at HEAD with `git show` (so a rerun gives the same result)
and writes coop-open.png, coop-open-winter.png, coop-big-open.png, coop-big-open-winter.png,
coop-deluxe-open.png and coop-deluxe-open-winter.png. The closed pictures are not touched.

The closed hatch (F1r) is a low dark arch on a sill with a cleated plank ramp and no slide
board, so the open picture adds what the closed one lacks: the slide board raised on the wall
above the hatch between two guide rails (three plank rows, a lit top edge, a dark underside, a
peg handle) with its shadow on the limewash below, a flat run of straw lit on the hatch floor
with a few darker straw dashes behind it, and a lit sill. Winter: a little snow on the slide's
top edge and a trodden patch on the sill. Every mark is placed by hand from the lists below: no
dither, noise or generated streaks. Nothing else in the pictures changes.

Run from art-source/:  python3 objects/coop-hatch-open.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

REV = "6b7918fc"  # closed pictures before any hatch work (F2ch2 changed HEAD)
# stem: (opening left x, frame top row = the row the slide's shadow sits on top of)
COOPS = {"coop": (45, 78), "coop-big": (53, 80), "coop-deluxe": (53, 80)}
SILL_ROW, STRAW_ROW, BACK_ROW = 88, 87, 86


def c(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def committed(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2ch-src-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


# the raised slide board, 10 wide from the opening's frame, 3 rows (top lit, middle, dark
# underside): s siding, digits the step; "." leaves the wall
SLIDE = ["5555555554",
         "2444424442",
         "2222222222"]
PEG = (5, 1)                    # (x offset, row 1 of the board): the handle, siding 1 on step 4
SHADOW = [3, 3, 3, 3, 3, 3, 3, 3, 4, 4]          # limewash step under the board, offset +1 right
# guide rails either side of the slide, rows from the board's top to the shadow row: steps
RAIL_L = [3, 3, 2, 2, 3]
RAIL_R = [2, 1, 1, 1, 1]
# straw run on the hatch's floor (thatch steps) and the darker dashes behind it (x offsets)
STRAW = [6, 5, 6, 7, 5, 6, 6, 5]
DASH = [(1, 4), (2, 4), (5, 4), (6, 5)]
SILL_LIT = {1: 6, 2: 6, 5: 6, 6: 6}
# winter: snow on the slide's top edge (offsets, lawn 7) and a trodden patch on the sill
SNOW_CAP = [1, 2, 3, 6, 7]
TRODDEN = [(3, 5), (4, 5), (4, 7)]               # (offset, step), lawn on the sill row


def open_hatch(img, ox, ft, winter):
    img = img.copy()
    x0, top = ox - 1, ft - 4                      # slide board x 44..53 (base), rows ft-4..ft-2
    for dy, row in enumerate(SLIDE):
        for dx, ch in enumerate(row):
            img[top + dy, x0 + dx] = c("siding", int(ch))
    img[top + 1, x0 + PEG[0]] = c("siding", 1)
    img[top + 1, x0 + PEG[0] + 1] = c("siding", 2)
    for dx, s in enumerate(SHADOW):
        x = x0 + dx + 1
        if x <= x0 + 10:
            img[ft - 1, x] = c("limewash", s)
    for dy, s in enumerate(RAIL_L):
        img[top - 1 + dy, x0 - 1] = c("siding", s)
    for dy, s in enumerate(RAIL_R):
        img[top - 1 + dy, x0 + 10] = c("siding", s)
    for dx, s in enumerate(STRAW):
        img[STRAW_ROW, ox + dx] = c("thatch", s)
    for dx, s in DASH:
        img[BACK_ROW, ox + dx] = c("thatch", s)
    for dx in range(8):
        img[SILL_ROW, ox + dx] = c("siding", SILL_LIT.get(dx, 5))
    if winter:
        for dx in SNOW_CAP:
            img[top, x0 + dx] = c("lawn", 7)
        for dx, s in TRODDEN:
            img[SILL_ROW, ox + dx] = c("lawn", s)
    return img


def main():
    for stem, (ox, ft) in COOPS.items():
        for sfx in ("", "-winter"):
            src = committed(f"{stem}{sfx}.png")
            out = open_hatch(src, ox, ft, bool(sfx))
            name = f"{stem}-open{sfx}.png"
            px.write_indexed(out, os.path.join(HERE, name))
            print("wrote objects/" + name)


if __name__ == "__main__":
    main()
