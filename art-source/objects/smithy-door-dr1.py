#!/usr/bin/env python3
"""smithy-door-dr1: DR1, the smithy door grown to person height (note 126 ruling 6).

Reads smithy-pre-dr1.png and smithy-pre-dr1-winter.png (the approved pictures, kept as the
record) and writes smithy.png and smithy-winter.png (160 by 168, anchor (88, 167) unchanged).
The door (outer outline x 79 to 96, plank rows 3 to 27, frame row 28, top outline row 29 above
the foot) grows 7 rows: row 26, a plain plank row, is repeated 7 times, so the straps, the plate
and the frame keep their shape and the door fill is 32 rows (was 25). The 7 rows above the old
top are stone wall courses that the new head covers. Run from art-source/:
    python3 objects/smithy-door-dr1.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FY, X0, X1 = 167, 79, 96  # foot row, outer outline columns of the door
TOP, BOT, DUP, N = 29, 3, 26, 7  # old top outline row, lowest door row, repeated row, rows added


def grow(a):
    ys = [FY - r for r in range(TOP, BOT - 1, -1)]  # top to bottom
    rows = [a[y, X0 : X1 + 1].copy() for y in ys]
    k = ys.index(FY - DUP)
    new = rows[:k] + [rows[k]] * N + rows[k:]
    y0 = FY - TOP - N
    for i, row in enumerate(new):
        a[y0 + i, X0 : X1 + 1] = row
    return a


for suf in ("", "-winter"):
    a = px.read_indexed(os.path.join(HERE, f"smithy-pre-dr1{suf}.png"))
    px.write_indexed(grow(a), os.path.join(HERE, f"smithy{suf}.png"))
