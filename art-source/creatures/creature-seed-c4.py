#!/usr/bin/env python3
"""creature-seed-c4: the burrmouse and the three rares of note 141 (C4a), a first seed for a shape pass.

Writes art-source/creatures/<name>.png: indexed on the shared palette, index 0 transparent.
burrmouse: walker, 16 by 16 cells, 4 columns by 3 rows, row 0 down, row 1 up, row 2 right (left is the
game's mirror). Walk frames: 0 and 2 contact, 1 and 3 passing (body up 1 px; 1 lifts the right or front feet,
3 the left or back ones). Feet on row 15, column 15 empty in the side view, light top left, dark outline per
part. A small round mouse in woodland browns (post outline, timber fur) with burrs stuck in the fur (moss).
Rares (ruling 4): golden-gloop, glimmer-nibbler and ember-lantern are hand recolours of gloop.png,
frostnibbler.png and lanternmoth.png: an index map per sheet (REMAP) and nothing else moves, except one small
sparkle per frame (SPARKLE rule) that twinkles through the loop. The base sheets are read, never written.

Seed rule (art-source/README.md): run once; the shape pass follows, then the PNGs are the source
and this seed is frozen. FROZEN is per sheet: the burrmouse is frozen since its shape pass (C4b),
burrmouse.png is the source; the rares are frozen since the independent review (C4c), which fixes them by
hand (creature-review-c4c.py), so their PNGs are the source too and this seed no longer runs.
"""
import os
import sys

import numpy as np

FROZEN = {"burrmouse": True, "rares": True}
if all(FROZEN.values()):
    sys.exit("creature-seed-c4.py is frozen: the PNGs are the source now")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 16
I = px.INDEX_OF
CH = {
    "o": I[("post", 0)], "a": I[("timber", 0)], "b": I[("timber", 1)], "c": I[("timber", 2)], "e": I[("timber", 3)],
    "k": I[("void", 0)], "m": I[("moss", 1)], "n": I[("moss", 2)], "p": I[("post", 2)], "q": I[("post", 3)],
    "s": I[("post", 1)],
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


def burr(c, r, x):
    """A seed head: a plus of moss, the top and left tips lit."""
    c.px(r, x, "m"); c.px(r - 1, x, "n"); c.px(r, x - 1, "n"); c.px(r, x + 1, "m"); c.px(r + 1, x, "m")


# ---------------------------------------------------------------- Burrmouse: a small round mouse in burrs
def burrmouse():
    def front(f, up):
        b = BOB[f]
        c = Cell()
        pose = BIPED[f]
        for x, dx, lift in ((4, pose[0], pose[1]), (9, pose[2], pose[3])):
            c.leg(x, 13 - b, dx, lift, "b", "o")
        c.ellipse(7.5, 11.8 - b, 4.2, 2.6, "o", "c", "b", "a")
        if up:
            c.put(13 - b, 7, "pp"); c.put(14 - b, 8, "pq")
        else:
            c.put(11 - b, 6, "ee"); c.px(12 - b, 7, "e")
        # big round ears, behind the head
        c.ellipse(4.3, 5.6 - b, 2.1, 2.1, "o", "c", "b", "a")
        c.ellipse(10.7, 5.6 - b, 2.1, 2.1, "o", "c", "b", "a")
        c.ellipse(7.5, 8.6 - b, 3.4, 2.7, "o", "c", "b", "a")
        if not up:
            c.px(5 - b, 4, "e"); c.px(5 - b, 11, "e"); c.px(6 - b, 4, "e"); c.px(6 - b, 11, "e")
            c.px(8 - b, 6, "k"); c.px(8 - b, 9, "k"); c.px(10 - b, 7, "k"); c.px(10 - b, 8, "k")
        burr(c, 9 - b, 3)
        burr(c, 10 - b, 12)
        burr(c, 6 - b, 7)
        burr(c, 12 - b, 4)
        burr(c, 12 - b, 11)
        return c

    def right(f):
        b = BOB[f]
        c = Cell()
        q = QUAD[f]
        for x, (dx, lift) in ((8, q[2]), (3, q[3])):
            c.leg(x, 12 - b, dx, lift, "a", "o")
        # thin tail curling up at the back
        c.put(12 - b, 1, "p"); c.put(11 - b, 0, "p"); c.put(10 - b, 0, "q"); c.put(9 - b, 1, "q")
        c.ellipse(6.6, 11.2 - b, 4.7, 2.6, "o", "c", "b", "a")
        c.ellipse(9.2, 6.6 - b, 1.9, 1.8, "o", "b", "a", "a")
        c.ellipse(11.0, 9.2 - b, 2.9, 2.3, "o", "c", "b", "a")
        c.px(8 - b, 12, "k"); c.px(10 - b, 14, "k"); c.px(7 - b, 9, "e"); c.px(8 - b, 9, "e")
        burr(c, 9 - b, 4)
        burr(c, 9 - b, 7)
        burr(c, 12 - b, 3)
        burr(c, 7 - b, 12)
        for x, (dx, lift) in ((9, q[0]), (4, q[1])):
            c.leg(x, 12 - b, dx, lift, "b", "o")
        return c
    return sheet([[front(f, False) for f in range(4)], [front(f, True) for f in range(4)],
                  [right(f) for f in range(4)]])


# ---------------------------------------------------------------- rares: recolours of the approved sheets
def idx(r, s):
    return I[(r, s)]


GLEAM = idx("limewash", 5)  # the sparkle step
# source index -> new index; anything not listed stays (eyes, outlines)
REMAP = {
    "golden-gloop": {idx("leaf", 0): idx("gold", 0), idx("leaf", 1): idx("gold", 1), idx("leaf", 2): idx("gold", 2),
                     idx("leaf", 3): idx("gold", 3), idx("leaf", 4): idx("gold", 4), idx("leaf", 5): GLEAM},
    # frost tufts and back patches become gem facets (see gem_facets); body glass stays
    "glimmer-nibbler": {},
    "ember-lantern": {idx("bark", 1): idx("roof", 3), idx("cloth", 1): idx("bark", 2), idx("roof", 3): idx("amber", 3),
                      idx("amber", 1): idx("amber", 3), idx("amber", 3): idx("gold", 3),
                      idx("gold", 3): idx("gold", 4), idx("gold", 4): GLEAM},
}
BASE = {"golden-gloop": "gloop", "glimmer-nibbler": "frostnibbler", "ember-lantern": "lanternmoth"}
SPARKLE_COL = {"golden-gloop": GLEAM, "glimmer-nibbler": idx("limewash", 6), "ember-lantern": GLEAM}
FROST, TIP = idx("limewash", 4), idx("limewash", 6)


def gem_facets(a):
    """Frost tuft tips (limewash 6 over a limewash 4) go gold 4, their stems gold 3; other limewash 4
    (back patches, paws) go glass 3. Eyes (limewash 6 with no limewash 4 below) stay."""
    out = a.copy()
    h, w = a.shape
    for y in range(h):
        for x in range(w):
            v = a[y, x]
            if v == TIP and y + 1 < h and a[y + 1, x] == FROST:
                out[y, x] = idx("gold", 4)
            elif v == FROST:
                out[y, x] = idx("gold", 3) if y > 0 and a[y - 1, x] == TIP else idx("glass", 3)
    return out


def sparkle(a, name, cell_h=16):
    """One twinkle per cell near the top left of the body: a 3 by 3 plus on frames 0 and 2 (frame 2 one px
    down and right), one dot on frame 1, off on frame 3. Pixels land only on drawn pixels."""
    col = SPARKLE_COL[name]
    for r in range(a.shape[0] // cell_h):
        for f in range(4):
            cell = a[r * cell_h:(r + 1) * cell_h, f * N:(f + 1) * N]
            ys, xs = np.nonzero(cell)
            opaque = cell != 0
            body = opaque & (cell != idx("azure", 0)) & (cell != idx("void", 0)) & (cell != idx("post", 0))
            by, bx = np.nonzero(body)
            tgt_y, tgt_x = by.min() + 3, bx.min() + 3
            d = (by - tgt_y) ** 2 + (bx - tgt_x) ** 2
            cy, cx = int(by[d.argmin()]), int(bx[d.argmin()])
            if f == 2:
                cy, cx = min(cy + 1, 15), min(cx + 1, 14)
            if f == 3:
                continue
            spots = [(cy, cx)] if f == 1 else [(cy, cx), (cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)]
            for y, x in spots:
                if 0 <= y < cell.shape[0] and 0 <= x < N and (cell[y, x] != 0):
                    cell[y, x] = col


def rare(name):
    a = px.read_indexed(os.path.join(HERE, BASE[name] + ".png")).copy()
    if name == "glimmer-nibbler":
        a = gem_facets(a)
    src = a.copy()
    for k, v in REMAP[name].items():
        a[src == k] = v
    sparkle(a, name)
    return a


def main():
    if FROZEN["burrmouse"]:
        print("burrmouse frozen (C4b shape pass): burrmouse.png is the source, not written")
    else:
        px.write_indexed(burrmouse(), os.path.join(HERE, "burrmouse.png"))
        print("wrote burrmouse")
    if FROZEN["rares"]:
        return
    for name in BASE:
        px.write_indexed(rare(name), os.path.join(HERE, f"{name}.png"))
        print("wrote", name)


if __name__ == "__main__":
    main()
