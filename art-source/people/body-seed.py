#!/usr/bin/env python3
"""FROZEN: the PNGs in this folder carry the shape pass of 2026-12-04 (issue #1056, package
3b: shaped side head and arm, longer legs, lower hat brim). They are the source now. Do
not rerun this seed, not even with --force: it would erase that hand pass.

body-seed: seeds the player's layers on the note 15 body (issue #1056 package 3).

Writes one indexed PNG per layer into art-source/people/: 4 columns (walk frames 0 to 3)
by 3 rows (down, right, up) of 16 by 32 cells, 64 by 96 pixels. Left is the right row
mirrored at load. Stacking the same cell of every layer back to front (hair-short-back,
body, boots, trousers, shirt, hair-short-front, hat) gives the finished picture.

Each recolourable layer is drawn on one ramp only, step 0 the outline, so the game maps
the ramp's steps to a look colour's tones: body `skin` (plus fixed eye pixels, eye white
`linen 4` and pupil `hair 0`), hair `hair`, shirt `cloth`, trousers and boots `wool`. The
hat keeps its own colours (`thatch` straw, a `cloth` band).

Walk (note 15): frames 0 and 2 stand, 1 and 3 step; on 1 and 3 everything above the
legs (head, hair, hat, shirt, arms, belt) drops one pixel. Arms swing opposite the feet
in the down and up rows; the legs scissor in the side row. Feet on the bottom row.

Seed rule (art-source/README.md): run once; after the shape pass the PNGs are the source
and this script is frozen. It refuses to write over existing PNGs without --force; --out
writes to another folder for a trial.
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 32
DIRS = ["down", "right", "up"]
LAYERS = ["hair-short-back", "body", "boots", "trousers", "shirt", "hair-short-front", "hat"]
RAMP = {"body": "skin", "boots": "wool", "trousers": "wool", "shirt": "cloth",
        "hair-short-front": "hair", "hair-short-back": "hair"}
# Frame: (bob, swing, legs). swing +1: the screen left arm back (hand up), the right one
# forward (hand down); -1 the other way. legs: which foot is lifted (down, up) or which
# leg is in front (right).
FRAMES = [(0, 0, None), (1, 1, "a"), (0, 0, None), (1, -1, "b")]

# Fixed pixels drawn in a layer off its ramp.
SPECIAL = {"e": ("linen", 4), "p": ("hair", 0),
           # hat: straw on thatch, band on cloth
           "0": ("thatch", 0), "2": ("thatch", 2), "3": ("thatch", 3), "4": ("thatch", 4),
           "5": ("thatch", 5), "6": ("thatch", 6), "7": ("thatch", 7),
           "b": ("cloth", 1), "B": ("cloth", 2)}


class Cell:
    """One layer's 16 by 32 cell as palette indices."""

    def __init__(self, ramp):
        self.ramp = ramp
        self.a = np.zeros((H, W), np.uint8)

    def idx(self, ch):
        if self.ramp is None or ch in "ep":
            return px.INDEX_OF[SPECIAL[ch]]
        return px.INDEX_OF[(self.ramp, int(ch))]

    def put(self, rows, y0, x0=0):
        """Paint text rows (digit = step, `.` = leave) with the top left at (x0, y0)."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                x, y = x0 + dx, y0 + dy
                if ch == "." or not (0 <= x < W and 0 <= y < H):
                    continue
                self.a[y, x] = self.idx(ch)

    def dot(self, x, y, ch):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = self.idx(ch)

    def clear(self, x, y):
        if 0 <= x < W and 0 <= y < H:
            self.a[y, x] = 0


def check(rows):
    for r in rows:
        assert len(r) == W, (len(r), r)
    return rows


# ---- heads ------------------------------------------------------------------------------
HEAD = {
    "down": check([
        "....00000000....",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0544444430...",
        "...0544444430...",
        "...0544444430...",
        "..035ep44pe330..",
        "..034ep44pe330..",
        "...0544444430...",
        "...0444224430...",
        "....03333220....",
        ".....012210.....",
    ]),
    "right": check([
        "....00000000....",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0442144ep40..",
        "...0442144ep450.",
        "...04444444430..",
        "...04444444130..",
        "....033333320...",
        ".....012210.....",
    ]),
    "up": check([
        "....00000000....",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444440...",
        "...0444444430...",
        "...0444444430...",
        "...0444444430...",
        "..03444444430...",
        "..03444444430...",
        "...0444444430...",
        "...0444444330...",
        "....03333220....",
        ".....012210.....",
    ]),
}
HEAD_Y = 2
# The up row's ears: the right one too (the head template is drawn from the down one).
UP_EAR = [(12, 10, "3"), (13, 10, "0"), (12, 11, "3"), (13, 11, "0")]

HAIR = {
    "down": check([
        "....00000000....",
        "...0345543330...",
        "..034554333330..",
        "..045543333320..",
        "..044333333320..",
        "..043333333220..",
        "..032233233220..",
        "..0212..2..120..",
        "..01.11..11.10..",
    ]),
    "right": check([
        "....00000000....",
        "...0345543330...",
        "..034554333330..",
        "..045543333320..",
        "..044333333320..",
        "..043333333320..",
        "..043333332220..",
        "..03323221210...",
        "..0332210.11....",
        "..03221.........",
        "..02221.........",
        "..0221..........",
        "...010..........",
    ]),
    "up": check([
        "....00000000....",
        "...0345543330...",
        "..034554333330..",
        "..045543333320..",
        "..044333333320..",
        "..043333333220..",
        "..043332333220..",
        "..033323332220..",
        "..032333232210..",
        "...0233232210...",
        "...0223222210...",
        "...0122212110...",
        "....01211210....",
    ]),
}
HAIR_Y = 1

HAT = {
    "down": check([
        ".....000000.....",
        "....05665440....",
        "....05554430....",
        "....0bBBBbb0....",
        "..000544443000..",
        ".05666555544430.",
        ".03333333333220.",
        "..000000000000..",
    ]),
    "right": check([
        ".....000000.....",
        "....05665440....",
        "....05554430....",
        "....0bBBBbb0....",
        ".00005444430000.",
        ".05666555544430.",
        "..000000000000..",
        "................",
    ]),
    "up": check([
        ".....000000.....",
        "....05665440....",
        "....05554430....",
        "....0bBBBbb0....",
        "..000bBBBbb000..",
        ".05666555544430.",
        ".03333333333220.",
        "..000000000000..",
    ]),
}
HAT_Y = 0

# ---- shirts (rows 15 to 21) ------------------------------------------------------------
SHIRT_Y = 15
SHIRT = {
    "down": check([
        "..00332..23300..",
        "...0433223320...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
    ]),
    "up": check([
        "..00333333300...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
        "...0433333320...",
    ]),
    "right": check([
        "...000333300....",
        "....04333320....",
        "....04333320....",
        "....04333320....",
        "....04333320....",
        "....04333320....",
        "....04333320....",
    ]),
}
for _d in ("down", "up"):  # the round shoulder into the sleeve tops
    SHIRT[_d][0] = SHIRT[_d][0][:2] + "00" + SHIRT[_d][0][4:12] + "00" + SHIRT[_d][0][14:]


def front_arms(shirt, body, by, swing):
    """Down and up rows: sleeves on cols 1 to 2 and 13 to 14, hands below them. swing
    +1 lifts the left hand a pixel and drops the right one."""
    for side, (out, fill, hand) in ((-1, (1, 2, "4")), (1, (14, 13, "3"))):
        a = -swing if side < 0 else swing
        end = SHIRT_Y + 6 + a + by  # the cuff row
        for y in range(SHIRT_Y + 1 + by, end + 1):
            shirt.dot(out, y, "0")
            shirt.dot(fill, y, "1" if y == end else ("4" if side < 0 else "2"))
        shirt.dot(fill, SHIRT_Y + by, "0")
        # hand: two rows and a bottom outline; the inner side lies on the trousers' outline
        body.dot(out, end + 1, "0")
        body.dot(fill, end + 1, hand)
        body.dot(out, end + 2, "0")
        body.dot(fill, end + 2, "3" if side < 0 else "2")
        body.dot(out, end + 3, "0")
        body.dot(fill, end + 3, "0")


def side_arm(shirt, body, by, swing):
    """Right row: the near arm over the torso. swing -1 forward, 0 hanging, +1 back.
    The shirt is cleared where the hand and its outline lie, so the body layer shows."""
    sx = {0: 0, -1: 1, 1: -1}[swing]  # where the forearm and hand go
    top = SHIRT_Y + 1 + by
    for y in range(top, top + 3):  # upper arm, outlined over the torso
        shirt.put(["0430"], y, 6)
    shirt.put(["0420"], top + 3, 6 + sx)  # forearm, leaning with the swing
    hx, hy = 7 + 2 * sx, top + 4
    hand = [(hx, hy, "4"), (hx + 1, hy, "3")]
    ring = [(hx - 1, hy, "0"), (hx + 2, hy, "0"), (hx, hy + 1, "0"), (hx + 1, hy + 1, "0")]
    for x, yy, ch in hand + ring:
        shirt.clear(x, yy)
        body.dot(x, yy, ch)


# ---- legs ------------------------------------------------------------------------------
def front_legs(trousers, boots, by, lift, back):
    """Down and up rows. Belt at row 22 + bob, hips, a crotch row, then two legs on cols
    3 to 6 and 9 to 12 down to the boots. lift `a` raises the left foot, `b` the right."""
    wy = 22 + by
    belt = "...0111111110..." if back else "...0111441110..."
    trousers.put(check([belt,
                        "...0433333320...",
                        "...0433333320...",
                        "...0433003320..."]), wy)
    for side, x0, fill in (("a", 3, "43"), ("b", 9, "32")):
        top = 29 - (1 if lift == side else 0)  # the boot's top row
        for y in range(wy + 4, top):
            trousers.put(["0" + ("11" if y == top - 1 else fill) + "0"], y, x0)
        boots.put(["0210", "0430" if x0 == 3 else "0320", "0000"], top, x0)


def side_legs(trousers, boots, by, front):
    """Right row: belt and hips on cols 4 to 11, then the legs scissor. front `a` puts
    the near leg forward, `b` back, None stands with the legs together."""
    wy = 22 + by
    trousers.put(check(["....01111140....",
                        "....04333320....",
                        "....04333320...."]), wy)
    hip = 7  # left column of a leg's two fill pixels at the hip
    feet = {None: (6, 8), "a": (4, 10), "b": (10, 4)}[front]  # (far, near) foot columns
    for leg, fx in (("far", feet[0]), ("near", feet[1])):
        fill = "21" if leg == "far" else "43"
        y0, y1 = wy + 3, 28
        for y in range(y0, y1 + 1):
            t = (y - y0 + 1) / (y1 - y0 + 1)
            x = round(hip + (fx - hip) * t)
            trousers.put(["0" + ("11" if y == y1 else fill) + "0"], y, x - 1)
        bx = fx - 1
        toe = "0" + ("22" if leg == "far" else "43") + "20"
        boots.put(["0" + ("11" if leg == "far" else "21") + "0", toe, "00000"], 29, bx)


def frame(d, f):
    by, swing, legs = FRAMES[f]
    c = {k: Cell(RAMP.get(k)) for k in LAYERS}
    head = HEAD["up" if d == "up" else d]
    c["body"].put(head, HEAD_Y + by)
    if d == "up":
        for x, y, ch in UP_EAR:
            c["body"].dot(x, y + by, ch)
    c["hair-short-front"].put(HAIR[d], HAIR_Y + by)
    c["hat"].put(HAT[d], HAT_Y + by)
    c["shirt"].put(SHIRT[d], SHIRT_Y + by)
    if d == "right":
        side_arm(c["shirt"], c["body"], by, swing)
        side_legs(c["trousers"], c["boots"], by, legs)
    else:
        front_arms(c["shirt"], c["body"], by, swing if d == "down" else -swing)
        front_legs(c["trousers"], c["boots"], by, legs, d == "up")
    return c


def build():
    sheets = {k: np.zeros((H * 3, W * 4), np.uint8) for k in LAYERS}
    for r, d in enumerate(DIRS):
        for f in range(4):
            c = frame(d, f)
            for k in LAYERS:
                sheets[k][r * H:(r + 1) * H, f * W:(f + 1) * W] = c[k].a
    return sheets


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--force", action="store_true", help="write over existing PNGs")
    ap.add_argument("--out", default=HERE, help="folder to write to (a trial)")
    a = ap.parse_args()
    sheets = build()
    for k, s in sheets.items():
        p = os.path.join(a.out, f"{k}.png")
        if os.path.exists(p) and not a.force and a.out == HERE:
            sys.exit(f"{p} exists: the PNG is the source; --force to reseed")
        px.write_indexed(s, p)
    print(f"wrote {len(sheets)} layers to {a.out}")


if __name__ == "__main__":
    main()
