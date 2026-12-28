#!/usr/bin/env python3
"""female-shape: the figure, face and clothes of the five grown -f bodies (note 150, comment 3).

Rewrites, in art-source/people/walk/<people>-f/, the shirt (a belted tunic with narrow shoulders,
a waist and a skirted hem), the trousers above the hem, the arms with their hands, and the lashes
and lips. The head's outline, the feet, the legs under the hem, the bob and the arm swing of the
walk stay as they were. Every pixel stays on its layer's ramp. Rerunning gives the same PNGs.
Run `npm run art:export` after it.

Rows count in the 16 by 36 cell of the idle frame; walk frames 1 and 3 stand a row lower.
`torso` and `skirt` give the left outline column of each row, mirrored for the right side; `arm`
the arm's outer column on the upper and on the lower rows; `side` the back and front columns.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 36
FITS = {
    "human": dict(eye=14, top=19, shoulder=3, arm=(2, 1), cuff=24, hand=1, belt=25,
                  torso=[4, 4, 5, 5, 5], skirt=[4, 3, 3, 3, 2], side=(4, 11)),
    "elf": dict(eye=11, top=16, shoulder=3, arm=(2, 1), cuff=21, hand=1, belt=22,
                torso=[4, 4, 5, 5, 5], skirt=[4, 4, 3, 3, 3, 2], side=(4, 10)),
    "wizard": dict(eye=14, top=19, shoulder=4, arm=(3, 2), cuff=25, hand=1, belt=24,
                   torso=[5, 5, 5, 5], skirt=[5, 4, 4, 4, 3], side=(3, 9)),
    "halfling": dict(eye=17, top=22, shoulder=3, arm=(1, 0), cuff=26, hand=2, belt=26,
                     torso=[3, 4, 4], skirt=[3, 3, 2, 2], side=(4, 11)),
    "dwarf": dict(eye=17, top=22, shoulder=2, arm=(1, 0), cuff=27, hand=2, belt=27,
                  torso=[3, 3, 4, 4], skirt=[3, 2, 2], side=(3, 10)),
}
HANDS = {1: (("04", "03", "00"), ("30", "20", "00")),
         2: (("043", "032", ".00"), ("340", "230", "00."))}


class Layer:
    def __init__(self, body, name, ramp):
        self.path = os.path.join(HERE, "walk", body, f"{name}.png")
        self.a = px.read_indexed(self.path).copy()
        self.ramp = ramp

    def cell(self, row, frame):
        return self.a[row * H:(row + 1) * H, frame * W:(frame + 1) * W]

    def put(self, cell, text, y, x0):
        for dx, ch in enumerate(text):
            if ch != "." and 0 <= x0 + dx < W and 0 <= y < H:
                cell[y, x0 + dx] = px.INDEX_OF[(self.ramp, int(ch))]


def fill(n, folds=False, hem=False):
    """A cloth row between its outlines, lit from the left."""
    if hem:
        return "2" + "1" * (n - 1)
    row = list("4" + "3" * (n - 2) + "2")
    if folds and n >= 6:
        row[n // 2 - 2] = "2"
        row[n // 2 - 1] = "4"
        row[n - 3] = "2"
    return "".join(row)


def front(shirt, trousers, body, f, row, frame):
    bob = frame % 2
    s, t, b = (k.cell(row, frame) for k in (shirt, trousers, body))
    top, belt = f["top"] + bob, f["belt"] + bob
    hem = belt + len(f["skirt"])
    s[:] = 0
    t[: hem + 1] = 0
    b[top + 1:] = 0  # the old hands go; the new ones are put back below
    x = f["shoulder"]
    if row == 0:
        shirt.put(s, "032..230", top, 4)
        n = W - 2 * x - 4
        mid = "3" * ((n - 2) // 2) + "22" + "3" * ((n - 2) // 2)
        shirt.put(s, "00" + mid + "00", top + 1, x)
    else:
        shirt.put(s, "03333330", top, 4)
        shirt.put(s, "00" + "3" * (W - 2 * x - 4) + "00", top + 1, x)
    for i, x in enumerate(f["torso"]):
        y = top + 2 + i
        if y < belt:
            shirt.put(s, "0" + fill(W - 2 * x - 2) + "0", y, x)
    x = f["torso"][-1]
    mid = "1" * ((W - 2 * x - 4) // 2)
    trousers.put(t, "0" + mid + ("44" if row == 0 else "11") + mid + "0", belt, x)
    for i, x in enumerate(f["skirt"]):
        last = i == len(f["skirt"]) - 1
        shirt.put(s, "0" + fill(W - 2 * x - 2, i > 0, last) + "0", belt + 1 + i, x)
    # The arms: on a step one swings up a row and the other hangs three rows lower.
    left, right = (0, 0) if not bob else (-1, 3) if (frame == 1) == (row == 0) else (3, -1)
    for lefty, cuff in ((True, f["cuff"] + left), (False, f["cuff"] + right)):
        start = top + 2
        upper = start + (2 if cuff - start >= 2 else 1)
        for y in range(start, cuff + 1):
            out = f["arm"][0 if y < upper else 1]
            tone = "1" if y == cuff else "4" if lefty else "2"
            shirt.put(s, f"0{tone}0", y, out if lefty else W - 3 - out)
        out = f["arm"][1]
        for dy, text in enumerate(HANDS[f["hand"]][0 if lefty else 1]):
            body.put(b, text, cuff + 1 + dy, out if lefty else W - len(text) - out)
    hands = b.copy()
    hands[: top + 1] = 0
    for c in (s, t):
        c[hands > 0] = 0


def side(shirt, trousers, body, f, frame):
    bob = frame % 2
    s, t, b = (k.cell(1, frame) for k in (shirt, trousers, body))
    belt = f["belt"] + bob
    hem = belt + len(f["skirt"])
    back, chest = f["side"]
    s[belt - 1:] = 0
    # No collar tail behind the shoulder, and no belly past the chest line.
    s[f["top"] + bob, :back] = 0
    for y in range(f["top"] + 1 + bob, belt - 1):
        if s[y, chest + 1:].any():
            s[y, chest - 1:] = 0
            shirt.put(s, "20", y, chest - 1)
    t[: hem + 1] = 0
    # In at the waist on the row over the belt.
    shirt.put(s, "0" + fill(chest - back - 3) + "0", belt - 1, back + 1)
    trousers.put(t, "0" + "1" * (chest - back - 4) + "40", belt, back + 1)
    for i in range(len(f["skirt"])):
        last = i == len(f["skirt"]) - 1
        x0 = back - (0 if i == 0 else 1) - (1 if last and bob else 0)
        x1 = chest + (1 if i > 1 or last else 0)
        shirt.put(s, "0" + fill(x1 - x0 - 1, i > 0, last) + "0", belt + 1 + i, x0)
    hands = b.copy()
    hands[: f["top"] + 2 + bob] = 0
    for c in (s, t):
        c[hands > 0] = 0


def face(body, f, frame):
    e = f["eye"] + frame % 2
    c = body.cell(0, frame)
    body.put(c, "011", e - 1, 4)
    body.put(c, "110", e - 1, 9)
    body.put(c, "0", e, 4)
    body.put(c, "0", e, 11)
    body.put(c, "22", e + 3, 7)
    body.put(body.cell(1, frame), "110", e - 1, 10)


def main():
    for people, f in FITS.items():
        b = f"{people}-f"
        shirt, trousers = Layer(b, "shirt", "cloth"), Layer(b, "trousers", "wool")
        body = Layer(b, "body", "skin")
        for frame in range(4):
            front(shirt, trousers, body, f, 0, frame)
            front(shirt, trousers, body, f, 2, frame)
            side(shirt, trousers, body, f, frame)
            face(body, f, frame)
        for k in (shirt, trousers, body):
            px.write_indexed(k.a.astype(np.uint8), k.path)
    print("the five -f bodies are shaped")


if __name__ == "__main__":
    main()
