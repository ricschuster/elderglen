#!/usr/bin/env python3
"""sawmill-door-dr1: DR1, the sawmill door grown to person height (note 126 ruling 6).

Reads sawmill-pre-dr1.png and sawmill-pre-dr1-winter.png (the approved pictures, kept as the
record) and writes sawmill.png and sawmill-winter.png (224 by 208, anchor (120, 207) unchanged).
  1. the porch head (the dark band, the trim and the tile gable, columns 89 to 154) moves up 8
     rows; the wall planks (row 29) fill the gap and extend the door jambs;
  2. the gable is squashed from 17 rows to 12 so the peak (row 57) stays under the eave shadow;
     its slope is flatter, tile courses and colours unchanged; the dark band above stays;
  3. the arched door (outer outline x 108 to 132, sill row 4) gets 8 plain plank rows (row 16
     repeated), so the door fill is 32 rows (was 24) and the arch keeps its shape.
Run from art-source/:   python3 objects/sawmill-door-dr1.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FY = 207
PX0, PX1 = 89, 154  # porch columns (the posts included, their rows are plain)
DX0, DX1 = 108, 132  # door outline columns
D = 8  # rows the head moves up and the door grows
BASE0, BASE1 = 30, 37  # head band and trim, rows above the foot
G0, G1, GN = 38, 54, 12  # old gable rows, new gable row count
FILL = 29  # a plain plank row
DTOP, DBOT, DDUP = 27, 4, 16  # door top outline row, lowest door row, repeated row


def row(a, r, x0=PX0, x1=PX1):
    return a[FY - r, x0 : x1 + 1].copy()


def porch(src):
    a = src.copy()
    # planks over the whole old head and gable zone first
    for r in range(BASE0, G1 + 1):
        a[FY - r, PX0 : PX1 + 1] = row(src, FILL)
    for r in range(BASE0 + D - D, BASE0 + D):  # the gap under the moved head
        a[FY - r, PX0 : PX1 + 1] = row(src, FILL)
    # the head band and trim
    for r in range(BASE0, BASE1 + 1):
        a[FY - (r + D), PX0 : PX1 + 1] = row(src, r)
    # the squashed gable, rows BASE1 + D + 1 .. BASE1 + D + GN
    plank = row(src, FILL)
    for j in range(GN):
        ynew = BASE1 + D + 1 + j
        yo = G0 + int(round(j * (G1 - G0) / (GN - 1)))
        o = row(src, yo)
        inside = o != row(src, FILL)
        # the pixels outside the gable are plank, or the dark band where the gable now reaches it
        out = row(src, ynew) if ynew > G1 else plank
        a[FY - ynew, PX0 : PX1 + 1] = np.where(inside, o, out)
    return a


def door(src, a):
    ys = [FY - r for r in range(DTOP, DBOT - 1, -1)]
    rows = [src[y, DX0 : DX1 + 1].copy() for y in ys]
    k = ys.index(FY - DDUP)
    new = rows[:k] + [rows[k]] * D + rows[k:]
    y0 = FY - DTOP - D
    for i, r_ in enumerate(new):
        a[y0 + i, DX0 : DX1 + 1] = r_
    return a


for suf in ("", "-winter"):
    src = px.read_indexed(os.path.join(HERE, f"sawmill-pre-dr1{suf}.png"))
    px.write_indexed(door(src, porch(src)), os.path.join(HERE, f"sawmill{suf}.png"))
