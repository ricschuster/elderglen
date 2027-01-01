#!/usr/bin/env python3
"""clothes-first: the Stripe Shirt, Rose Vest and Cream Breeches of note 170.

Each is a full sheet in the 64 by 108 layout of the base shirt or trousers, for the adult
bodies, made from that body's own sheet: the cut, shading and arm swing stay, and the pattern is
counted from the top of the cloth in each cell, so it moves with the walk.
Writes people/clothes/<body>/<id>.png and icons-wear/icon-wear-<id>.png.
The piece's colour goes on the base layer's ramp (cloth; wool for trousers); trim is fixed.
"""
import os

import importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hats_first", os.path.join(HERE, "hats-first.py"))
hf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hf)
px = hf.px
I = px.INDEX_OF
CLOTH = [I[("cloth", s)] for s in range(6)]
LINEN = [I[("cream", s)] for s in (0, 1, 2, 3, 4, 4)]
WOOL = [I[("wool", s)] for s in range(6)]
SOCK = [I[("silver", s)] for s in (0, 1, 1, 2, 3, 4)]
GOLD = I[("gold", 3)]


def runs(row):
    """Spans of cloth between outline pixels."""
    on = [x for x in range(16) if row[x] not in (0, CLOTH[0])]
    out = []
    for x in on:
        if out and out[-1][-1] == x - 1:
            out[-1].append(x)
        else:
            out.append([x])
    return out


def swap(row, xs, to, frm=CLOTH):
    for x in xs:
        if row[x] in frm[1:]:
            row[x] = to[frm.index(row[x])]


def skirt_row(front):
    """First row of the skirt on the bodies that have one: below the gap the belt leaves in front."""
    on = front[:, 6:10].any(1)  # the arms hang past the belt
    top = int(np.nonzero(on)[0][0])
    gaps = [y for y in range(top, 36) if not on[y] and on[y:].any()]
    return gaps[0] + 1 if gaps else 99


def stripe(c, view, _frame, skirt, _short):
    top = int(np.nonzero(c.any(1))[0][0])
    # From the side the arm breaks the stripes up, so there is only one.
    for y in (top + 2,) if view == 1 else (top + 2, top + 4):
        swap(c[y], range(16), LINEN)
    low = int(np.nonzero(c.any(1))[0][-1])
    if skirt < 99:  # a skirt: one pale band above its hem
        swap(c[low - 2], range(16), LINEN)
    if view == 0:
        swap(c[top], range(16), LINEN)


def vest(c, view, frame, skirt, _short):
    top = int(np.nonzero(c.any(1))[0][0])
    low = int(np.nonzero(c.any(1))[0][-1])
    for y in range(top, low + 1):
        r, k = c[y], y - top
        if y >= skirt:
            swap(r, range(16), LINEN)
        elif view != 1:
            spans = runs(r)
            if k and len(spans) >= 3:
                for s in (spans[0], spans[-1]):
                    swap(r, s, LINEN)
            if view == 0 and k <= 2:
                swap(r, (6, 7, 8, 9) if k < 2 else (7, 8), LINEN)
            if view == 0 and k == 3:
                r[7] = CLOTH[1]
            if view == 0 and k in (3, 5) and r[8]:
                r[8] = GOLD
            if view == 2 and k == 4:
                for x in range(5, 11):
                    r[x] = CLOTH[1] if x not in (7, 8) else GOLD
        else:
            spans = runs(r)  # the sleeve: mid body standing, swung back or forward walking
            for s in spans[1:-1] if frame % 2 == 0 else spans[:1] if frame == 1 and spans[1:] else spans[1:]:
                swap(r, s, LINEN)


def breeches(c, _view, _frame, _skirt, short):
    cuff = 31 if short else 29  # short legs show more cream and less stocking
    for y in range(cuff + 1, 33):
        swap(c[y], range(16), SOCK, WOOL)
    for x in range(16):
        if c[cuff, x] in WOOL[1:]:
            c[cuff, x] = WOOL[1]


PIECES = {"stripe-shirt": ("shirt", stripe), "rose-vest": ("shirt", vest),
          "cream-breeches": ("trousers", breeches)}
ICONS = {
    "stripe-shirt": """
....000..000....
..00tts00stt00..
.04440tsst04430.
0444430tt0433330
0444333003333220
0sstsssssssssrr0
0440433333330220
0440433333330220
0ss0tssssssr0rr0
0110433333320110
.00.43333332000.
...0tssssssr0...
...0433333320...
...0433333220...
...0222222220...
....00000000....
""",
    "rose-vest": """
................
....000..000....
...0440tt0430...
...0443ts0330...
..04443ts03330..
..04443tr03320..
..044333003320..
...043330c320...
...0433302220...
...043330c320...
...0433302220...
..0433330c3320..
..043113021120..
..043333033220..
..022222022220..
...0000000000...
""",
    "cream-breeches": """
................
...0000000000...
..01111dd11110..
..044333333220..
..044333333220..
..044333333220..
.04433332332220.
.04433320332220.
.0443320.033220.
.0443320.033220.
.0443320.033220.
.0111d0..0111d0.
..0BCB0..0BCB0..
..0CDC0..0CDC0..
..0BCB0..0BCB0..
..00000..00000..
"""}


def main():
    for body in sorted(os.listdir(os.path.join(HERE, "walk"))):
        if "child" in body:
            continue
        os.makedirs(os.path.join(HERE, "clothes", body), exist_ok=True)
        for name, (layer, draw) in PIECES.items():
            a = px.read_indexed(os.path.join(HERE, "walk", body, f"{layer}.png")).copy()
            skirts = [skirt_row(a[:36, f * 16:f * 16 + 16]) for f in range(4)]
            for view in range(3):
                for f in range(4):
                    draw(a[view * 36:view * 36 + 36, f * 16:f * 16 + 16], view, f, skirts[f],
                         body.startswith(("dwarf", "halfling")))
            px.write_indexed(a, os.path.join(HERE, "clothes", body, f"{name}.png"))
    for name, text in ICONS.items():
        px.write_indexed(hf.grid(text, 16, 0, 16), os.path.join(HERE, "..", "icons-wear", f"icon-wear-{name}.png"))


if __name__ == "__main__":
    main()
