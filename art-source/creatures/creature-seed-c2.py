#!/usr/bin/env python3
"""creature-seed-c2: the Cold Deeps creature sheets of note 141 (C2a), a first seed for a shape pass.

Writes art-source/creatures/<name>.png: indexed on the shared palette, index 0 transparent, 16 by 16
cells. Walkers (frostnibbler, icicle-hopper, nabbler): 4 columns by 3 rows, row 0 down, row 1 up,
row 2 right (left is the game's mirror). Walk frames: 0 and 2 contact (one side or diagonal planted,
the other lifted and reaching), 1 and 3 passing (body up 1 px, legs under; 1 lifts the right or front
feet, 3 the left or back ones). The hopper's four frames are crouch, push, air, land.
Loopers (cave-bat, blue-gloop): 4 by 1, facing right; the bat flaps (up, level, down, level), the blue
gloop is gloop.png with its green leaf ramp swapped for the water ramp, step for step.
Feet touch row 15; the bat's bottom is row 11. Light top left, dark outline per part.
Band colours: frost blue, pale ice. Ramps: glass (nibbler), azure + water outline (hopper),
shoal + silver + stone (nabbler), water + void + glass edge (bat), water (blue gloop). All core ramps.

Seed rule (art-source/README.md): run once; the shape pass follows, then the PNGs are the source
and this seed is frozen. Set FROZEN True when that is done.
"""
import os
import sys

import numpy as np

FROZEN = False
if FROZEN:
    sys.exit("creature-seed-c2.py is frozen: the PNGs are the source now")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 16
I = px.INDEX_OF
CH = {
    # frostnibbler: glass body, limewash frost tufts and teeth
    "o": I[("azure", 0)], "a": I[("glass", 1)], "b": I[("glass", 2)], "c": I[("glass", 3)],
    "d": I[("limewash", 5)], "e": I[("limewash", 6)], "k": I[("void", 0)], "p": I[("linen", 1)],
    # icicle hopper: azure body, water 0 outline, glass icicles
    "W": I[("water", 0)], "x": I[("azure", 1)], "y": I[("azure", 2)], "z": I[("azure", 3)], "Z": I[("azure", 4)],
    # nabbler: shoal hood, silver skin, stone sack
    "H": I[("shoal", 0)], "h": I[("shoal", 1)], "i": I[("shoal", 2)], "j": I[("shoal", 3)],
    "S": I[("silver", 0)], "M": I[("silver", 2)], "m": I[("silver", 3)], "n": I[("silver", 4)],
    "R": I[("stone", 0)], "r": I[("stone", 2)], "s": I[("stone", 3)],
    # cave bat: water body, glass frost edge
    "u": I[("water", 1)], "v": I[("water", 2)], "w": I[("water", 0)],
}


class Cell:
    def __init__(self):
        self.a = np.zeros((N, N), np.uint8)

    def px(self, r, c, ch):
        if 0 <= r < N and 0 <= c < N and ch not in ". ":
            self.a[r, c] = CH[ch]

    def put(self, r, c, s):
        for i, ch in enumerate(s):
            self.px(r, c + i, ch)

    def ellipse(self, cx, cy, rx, ry, out, light, base, shade, lt=-0.4, st=0.4):
        ys, xs = np.mgrid[0:N, 0:N]
        inside = ((xs + 0.5 - cx) / rx) ** 2 + ((ys + 0.5 - cy) / ry) ** 2 <= 1.0
        pad = np.pad(inside, 1)
        edge = inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(N):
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
        ins = np.zeros((N, N), bool)
        for y in range(N):
            for x in range(N):
                px_, py_ = x + 0.5, y + 0.5
                a = ((y2 - y3) * (px_ - x3) + (x3 - x2) * (py_ - y3)) / den
                b = ((y3 - y1) * (px_ - x3) + (x1 - x3) * (py_ - y3)) / den
                ins[y, x] = a >= 0 and b >= 0 and 1 - a - b >= 0
        pad = np.pad(ins, 1)
        edge = ins & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(N):
            for x in range(N):
                if ins[y, x]:
                    self.px(y, x, out if edge[y, x] else fill)

    def poly(self, tris, out, fill):
        """Union of triangles with one outline around the whole shape."""
        ins = np.zeros((N, N), bool)
        for (x1, y1), (x2, y2), (x3, y3) in tris:
            den = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
            for y in range(N):
                for x in range(N):
                    qx, qy = x + 0.5, y + 0.5
                    a = ((y2 - y3) * (qx - x3) + (x3 - x2) * (qy - y3)) / den
                    b = ((y3 - y1) * (qx - x3) + (x1 - x3) * (qy - y3)) / den
                    if a >= 0 and b >= 0 and 1 - a - b >= 0:
                        ins[y, x] = True
        pad = np.pad(ins, 1)
        edge = ins & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(N):
            for x in range(N):
                if ins[y, x]:
                    self.px(y, x, out if edge[y, x] else fill)

    def top(self, x):
        col = np.nonzero(self.a[:, x])[0]
        return int(col[0]) if len(col) else None

    def leg(self, x, hy, dx, lift, fill, foot, width=2):
        """A 2 px stub from the hip (hy, x) to a foot at x + dx, on row 15 (14 when lifted)."""
        fr = 14 if lift else 15
        for r in range(hy, fr + 1):
            t = (r - hy) / max(1, fr - hy)
            cc = x + round(dx * t)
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
    out = np.zeros((len(cells_by_row) * N, 4 * N), np.uint8)
    for r, row in enumerate(cells_by_row):
        for c, cell in enumerate(row):
            out[r * N:(r + 1) * N, c * N:(c + 1) * N] = cell.a
    return out


BOB = [0, 1, 0, 1]
# two legged pose per frame as (left or near dx, left lift, right or far dx, right lift)
BIPED = [(-1, False, 1, True), (0, False, 0, True), (-1, True, 1, False), (0, True, 0, False)]
# four legged side pose: near front, near rear, far front, far rear as (dx, lift)
QUAD = [((2, False), (-1, True), (1, True), (-2, False)),
        ((0, True), (0, False), (0, False), (0, True)),
        ((1, True), (-2, False), (2, False), (-1, True)),
        ((0, False), (0, True), (0, True), (0, False))]


# ---------------------------------------------------------------- Frostnibbler: a round frost shrew
def frostnibbler():
    def down(f):
        b = BOB[f]
        c = Cell()
        c.ellipse(4.2, 5 - b, 1.7, 1.7, "o", "c", "b", "a")
        c.ellipse(10.8, 5 - b, 1.7, 1.7, "o", "c", "b", "a")
        pose = BIPED[f]
        for x, dx, lift in ((4, pose[0] * 1, pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 13 - b, dx, lift, "b", "o")
        c.ellipse(7.5, 9 - b, 4.6, 4.2, "o", "c", "b", "a")
        c.px(8 - b, 5, "k"); c.px(8 - b, 10, "k")
        c.put(10 - b, 7, "pp")
        c.put(12 - b, 7, "ee")
        c.px(7 - b, 7, "c")
        return c

    def up(f):
        b = BOB[f]
        c = Cell()
        pose = BIPED[f]
        for x, dx, lift in ((4, pose[0], pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 13 - b, dx, lift, "b", "o")
        c.px(14, 7, "o"); c.px(14, 8, "o"); c.px(13, 7, "a"); c.px(13, 8, "a")
        c.ellipse(7.5, 9 - b, 4.6, 4.2, "o", "c", "b", "a")
        c.ellipse(4.2, 5 - b, 1.7, 1.7, "o", "c", "b", "a")
        c.ellipse(10.8, 5 - b, 1.7, 1.7, "o", "c", "b", "a")
        c.spikes([4, 7, 10], 3, "e", "e")
        c.put(9 - b, 6, "e"); c.put(8 - b, 9, "e"); c.put(11 - b, 8, "d")
        return c

    def right(f):
        b = BOB[f]
        c = Cell()
        q = QUAD[f]
        for x, (dx, lift), col in ((8, q[2], "a"), (3, q[3], "a")):
            c.leg(x, 12 - b, dx, lift, col, "o")
        c.put(8 - b, 0, "a"); c.put(7 - b, 0, "o"); c.put(9 - b, 0, "o")
        c.ellipse(6.5, 9 - b, 5, 3.8, "o", "c", "b", "a")
        c.spikes([3, 5, 7], 2, "e", "e")
        c.ellipse(10, 4.6 - b, 1.5, 1.5, "o", "c", "b", "a")
        c.ellipse(11, 9 - b, 3.3, 2.8, "o", "c", "b", "a")
        c.px(8 - b, 12, "k"); c.px(9 - b, 14, "p")
        c.px(11 - b, 13, "e"); c.px(12 - b, 13, "e"); c.px(11 - b, 12, "e")
        for x, (dx, lift) in ((9, q[0]), (4, q[1])):
            c.leg(x, 12 - b, dx, lift, "b", "o")
        return c
    return sheet([[down(f) for f in range(4)], [up(f) for f in range(4)], [right(f) for f in range(4)]])


# ---------------------------------------------------------------- Icicle Hopper: a squat frog with icicles
HOP_FRONT = [  # body (cx, cy, rx, ry), thigh y, thigh ry, thigh rx, thigh x offset, foot spread
    ((7.5, 11, 5.5, 3.3), (12.5, 2.3, 2.3, 2.6)),
    ((7.5, 8.5, 4.3, 4.6), (11, 3.0, 1.6, 4.2)),
    ((7.5, 6, 4.5, 3.8), (8.5, 2.0, 2.0, 3.6)),
    ((7.5, 11.5, 6, 2.8), (12.5, 2.0, 2.2, 2.0)),
]


def icicle_hopper():
    def front(f, up):
        c = Cell()
        (cx, cy, rx, ry), (ty, try_, trx, tx) = HOP_FRONT[f]
        for sx in (tx, 15 - tx):
            c.ellipse(sx, ty, trx, try_, "W", "z", "y", "x")
        c.ellipse(cx, cy, rx, ry, "W", "z", "y", "x")
        if f in (0, 3):
            for x in (2, 12):
                c.put(15, x, "WWW")
        elif f == 1:
            c.put(15, 3, "WWW"); c.put(15, 10, "WWW")
        top = int(cy - ry)
        for ex in (4.8, 10.2):
            c.ellipse(ex, top + 1.0, 1.9, 1.7, "W", "z", "y", "x")
            if not up:
                c.px(top + 1, int(ex), "c"); c.px(top + 1, int(ex) + 1, "k")
        if not up:
            c.put(int(cy + 0.5), 5, "WWWWWW")
            c.put(int(cy + 1.5), 6, "Z" * 4)
        c.spikes([5, 7, 9] if up else [7], 3 if up else 2, "b", "c")
        if up:
            c.put(top + 3, 4, "c"); c.put(top + 4, 10, "c")
        return c

    def right(f):
        c = Cell()
        if f == 0:  # crouch
            c.leg(10, 13, 1, False, "y", "W")
            c.ellipse(4.2, 12, 3, 2.4, "W", "z", "y", "x")
            c.put(15, 2, "WWWWWW")
            c.ellipse(6.5, 11, 5, 3.3, "W", "z", "y", "x")
            hx, hy, ey = 11, 10, 7.6
        elif f == 1:  # push, stretched
            c.ellipse(3.5, 11, 2, 3, "W", "z", "y", "x")
            c.put(15, 1, "WWWW")
            c.ellipse(6.5, 8, 5, 3.3, "W", "z", "y", "x")
            c.put(10, 12, "yW"); c.put(11, 13, "yW")
            hx, hy, ey = 11, 6.5, 4.1
        elif f == 2:  # air, legs trail
            c.ellipse(3.2, 8, 2.5, 2, "W", "z", "y", "x")
            c.put(10, 0, "WWW")
            c.ellipse(6.5, 6, 5, 3.3, "W", "z", "y", "x")
            c.put(8, 12, "yWW"); c.put(9, 11, "W")
            hx, hy, ey = 11, 4.5, 2.3
        else:  # land, flat
            c.leg(10, 13, 1, False, "y", "W")
            c.ellipse(4, 12.5, 3, 2.2, "W", "z", "y", "x")
            c.put(15, 1, "WWWWWW")
            c.ellipse(6.5, 11.5, 5.2, 3, "W", "z", "y", "x")
            hx, hy, ey = 11, 11, 8.6
        c.spikes([3, 5, 7], 3, "b", "c")
        c.ellipse(hx, hy, 3.2, 2.6, "W", "z", "y", "x")
        c.ellipse(11.5, ey, 1.5, 1.4, "W", "z", "y", "x")
        c.px(int(ey), 11, "c"); c.px(int(ey), 12, "k")
        c.put(int(hy + 1), 12, "WW")
        return c
    return sheet([[front(f, False) for f in range(4)], [front(f, True) for f in range(4)],
                  [right(f) for f in range(4)]])


# ---------------------------------------------------------------- Nabbler: a hooded little thief
def nabbler():
    SW = [(11, 9), (10, 10), (9, 11), (10, 10)]  # left and right hand rows (front view arm swing)

    def head_front(c, b, face):
        c.tri([(4.5, 3 - b), (4.5, 6.5 - b), (0.5, 3.5 - b)], "S", "m")
        c.tri([(10.5, 3 - b), (10.5, 6.5 - b), (14.5, 3.5 - b)], "S", "m")
        c.ellipse(7.5, 5 - b, 4.2, 3.8, "H", "j", "i", "h")
        if face:
            c.ellipse(7.5, 5.8 - b, 2.6, 2.0, "S", "n", "m", "M")
            c.px(5 - b, 6, "k"); c.px(5 - b, 9, "k"); c.put(6 - b, 7, "MM")
        else:
            c.put(2 - b, 7, "j")

    def front(f, up):
        b = BOB[f]
        c = Cell()
        pose = BIPED[f]
        for x, dx, lift in ((5, pose[0], pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 13 - b, dx, lift, "h", "H")
        if up:
            c.ellipse(7.5, 11 - b, 3.8, 3.1, "H", "j", "i", "h")
            c.ellipse(7.5, 10.5 - b, 3.2, 3.2, "R", "s", "r", "r")
            c.put(7 - b, 7, "RR")
        else:
            c.ellipse(7.5, 11 - b, 3.8, 3.1, "H", "j", "i", "h")
        for hand_x, row, arm in ((2, SW[f][0], 3), (12, SW[f][1], 11)):
            c.put(row - b, hand_x, "mm"); c.put(row - b + 1, hand_x, "mm"); c.put(row - b + 2, hand_x, "SS")
            c.put(row - b - 1, hand_x, "SS")
            c.px(row - b, arm if arm == 3 else arm, "i")
        head_front(c, b, not up)
        return c

    def right(f):
        b = BOB[f]
        c = Cell()
        q = BIPED[f]
        far = ((7, q[2], q[3]),)
        for x, dx, lift in far:
            c.leg(x + 1, 13 - b, dx * 2, lift, "h", "H")
        c.ellipse(3.8, 9 - b, 2.8, 3.2, "R", "s", "r", "r")
        c.put(6 - b, 3, "RR")
        c.ellipse(7, 10 - b, 3.8, 3.3, "H", "j", "i", "h")
        for x, dx, lift in ((6, q[0] * 2, q[1]),):
            c.leg(x, 13 - b, dx, lift, "i", "H")
        c.tri([(7.5, 4 - b), (10, 3.5 - b), (6, 0.5 - b)], "S", "m")
        c.ellipse(10, 5 - b, 3.6, 3.3, "H", "j", "i", "h")
        c.ellipse(11.5, 6 - b, 2.1, 1.8, "S", "n", "m", "M")
        c.px(5 - b, 12, "k"); c.px(6 - b, 13, "M")
        ax = [(9, 13), (10, 12), (8, 13), (10, 12)][f]
        c.put(ax[0] - b, 10, "iii" if ax[1] == 13 else "ii")
        c.ellipse(ax[1] + 0.2, ax[0] + 0.5 - b, 1.3, 1.3, "S", "n", "m", "M")
        return c
    return sheet([[front(f, False) for f in range(4)], [front(f, True) for f in range(4)],
                  [right(f) for f in range(4)]])


# ---------------------------------------------------------------- Cave Bat: front view, head turned right
def cave_bat():
    # wing tip (x, y) per frame for the left wing; the right wing mirrors it
    # left wing (tip, trailing corner) per frame; the right wing mirrors it
    WING = [((0.5, 1.0), (0.5, 8.0)), ((0.0, 5.5), (1.0, 10.5)), ((1.0, 12.0), (0.5, 8.0)), ((0.0, 5.5), (1.0, 10.5))]
    out = []
    for f in range(4):
        b = 1 if f == 2 else 0
        c = Cell()
        (tx, ty), (rx_, ry_) = WING[f]
        for sgn in (1, -1):
            def X(x):
                return x if sgn == 1 else 16 - x
            sh, bt, tp, tr = (X(6.5), 6.5 - b), (X(6.5), 10.8 - b), (X(tx), ty), (X(rx_), ry_)
            c.poly([(sh, tp, tr), (sh, tr, bt)], "w", "u")
            c.px(int(ty), int(tp[0]), "c")
            c.px(int(ry_), int(tr[0]), "c")
            c.px(int((ty + ry_) / 2), int((tx + rx_) / 2 + 1) if sgn == 1 else 14 - int((tx + rx_) / 2), "b")
        c.ellipse(8, 8.5 - b, 3, 2.5, "w", "v", "u", "w")
        c.px(5 - b, 6, "w"); c.px(5 - b, 10, "w"); c.px(6 - b, 6, "u"); c.px(6 - b, 10, "u")
        c.px(7 - b, 7, "c"); c.px(7 - b, 9, "c")
        out.append(c)
    return sheet([out])


def blue_gloop():
    g = px.read_indexed(os.path.join(HERE, "gloop.png")).copy()
    for s in range(6):
        g[g == I[("leaf", s)]] = I[("water", s)]
    return g


def main():
    for name, fn in (("frostnibbler", frostnibbler), ("icicle-hopper", icicle_hopper), ("nabbler", nabbler),
                     ("cave-bat", cave_bat), ("blue-gloop", blue_gloop)):
        px.write_indexed(fn(), os.path.join(HERE, f"{name}.png"))
        print("wrote", name)


if __name__ == "__main__":
    main()
