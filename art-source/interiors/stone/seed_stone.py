"""I2e (note 135 rulings 5 and 6): the cellar's own stone set, `int-stone-*`.

A cool, dim, plain stone room (as Stardew's cellar in kind): grey ashlar walls in courses, grey
irregular flags, no barrel vault rib, bare until casks stand in it. Same piece names as the human
set (`art-source/interiors/human/seed.py`) so the shell picker (`src/core/interior-shell.ts`)
draws it unchanged; the structure of every wall top comes from the human `render` rule with this
file's faces, flags and door swapped in. The stairs up are one slot: the `doorway` (the exit
cell, treads rising into the dark) and `stair-tread` (the wall rows below it).

    python3 art-source/interiors/stone/seed_stone.py          # seeds the PNGs once
    python3 art-source/interiors/stone/seed_stone.py --sheet  # the raw set sheet from the PNGs

Frozen like the human seed: the I2e2 shape pass (2026-12-13, `hand_i2e2.py`) has redrawn the flags,
faces and stairs, so the PNGs are now the source. It refuses to overwrite them; `--force` reseeds and
loses the shape pass, so do not use it. The functions below are the I2e seed only.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "human"))
import seed as human  # noqa: E402
from seed import px, TS, I  # noqa: E402


def K(s):
    return I("stone", s)


O = I("timber", 0)
VOID = human.VOID
RIM = [K(1), K(2), K(3), K(4), O, VOID]  # the rim swatch: lip, bevels, lit edge, outline, void

# The picker's pieces, as the human set names them (no fixtures, no wear: the cellar is bare).
ROWS = [
    ["face-plain-0", "face-plain-1"],
    ["cap-top", "cap-left", "cap-right", "cap-bottom", "corner-out-tl", "corner-out-tr",
     "corner-out-bl", "corner-out-br"],
    ["notch-left", "notch-right", "stub-top", "face-end-left", "face-end-right", "void"],
    ["flag-a", "flag-b", "flag-c", "flag-d", "passage", "doorway", "stair-tread"],
]


def face(kind):
    """A 16x48 ashlar face: courses of blocks 8 px high, staggered joints that wrap in x."""
    rng = np.random.default_rng({"plain-0": 21, "plain-1": 22}.get(kind, 23))
    a = np.full((48, 16), K(2), np.uint8)
    a[0:7] = K(1)  # under the cap line, in shade
    for course, y0 in enumerate((7, 15, 23, 31, 39)):
        a[y0] = K(1)  # the bed joint above the course
        cut = int(rng.integers(3, 8)) + (course % 2) * 5
        for jx in (cut % 16, (cut + 8) % 16):
            a[y0 + 1:y0 + 8, jx] = K(1)
        for x in range(16):  # a lit top edge on each block, a few dark specks
            if a[y0 + 1, x] == K(2) and rng.random() < 0.55:
                a[y0 + 1, x] = K(3)
        for _ in range(3):
            a[y0 + int(rng.integers(3, 8)), int(rng.integers(0, 16))] = K(1)
    a[41:47] = np.where(a[41:47] == K(3), K(2), a[41:47])
    a[44:47] = np.where(a[44:47] == K(2), K(1), a[44:47])  # the foot sits in shade
    a[47] = O
    return a


def _flag_block(variant):
    """A 48x48 block of grey flags. Joints cross the top and bottom edges at x 8 and 29 and the
    left and right edges at y 14 and 35, so every block joins every other on every edge."""
    rng = np.random.default_rng(60 + variant)
    a = np.full((48, 48), K(2), np.uint8)
    seg = []

    def v(x, y0, y1):
        seg.append((x, y0, x, y1))

    def h(y, x0, x1):
        seg.append((x0, y, x1, y))

    jy = int(rng.integers(10, 20))
    jx = int(rng.integers(17, 26))
    v(8, 0, jy + 1)
    v(29, 0, jy - 3)
    v(8, 47 - 9, 47)
    v(29, 47 - 12, 47)
    h(14, 0, 12 + variant)
    h(35, 0, 9)
    h(14, 36, 47)
    h(35, 37 - variant, 47)
    h(jy + 1, 8, jx + 4)
    v(jx + 4, jy - 3, 24)
    h(24, 8, 29)
    v(jx, 24, 38)
    h(37 - variant, jx, 47)
    h(24 + variant, 29, 40)
    v(jx + 14, 24 + variant, 35)
    for x0, y0, x1, y1 in seg:
        a[y0:y1 + 1, x0:x1 + 1] = K(1)
    mortar = a == K(1)
    for y in range(1, 47):  # a lit top edge under each horizontal joint, away from the block edges
        for x in range(2, 46):
            if not mortar[y, x] and mortar[y - 1, x] and rng.random() < 0.6:
                a[y, x] = K(3)
    for _ in range(14):  # a few dark specks, three pixels clear of the block edge
        x, y = int(rng.integers(3, 45)), int(rng.integers(3, 45))
        if not mortar[y, x]:
            a[y, x] = K(1)
    if variant == 3:  # flag-d: the one cracked flag
        for i, (x, y) in enumerate(((17, 27), (18, 28), (18, 29), (19, 30), (19, 31), (20, 32))):
            if not mortar[y, x]:
                a[y, x] = K(1)
    return a


def doorway():
    """The exit cell of a stair up through the top wall: jambs, then treads rising into the dark."""
    a = np.full((16, 16), VOID, np.uint8)
    for y0, nose, body in ((2, K(2), K(1)), (6, K(3), K(2)), (10, K(4), K(3))):
        a[y0, 1:15] = nose
        a[y0 + 1:y0 + 4, 1:15] = body
    a[:, 0] = O
    a[:, 15] = O
    a[:, 1] = np.where(a[:, 1] == VOID, VOID, K(1))
    a[:, 14] = np.where(a[:, 14] == VOID, VOID, K(1))
    a[0:2, :] = VOID
    return a


def stair_tread():
    """The wall rows below the exit: the same treads, closer, between dim stone jambs."""
    a = np.zeros((16, 16), np.uint8)
    for y0 in (0, 8):
        a[y0, 1:15] = K(4)
        a[y0 + 1:y0 + 4, 1:15] = K(3)
        a[y0 + 4, 1:15] = K(2)
        a[y0 + 5:y0 + 8, 1:15] = K(1)
    a[:, 0] = O
    a[:, 15] = O
    a[:, 1] = K(1)
    a[:, 14] = K(1)
    a[3::8, 4:6] = K(4)
    return a


def passage():
    a = np.full((16, 16), K(2), np.uint8)
    a[:, 0] = K(1)
    a[0, :] = K(1)
    a[:, :3] = K(1)
    a[:, 13:] = K(1)
    return a


def build():
    # the human structure rule draws every wall top; give it this set's faces, flags and door
    human.face = face
    human.flag = lambda v: np.full((16, 16), K(2), np.uint8)  # the cap rule needs a floor only
    human.doorway = doorway
    human.C = lambda s: K((1, 2, 3, 4)[s])
    tiles = {f"face-{k}": face(k) for k in ("plain-0", "plain-1")}
    tiles["cap-top"] = human.cap_top()
    for n, (g, (cx, cy)) in human.CAPS.items():
        tiles[n] = human.cut(g, cx, cy)
    tiles["face-end-left"] = human.face_end("left")
    tiles["face-end-right"] = human.face_end("right")
    for i, n in enumerate(("flag-a", "flag-b", "flag-c", "flag-d")):
        tiles[n] = _flag_block(i)
    tiles["passage"] = passage()
    tiles["doorway"] = doorway()
    tiles["stair-tread"] = stair_tread()
    tiles["void"] = np.full((16, 16), VOID, np.uint8)
    return tiles


def load():
    return {n: px.read_indexed(os.path.join(HERE, n + ".png")) for r in ROWS for n in r}


def sheet(tiles, gap=2):
    rows = [[tiles[n] for n in r] for r in ROWS]
    wd = max(sum(t.shape[1] + gap for t in r) for r in rows) + gap
    ht = sum(max(t.shape[0] for t in r) + gap for r in rows) + gap
    out = np.zeros((ht, wd), np.uint8)
    y = gap
    for r in rows:
        x = gap
        for t in r:
            out[y:y + t.shape[0], x:x + t.shape[1]] = t
            x += t.shape[1] + gap
        y += max(t.shape[0] for t in r) + gap
    return out


def main():
    if "--sheet" in sys.argv:
        px.write_indexed(sheet(load()), os.path.join(HERE, "set-sheet.png"))
        print("wrote set-sheet.png from the PNGs")
        return
    existing = [n for r in ROWS for n in r if os.path.exists(os.path.join(HERE, n + ".png"))]
    if existing and "--force" not in sys.argv:
        sys.exit("seed_stone.py is frozen (%d PNGs exist); the shape pass owns them "
                 "(--force reseeds and loses it)" % len(existing))
    tiles = build()
    for n, a in tiles.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    px.write_indexed(sheet(tiles), os.path.join(HERE, "set-sheet.png"))
    print(f"wrote {len(tiles)} tiles and set-sheet.png to {os.path.relpath(HERE, ROOT)}")


if __name__ == "__main__":
    main()
