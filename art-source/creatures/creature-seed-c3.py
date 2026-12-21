#!/usr/bin/env python3
"""creature-seed-c3: the Ember Deeps creature sheets of note 141 (C3a), a first seed for a shape pass.

Writes art-source/creatures/<name>.png: indexed on the shared palette, index 0 transparent.
Walkers: cinder-pup (16 by 16 cells) and old-digger (16 by 32 cells, person height, ruling 2), 4 columns
by 3 rows, row 0 down, row 1 up, row 2 right (left is the game's mirror). Walk frames: 0 and 2 contact,
1 and 3 passing (body up 1 px; 1 lifts the right or front feet, 3 the left or back ones).
Loopers (lanternmoth, ember-gloop): 4 by 1, facing right; the moth flaps (up, level, down, level with the
tips raised), the ember gloop is gloop.png with its green leaf ramp swapped for the cloth ramp, step for step.
Feet touch the bottom row of the cell (row 15, row 31 for the Digger); the moth's bottom is row 11.
Light top left, dark outline per part. Band colours: red, char and glow. Ramps: stone 0 and bark 0 char with
amber and gold glow and roof ember tufts (pup); cream bones, void sockets with amber glow, amber rust pick,
bark cap (digger); gold glow body and cloth wings with roof edges (moth); cloth (ember gloop). All core ramps.

Seed rule (art-source/README.md): run once; the shape pass follows, then the PNGs are the source
and this seed is frozen. Set FROZEN True when that is done.
"""
import os
import sys

import numpy as np

FROZEN = False
if FROZEN:
    sys.exit("creature-seed-c3.py is frozen: the PNGs are the source now")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 16
I = px.INDEX_OF
CH = {
    # cinder pup: char body, ember cracks and tufts, bright eye
    "o": I[("void", 0)], "a": I[("stone", 0)], "b": I[("stone", 1)], "c": I[("stone", 2)], "q": I[("bark", 0)],
    "e": I[("amber", 3)], "f": I[("roof", 4)], "g": I[("gold", 3)], "h": I[("gold", 4)], "r": I[("roof", 3)],
    # old digger: soot warm bones, rust pick, cap
    "O": I[("cream", 0)], "m": I[("cream", 1)], "M": I[("cream", 2)], "n": I[("cream", 3)], "t": I[("cream", 4)],
    "P": I[("amber", 1)], "p": I[("amber", 2)], "w": I[("bark", 3)], "W": I[("bark", 1)],
    "C": I[("bark", 2)], "D": I[("bark", 0)], "E": I[("amber", 4)],
    # lanternmoth: gold glow body, char red wings
    "u": I[("cloth", 1)], "v": I[("cloth", 2)], "x": I[("cloth", 0)], "y": I[("roof", 4)], "z": I[("amber", 1)],
}


class Cell:
    def __init__(self, h=N):
        self.h = h
        self.a = np.zeros((h, N), np.uint8)

    def px(self, r, c, ch):
        if 0 <= r < self.h and 0 <= c < N and ch not in ". ":
            self.a[r, c] = CH[ch]

    def put(self, r, c, s):
        for i, ch in enumerate(s):
            self.px(r, c + i, ch)

    def ellipse(self, cx, cy, rx, ry, out, light, base, shade, lt=-0.4, st=0.4):
        ys, xs = np.mgrid[0:self.h, 0:N]
        inside = ((xs + 0.5 - cx) / rx) ** 2 + ((ys + 0.5 - cy) / ry) ** 2 <= 1.0
        pad = np.pad(inside, 1)
        edge = inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(self.h):
            for x in range(N):
                if inside[y, x]:
                    if edge[y, x]:
                        ch = out
                    else:
                        d = (y + 0.5 - cy) / ry
                        e = (x + 0.5 - cx) / rx
                        ch = light if d + e * 0.5 < lt else shade if d > st else base
                    self.px(y, x, ch)

    def tri(self, pts, out, fill):
        (x1, y1), (x2, y2), (x3, y3) = pts
        den = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        ins = np.zeros((self.h, N), bool)
        for y in range(self.h):
            for x in range(N):
                px_, py_ = x + 0.5, y + 0.5
                a = ((y2 - y3) * (px_ - x3) + (x3 - x2) * (py_ - y3)) / den
                b = ((y3 - y1) * (px_ - x3) + (x1 - x3) * (py_ - y3)) / den
                ins[y, x] = a >= 0 and b >= 0 and 1 - a - b >= 0
        pad = np.pad(ins, 1)
        edge = ins & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(self.h):
            for x in range(N):
                if ins[y, x]:
                    self.px(y, x, out if edge[y, x] else fill)

    def poly(self, tris, out, fill):
        """Union of triangles with one outline around the whole shape."""
        ins = np.zeros((self.h, N), bool)
        for (x1, y1), (x2, y2), (x3, y3) in tris:
            den = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
            for y in range(self.h):
                for x in range(N):
                    qx, qy = x + 0.5, y + 0.5
                    a = ((y2 - y3) * (qx - x3) + (x3 - x2) * (qy - y3)) / den
                    b = ((y3 - y1) * (qx - x3) + (x1 - x3) * (qy - y3)) / den
                    if a >= 0 and b >= 0 and 1 - a - b >= 0:
                        ins[y, x] = True
        pad = np.pad(ins, 1)
        edge = ins & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(self.h):
            for x in range(N):
                if ins[y, x]:
                    self.px(y, x, out if edge[y, x] else fill)

    def top(self, x):
        col = np.nonzero(self.a[:, x])[0]
        return int(col[0]) if len(col) else None

    def leg(self, x, hy, dx, lift, fill, foot, width=2, knee=0):
        """A 2 px stub from the hip (hy, x) to a foot at x + dx, on row 15 (14 when lifted)."""
        fr = self.h - 2 if lift else self.h - 1
        for r in range(hy, fr + 1):
            t = (r - hy) / max(1, fr - hy)
            cc = x + round(dx * t) + (knee if 0.25 < t < 0.7 else 0)
            for w in range(width):
                self.px(r, cc + w, foot if r == fr else fill)

    def spikes(self, xs, h, fill, tip):
        """Spikes standing on the top edge of what is drawn so far: 2 px base, 1 px tip."""
        for x in xs:
            t = self.top(x)
            if t is None:
                continue
            for k in range(1, h + 1):
                if k == h:
                    self.px(t - k, x, tip)
                else:
                    self.px(t - k, x, fill)
                    self.px(t - k, x + 1, fill)



def sheet(cells_by_row):
    h = cells_by_row[0][0].h
    out = np.zeros((len(cells_by_row) * h, 4 * N), np.uint8)
    for r, row in enumerate(cells_by_row):
        for c, cell in enumerate(row):
            out[r * h:(r + 1) * h, c * N:(c + 1) * N] = cell.a
    return out


BOB = [0, 1, 0, 1]
BIPED = [(-1, False, 1, True), (0, False, 0, True), (-1, True, 1, False), (0, True, 0, False)]
QUAD = [((2, False), (-1, True), (1, True), (-2, False)),
        ((0, True), (0, False), (0, False), (0, True)),
        ((1, True), (-2, False), (2, False), (-1, True)),
        ((0, False), (0, True), (0, True), (0, False))]


# ---------------------------------------------------------------- Cinder Pup: a little ember dog
def cinder_pup():
    def ears_down(c, b):
        c.tri([(3.2, 1.5 - b), (3.2, 5.5 - b), (6.4, 3.2 - b)], "o", "b")
        c.tri([(12.8, 1.5 - b), (12.8, 5.5 - b), (9.6, 3.2 - b)], "o", "b")

    def down(f):
        b = BOB[f]
        c = Cell()
        pose = BIPED[f]
        for x, dx, lift in ((4, pose[0], pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 13 - b, dx, lift, "b", "o")
        c.ellipse(7.5, 11 - b, 4.4, 3.0, "o", "b", "a", "q")
        c.px(10 - b, 5, "e"); c.px(11 - b, 6, "e"); c.px(11 - b, 10, "e"); c.px(12 - b, 9, "r")
        ears_down(c, b)
        c.ellipse(7.5, 6 - b, 3.9, 3.4, "o", "b", "a", "q")
        c.px(5 - b, 5, "h"); c.px(5 - b, 10, "h")
        c.put(7 - b, 6, "cccc"); c.put(8 - b, 7, "oo")
        c.px(3 - b, 7, "f"); c.px(3 - b, 8, "e"); c.px(4 - b, 8, "f")
        return c

    def up(f):
        b = BOB[f]
        c = Cell()
        pose = BIPED[f]
        for x, dx, lift in ((4, pose[0], pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 13 - b, dx, lift, "b", "o")
        c.ellipse(7.5, 11 - b, 4.4, 3.0, "o", "b", "a", "q")
        c.put(10 - b, 6, "e"); c.put(11 - b, 7, "ff"); c.px(9 - b, 8, "g"); c.px(12 - b, 9, "e")
        c.tri([(3.2, 1.5 - b), (3.2, 5.5 - b), (6.4, 3.2 - b)], "o", "b")
        c.tri([(12.8, 1.5 - b), (12.8, 5.5 - b), (9.6, 3.2 - b)], "o", "b")
        c.ellipse(7.5, 6 - b, 3.9, 3.4, "o", "b", "a", "q")
        c.px(5 - b, 7, "e"); c.px(6 - b, 8, "r")
        return c

    def right(f):
        b = BOB[f]
        c = Cell()
        q = QUAD[f]
        for x, (dx, lift) in ((8, q[2]), (3, q[3])):
            c.leg(x, 12 - b, dx, lift, "a", "o")
        # tail: ember tuft curling up at the back
        c.put(7 - b, 0, "f"); c.put(8 - b, 0, "e"); c.put(8 - b, 1, "f"); c.put(9 - b, 1, "a")
        c.ellipse(6.5, 10 - b, 5.0, 3.0, "o", "b", "a", "q")
        c.px(9 - b, 4, "e"); c.px(10 - b, 5, "e"); c.px(10 - b, 7, "r"); c.px(9 - b, 8, "g")
        c.tri([(8.6, 1.2 - b), (11, 4.4 - b), (7.4, 4.4 - b)], "o", "b")
        c.ellipse(10.6, 6.4 - b, 3.3, 2.9, "o", "b", "a", "q")
        c.put(7 - b, 12, "cc"); c.px(7 - b, 14, "o")
        c.px(5 - b, 11, "h")
        for x, (dx, lift) in ((9, q[0]), (4, q[1])):
            c.leg(x, 12 - b, dx, lift, "b", "o")
        return c
    return sheet([[down(f) for f in range(4)], [up(f) for f in range(4)], [right(f) for f in range(4)]])


# ---------------------------------------------------------------- Old Digger: a long dead miner, 16x32
def old_digger():
    H = 32

    def pick(c, x, top, b):
        """Rusty pick: wooden handle from top down 11 rows at column x, head across the top."""
        for r in range(top, top + 11):
            c.px(r - b, x, "w")
        c.put(top - b, x - 2, "PpppP"); c.put(top + 1 - b, x - 2, "P"); c.put(top + 1 - b, x + 2, "P")

    def cap(c, b, cx=7.5):
        c.ellipse(cx, 5.8 - b, 4.2, 2.6, "D", "C", "C", "W")
        c.put(7 - b, int(cx - 4.5), "DDDDDDDDD")

    def front(f, up):
        b = BOB[f]
        c = Cell(H)
        pose = BIPED[f]
        # bent legs: thigh, knee out, shin
        for x, dx, lift in ((4, pose[0], pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 25 - b, dx, lift, "n", "O", knee=(-1 if x == 4 else 1))
        # pelvis
        c.ellipse(7.5, 25 - b, 3.2, 1.8, "O", "n", "M", "m")
        # arms: the left hangs, the right holds the pick
        sw = [1, 0, -1, 0][f]
        for r in range(15, 24):
            c.px(r - b, 2 + (r > 19) * (sw), "n"); c.px(r - b, 3 + (r > 19) * (sw), "O")
        c.put(24 - b + 0, 1 + sw, "nn")
        pick(c, 13, 18, b) if not up else pick(c, 2, 18, b)
        # ribcage
        c.ellipse(7.5, 19 - b, 3.9, 4.4, "O", "M", "m", "m")
        for r in (16, 18, 20):
            c.put(r - b, 5, "nnnnnn")
        c.put(15 - b, 7, "MM")
        for r in range(15, 23):
            c.px(r - b, 7, "M") if r % 2 == 0 else c.px(r - b, 8, "M")
        # skull and cap
        c.ellipse(7.5, 10 - b, 3.7, 3.7, "O", "t", "n", "M")
        if not up:
            c.put(9 - b, 5, "oo"); c.put(10 - b, 5, "oo"); c.put(9 - b, 9, "oo"); c.put(10 - b, 9, "oo")
            c.px(10 - b, 6, "e"); c.px(10 - b, 10, "e")
            c.put(13 - b, 6, "tOtO"); c.px(12 - b, 7, "O")
        else:
            c.put(11 - b, 6, "MMMM")
        cap(c, b)
        return c

    def right(f):
        b = BOB[f]
        c = Cell(H)
        q = BIPED[f]
        # legs: far one first
        c.leg(7, 25 - b, q[2] * 2, q[3], "M", "O", knee=1)
        # far arm and the pick carried forward over the shoulder
        c.ellipse(6, 19 - b, 3.0, 4.6, "O", "M", "m", "m")
        for r in (16, 18, 20):
            c.put(r - b, 4, "nnn")
        for r in range(14, 24):
            c.px(r - b, 4 if r % 2 == 0 else 3, "n")
        c.ellipse(6.5, 25 - b, 2.6, 1.8, "O", "n", "M", "m")
        c.leg(5, 25 - b, q[0] * 2, q[1], "n", "O", knee=1)
        # arm forward and pick (handle slants from hand at the front up to the head behind)
        hand = (21 - b, 10)
        for k in range(9):
            c.px(hand[0] - k, hand[1] - (k * 5) // 9, "w")
        c.put(hand[0] - 9, 3, "PpppP"); c.px(hand[0] - 8, 3, "P"); c.px(hand[0] - 8, 7, "P")
        for r in range(15, 21):
            c.px(r - b, 8 + (r > 17), "n"); c.px(r - b, 9 + (r > 17), "O")
        c.put(21 - b, 9, "nn"); c.put(22 - b, 9, "OO")
        # head: stooped forward
        c.ellipse(9.5, 10 - b, 3.5, 3.5, "O", "t", "n", "M")
        c.put(9 - b, 10, "oo"); c.px(10 - b, 11, "e")
        c.put(13 - b, 10, "tO"); c.px(12 - b, 11, "O")
        c.ellipse(9, 5.8 - b, 4.0, 2.6, "D", "C", "C", "W")
        c.put(7 - b, 5, "DDDDDDDDD")
        return c
    return sheet([[front(f, False) for f in range(4)], [front(f, True) for f in range(4)],
                  [right(f) for f in range(4)]])


# ---------------------------------------------------------------- Lanternmoth: glowing body, char red wings
def lanternmoth():
    WING = [((0.5, 1.0), (0.5, 8.0)), ((0.0, 5.5), (1.0, 10.5)), ((1.0, 11.5), (0.5, 8.0)), ((0.0, 3.0), (1.0, 9.0))]
    out = []
    for f in range(4):
        b = 1 if f == 2 else 0
        c = Cell()
        (tx, ty), (rx_, ry_) = WING[f]
        for sgn in (1, -1):
            def X(x):
                return x if sgn == 1 else 16 - x
            sh, bt, tp, tr = (X(6.8), 6.0 - b), (X(6.8), 10.5 - b), (X(tx), ty), (X(rx_), ry_)
            c.poly([(sh, tp, tr), (sh, tr, bt)], "x", "u")
            c.px(int(ty), int(tp[0]), "y")
            c.px(int(ry_), int(tr[0]), "y")
            c.px(int((ty + ry_) / 2), int((tx + rx_) / 2 + 1) if sgn == 1 else 14 - int((tx + rx_) / 2), "v")
            c.px(int((ty + ry_) / 2) + 1, int((tx + rx_) / 2 + 2) if sgn == 1 else 13 - int((tx + rx_) / 2), "v")
        c.ellipse(8, 8.2 - b, 2.4, 3.3, "z", "h", "g", "e")
        c.ellipse(8.6, 4.0 - b, 1.9, 1.6, "z", "e", "e", "e")
        c.px(4 - b, 10, "o")
        c.px(2 - b, 9, "y"); c.px(1 - b, 10, "y"); c.px(2 - b, 7, "y"); c.px(1 - b, 6, "y")
        out.append(c)
    return sheet([out])


def ember_gloop():
    g = px.read_indexed(os.path.join(HERE, "gloop.png")).copy()
    for s in range(6):
        g[g == I[("leaf", s)]] = I[("cloth", s)]
    return g


def main():
    for name, fn in (("cinder-pup", cinder_pup), ("old-digger", old_digger), ("lanternmoth", lanternmoth),
                     ("ember-gloop", ember_gloop)):
        px.write_indexed(fn(), os.path.join(HERE, f"{name}.png"))
        print("wrote", name)


if __name__ == "__main__":
    main()
