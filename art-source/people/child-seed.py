#!/usr/bin/env python3
"""child-seed: the halfling child bodies of note 121 ruling 19, from the adult halfling sheets.

FROZEN: the body layers (body, shirt, trousers, boots) in walk/halfling-child-<f|m>/ carry the
shape pass of 2026-12-05 (package V2b) and are the source now; this seed refuses to write them.
The four children's hairstyles (FROZEN_HAIR: curls-mop, pigtails, bob-fringe, tufts) were
checked and hand fixed on the shaped bodies in the same pass, so `--hair` skips them too; it
still rewrites the other hairstyles from the adult halfling sheets.

Writes art-source/people/walk/halfling-child-<f|m>/<layer>.png from walk/halfling-<f|m>/, for
every layer there (body, shirt, trousers, boots, hat-free hair: hair-short and the 29 other
styles). One transform per cell, the same for every layer, so the layers stay in register:

  1. Rows out (CUT): two belly rows of the torso, the belt row the belly hangs over, one leg
     row and one boot row. The torso rows bob with the walk (hair-seed BOB: frames 1 and 3
     are a row lower down to the hips), so the torso rows cut follow the bob; the legs and
     boots stand still. What is left drops to the feet, so the soles stay on rows 33 to 35
     (PLAYER_ORIGIN_Y 34/36) and the head, the shared head, comes 5 rows lower.
  2. Slimmer (down and up rows only): the torso rows left (shoulders to belt) lose a column
     each side of the middle, so the belly's full 16 columns come in to 14 and the arms and
     hands sit a pixel closer. The right row is already narrow.

Heights, hair top to sole: adult halfling 28 rows (hair top 8), child 23 (hair top 13). Head
offset against the human +8 (the adult halfling's +3, plus 5). Hair layers come from the
adult halfling's derived sheets, so rerun after hair-derive.py:
`python3 art-source/people/child-seed.py --hair` rewrites only hair, never FROZEN_HAIR; with
no flag it refuses (the body layers are frozen).
"""
import glob
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 36
WALK = os.path.join(HERE, "walk")
BOB = [0, 1, 0, 1]
DOWN, RIGHT, UP = 0, 1, 2
ROWS = 5  # how much shorter than the adult halfling
# Rows cut, on the adult idle frame: (row, bobs). Torso 22 to 26 keeps 22, 23 and 26; the
# belt and hands 27 to 29 keep 27 and 29; legs 30 to 32 keep 30 and 32; boots keep 33, 35.
CUT = [(24, True), (25, True), (28, True), (31, False), (34, False)]
# Torso rows squeezed (adult idle rows, bobbing): shoulders to the belt.
SQUEEZE = (22, 27)
BODY_LAYERS = ("body", "shirt", "trousers", "boots")
# Hand shaped in package V2b (the four children's styles): the seed never writes these.
FROZEN_HAIR = {"curls-mop", "pigtails", "bob-fringe", "tufts"}


def child_cell(c, row, frame):
    b = BOB[frame]
    cut = {r + (b if bobs else 0) for r, bobs in CUT}
    assert len(cut) == ROWS
    out = np.zeros_like(c)
    if row in (DOWN, UP):
        c = c.copy()
        for y in range(SQUEEZE[0] + b, SQUEEZE[1] + b + 1):
            line = c[y].copy()
            # Columns 0 to 6 move right by one, 9 to 15 left by one; 7 and 8 (the middle) stay
            # and old 6 and 9 go under them.
            new = np.zeros_like(line)
            new[1:7] = line[0:6]
            new[7:9] = line[7:9]
            new[9:15] = line[10:16]
            c[y] = new
    keep = [y for y in range(H) if y not in cut]
    out[ROWS:] = c[keep]
    return out


def child_sheet(a, what):
    if a.shape != (3 * H, 4 * W):
        raise SystemExit(f"{what} is {a.shape[1]} by {a.shape[0]}, not 64 by 108")
    out = np.zeros_like(a)
    for r in range(3):
        for f in range(4):
            c = a[r * H:(r + 1) * H, f * W:(f + 1) * W]
            out[r * H:(r + 1) * H, f * W:(f + 1) * W] = child_cell(c, r, f)
    return out


def main():
    if "--hair" not in sys.argv[1:]:
        raise SystemExit("child-seed is FROZEN: the body layers carry the shape pass (V2b) and "
                         "are the source; only --hair (styles outside FROZEN_HAIR) is allowed")
    n = 0
    for s in ("f", "m"):
        src = os.path.join(WALK, f"halfling-{s}")
        dst = os.path.join(WALK, f"halfling-child-{s}")
        os.makedirs(dst, exist_ok=True)
        for path in sorted(glob.glob(os.path.join(src, "*.png"))):
            name = os.path.basename(path)[:-4]
            if not name.startswith("hair-"):
                continue
            style = name[len("hair-"):].rsplit("-", 1)[0]
            if style in FROZEN_HAIR:
                continue
            a = px.read_indexed(path)
            px.write_indexed(child_sheet(a, path), os.path.join(dst, f"{name}.png"))
            n += 1
    print(f"wrote {n} child sheets")


if __name__ == "__main__":
    main()
