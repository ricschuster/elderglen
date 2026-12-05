#!/usr/bin/env python3
"""eyes-split: the eye layer of note 121 (package A1), on the twelve bodies.

Until A1 the iris was a fixed pixel pair in body.png (hair step 0, beside the linen eye
white). This script moves it to its own layer, art-source/people/walk/<body>/eyes.png (the
same 64 by 108 sheet layout as body.png), on the hair ramp, which the game recolours to the
eye colour (`eyes` in PlayerLook and villager-looks.json):

  - an iris pixel is a hair step 0 pixel with an eye white (linen 4) left or right of it;
    other hair step 0 pixels (the female lash in the side view) stay in the body;
  - in the layer the upper iris pixel is step 0 (the pupil and the lid's shadow) and the
    lower one step 2 (the colour);
  - the iris is taken out of body.png (left transparent); the whites and outline stay.

One time: it refuses when a body's eyes.png exists (body.png no longer has the iris), so the
sheets are the source after it. `--check` only verifies that every body has an eye layer
that fills exactly the holes in its body sheet.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

WALK = os.path.join(HERE, "walk")
BODIES = [f"{p}-{s}" for p in ("human", "elf", "wizard", "halfling", "dwarf") for s in "mf"]
BODIES += ["halfling-child-m", "halfling-child-f"]
H0, H2 = px.INDEX_OF[("hair", 0)], px.INDEX_OF[("hair", 2)]
WHITE = px.INDEX_OF[("linen", 4)]


def iris(a):
    """The iris mask of a body sheet."""
    m = a == H0
    side = np.zeros_like(m)
    side[:, 1:] |= a[:, :-1] == WHITE
    side[:, :-1] |= a[:, 1:] == WHITE
    return m & side


def split(body):
    bpath = os.path.join(WALK, body, "body.png")
    epath = os.path.join(WALK, body, "eyes.png")
    if os.path.exists(epath):
        raise SystemExit(f"{epath} exists: the split is done, the sheets are the source")
    a = px.read_indexed(bpath)
    m = iris(a)
    for r in range(3):
        n = int(m[r * 36:(r + 1) * 36].sum())
        want = (16, 8, 0)[r]  # 4 a frame down, 2 a frame right, none from behind
        if n != want:
            raise SystemExit(f"{body} row {r}: {n} iris pixels, expected {want}")
    eyes = np.zeros_like(a)
    upper = m.copy()
    upper[1:] &= ~m[:-1]
    eyes[m] = H2
    eyes[upper] = H0
    px.write_indexed(eyes, epath)
    px.write_indexed(np.where(m, 0, a), bpath)


def check():
    for body in BODIES:
        e = px.read_indexed(os.path.join(WALK, body, "eyes.png"))
        a = px.read_indexed(os.path.join(WALK, body, "body.png"))
        if ((e != 0) & (a != 0)).any() or iris(a).any():
            raise SystemExit(f"{body}: the eye layer and the body sheet overlap")
    print(f"eyes: {len(BODIES)} bodies checked")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        for b in BODIES:
            split(b)
        check()
        print(f"eyes-split: wrote eyes.png and took the iris out of body.png on {len(BODIES)} bodies")
