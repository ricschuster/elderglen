#!/usr/bin/env python3
"""burrow-young-seed: the Brimmer young adults' burrow (note 126, BY1).

Writes objects/burrow-young.png and objects/burrow-young-winter.png (128 by 128, BY2c). The drawing is the
owner's MB3 young3() (scripts/art/mock_buildings.py), copied here and compacted to the 6 by 5
tile lot (note 127: 35, 55, door tile (38, 59)). The mock was 112 wide with the door at x 40 and
the lean-to of odd planks at the far right (78 to 110); the picture is at most 96 wide with the
door at x 56, so the whole house moves 16 right (door 40 to 56) and the lean-to goes to the
left side (1 to 28, was 78 to 110, 5 columns narrower, its slope mirrored so it leans on the
house). The low hump is narrower (half 22, was 32), the tall hump at 64 (was 48), the masonry
footing 24 to 86 (was 8 to 72), the windows at 36 and 78 (were 16 and 62), the chimney at 56
(was 40), the hat peg at 70. The cart is a small handcart by the door at 70 to 90 (was a longer
cart with shafts at 52 to 74 below the door row, which the foot row would cut) with its wheels
lifted to row 83; the crates are under the lean-to at 1 to 25 (were 80 to 110). Nothing is
scaled.
Winter sibling: snow on the mound tops, the chimney cap, the lean-to shingles, the crates, the
peg and the cart box; no speckle.
Anchor: the door's foot step (72, 127); door tile (36, 43), lot x 32, y 38, 8 by 6 tiles (BY2).

The seed of the shape pass (BY1b). Run from art-source/:
    python3 objects/burrow-young-seed.py
Once BY1b has run, set FROZEN = True: the PNGs are then the source and this script refuses to
write over them unless --force.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "art"))
import px  # noqa: E402
import mock_buildings as mb  # noqa: E402

FROZEN = True  # BY2c: the shape pass (burrow-young-shape-pass.py) has run at 128 by 128; the PNGs are the source
NAMES = ("burrow-young",)
I = px.INDEX_OF

for _n in NAMES:
    for _s in (".png", "-winter.png"):
        if FROZEN and os.path.exists(os.path.join(HERE, _n + _s)) and "--force" not in sys.argv:
            sys.exit(f"{_n}{_s} exists; it is the source now (use --force to reseed)")

LEDGE = {"hair", "cloth", "azure", "sage", "linen", "gold", "roof", "post", "shingle", "crop"}
W, H = 128, 128
DX, DY = 16, 40  # BY2c: 128 tall, foot row 127 (the shape pass redraws everything over this seed)
CRATES = ((3, 86, 10, 9), (14, 86, 10, 9), (8, 78, 10, 8))


class OC(mb.C):
    """The mock canvas with a drawing offset, so the BY1 coordinates move to the bigger lot."""

    ox = 0
    oy = 0

    def put(self, x, y, r, s):
        super().put(x + self.ox, y + self.oy, r, s)

    def ramp_at(self, x, y):
        return super().ramp_at(x + self.ox, y + self.oy)


def young():
    C, np = mb.C, mb.np
    c = OC(W, H, 43)
    c.oy = DY  # the lean-to keeps the left edge, moves down
    # the lean-to of odd planks, drawn first so the house stands in front of it
    c.rect(1, 54, 30, 87, "post", 1)
    r = np.random.default_rng(4)
    x = 2
    while x < 29:
        w = int(r.integers(3, 6))
        ramp, step = [("siding", 4), ("siding", 5), ("post", 3), ("wall", 3), ("siding", 3), ("amber", 2)][int(r.integers(0, 6))]
        top = 62 + int(r.integers(0, 3)) - (29 - x) // 8
        c.rect(x, top, min(x + w - 2, 29), 87, ramp, step)
        x += w
    mb.shingles(c, 0, 32, 50, 60, "shingle", 5, 4, 2)
    c.rect(1, 61, 30, 62, "post", 1)
    c.rect(4, 70, 25, 87, "wall", 0)
    c.rect(4, 70, 25, 71, "post", 1)
    c.line(8, 87, 8, 74, "stone", 3)
    c.rect(7, 72, 9, 74, "stone", 4)
    c.line(18, 87, 20, 74, "post", 3)
    c.rect(18, 72, 22, 73, "stone", 3)
    for (cx_, cy_, w_, h_) in CRATES:
        mb.crate(c, cx_, cy_, w_, h_)
    # the house: a lopsided pair of mounds, a low hump left, a taller one right (absolute
    # coordinates: mb.mound and the chimney write the array directly)
    c.ox = c.oy = 0
    mb.mound(c, 62, 32, 44, 78, 86, 110, footing=False)
    mb.mound(c, 90, 30, 42, 76, 86, 110, footing=False)
    c.masonry(36, 104, 118, 110, ch=3)
    mb.window_round(c, 50, 96, r=4)
    mb.window_round(c, 98, 96, r=4)
    mb.crooked_chimney(c, 58, 24, 62, w=8, lean=0.18)
    c.ox, c.oy = DX, DY
    # a small door, patched with a bright plank and a board across the foot
    mb.door_round(c, 56, 86, ("gold", 3), ("gold", 4), ("gold", 1))
    c.rect(50, 80, 56, 86, "cloth", 3)
    c.rect(50, 80, 56, 80, "cloth", 4)
    c.line(50, 86, 56, 80, "post", 1)
    c.rect(46, 70, 47, 71, "stone", 1)
    mb.hat_peg(c, 72, 66, 3)
    # a small handcart by the door, 4 further right than the rest of the house
    c.ox = DX + 4
    c.box(70, 74, 90, 80, ("post", 3), ("post", 1), ("post", 4))
    for wx in (74, 86):
        c.disc(wx, 83, 3, "post", 1)
        c.disc(wx, 83, 1.5, "post", 3)
        c.put(wx, 83, "stone", 3)
    for x in (72, 79):
        c.rect(x, 72, x + 5, 74, "crop", 3)
    c.outline()
    return c.a.copy()


def snow(a):
    h, w = a.shape
    out = a.copy()
    ramp = lambda x, y: px.RAMP_OF[a[y, x]] if 0 <= y < h and 0 <= x < w and a[y, x] else None
    S7, S5 = I[("lawn", 7)], I[("lawn", 5)]
    # the mounds and the chimney cap: a cap from each column's top edge in the house (x 24 to 88)
    for x in range(36, 121):
        y0 = next((y for y in range(h) if a[y, x] and px.RAMP_OF[a[y, x]] != "wool"), None)
        if y0 is None or y0 > 88:
            continue
        depth = int(round(2 + 3 * max(0.0, 1 - (y0 - 30) / 40))) + (x * 5) % 3 - 1
        if 57 <= x <= 67 and y0 < 64:
            depth = 3  # the chimney's cap
        for d in range(1, depth + 1):
            y = y0 + d
            if y >= h or ramp(x, y) is None:
                break
            out[y, x] = S7 if d < depth else S5
        out[y0, x] = S7
    # the lean-to shingles and the crates, the peg and the cart box: a hat on each open ledge
    for y in range(1, h):
        x = 0
        while x < w:
            if ramp(x, y) in LEDGE and ramp(x, y - 1) is None and (x < 40 or x > 90):
                x1 = x
                while x1 + 1 < w and ramp(x1 + 1, y) in LEDGE and ramp(x1 + 1, y - 1) is None:
                    x1 += 1
                for xx in range(x, x1 + 1):
                    out[y - 1, xx] = S7
                    out[y, xx] = S5
                x = x1
            x += 1
    return out


a = young()

px.write_indexed(a, os.path.join(HERE, "burrow-young.png"))
px.write_indexed(snow(a), os.path.join(HERE, "burrow-young-winter.png"))
print("wrote burrow-young and burrow-young-winter", a.shape)
