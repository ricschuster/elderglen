#!/usr/bin/env python3
"""creature-seed: the Upper Galleries creature sheets of note 141 (C1a), a first seed for a shape pass.

Writes art-source/creatures/<name>.png: indexed on the shared palette, index 0 transparent, 16 by 16
cells. Walkers (pebbleback, rock-crab, mossbeetle): 4 columns by 3 rows, row 0 down, row 1 up,
row 2 right (left is the game's mirror), frames 0 and 2 stand, 1 and 3 lift one set of legs. The
rock crab has a 4th row: col 0 is the sleep frame (tucked in, reads as a plain rock).
Loopers (dustmoth, gloop): 4 columns by 1 row, facing right; the dustmoth flaps, the gloop hops.
Feet and bases touch row 15. Light top left, dark outline per part, band colours brown, stone, moss.

Seed rule (art-source/README.md): run once; the shape pass follows, then the PNGs are the source
and this seed is frozen. Set FROZEN True when that is done.
"""
import os
import sys

import numpy as np

FROZEN = False
if FROZEN:
    sys.exit("creature-seed.py is frozen: the PNGs are the source now")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 16
I = px.INDEX_OF
CH = {
    "o": I[("stone", 0)], "s": I[("stone", 1)], "S": I[("stone", 2)], "T": I[("stone", 3)], "t": I[("stone", 4)],
    "B": I[("timber", 1)], "b": I[("timber", 2)], "L": I[("timber", 3)], "l": I[("timber", 4)],
    "C": I[("soil", 2)], "c": I[("soil", 1)], "D": I[("soil", 4)],
    "n": I[("leaf", 1)], "m": I[("leaf", 2)], "M": I[("leaf", 3)], "N": I[("leaf", 4)], "H": I[("leaf", 5)],
    "e": I[("leaf", 0)],
    "E": I[("linen", 4)], "p": I[("hair", 0)], "w": I[("cream", 3)], "d": I[("cream", 2)], "q": I[("cream", 1)],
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

    def rows(self, r0, rows):
        for i, s in enumerate(rows):
            self.put(r0 + i, 0, s)

    def sym(self, r0, halves):
        """Rows given as the left 8 columns; the right half is the mirror."""
        for i, h in enumerate(halves):
            assert len(h) == 8, h
            self.put(r0 + i, 0, h + h[::-1])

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

    def tri(self, pts, out, fill, shade=None):
        """Filled triangle with an outline (barycentric), shade on the lower third."""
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

    def legs(self, xs, top, lifted=(), ch="o"):
        for x in xs:
            end = 14 if x in lifted else 15
            for r in range(top, end + 1):
                self.px(r, x, ch)


def merge(*cells):
    c = Cell()
    for x in cells:
        m = x.a > 0
        c.a[m] = x.a[m]
    return c


def sheet(cells_by_row):
    rows = len(cells_by_row)
    out = np.zeros((rows * N, 4 * N), np.uint8)
    for r, row in enumerate(cells_by_row):
        for c, cell in enumerate(row):
            out[r * N:(r + 1) * N, c * N:(c + 1) * N] = cell.a
    return out


def walk4(make, lifts):
    """make(lifted_set) -> Cell; frames 0 and 2 stand, 1 and 3 lift a leg set."""
    return [make(l) for l in lifts]


# ---------------------------------------------------------------- Pebbleback: a grub with a back of pebbles
def pebbleback():
    def down(lift):
        c = Cell()
        c.sym(4, [
            ".....ooo",
            "...ooTSS",
            "..oTTSsS",
            ".oSSsSSs",
            ".oSsLLLL",
            ".oBLLEpL",
            ".oBbLLLL",
            ".oBBbbbb",
            "..ooBBBb",
            "....oooo",
        ])
        c.legs([2, 5, 10, 13], 12, lift)
        return c

    def up(lift):
        c = Cell()
        c.sym(4, [
            ".....ooo",
            "...ooTSS",
            "..oTTSsS",
            ".oSSsSSs",
            ".oSsSSTs",
            ".oSSsSsS",
            ".oBsSsSs",
            ".oBBbbbb",
            "..ooBBBb",
            "....oooo",
        ])
        c.legs([2, 5, 10, 13], 12, lift)
        return c

    def right(lift):
        c = Cell()
        c.rows(5, [
            "....ooo.oo......",
            "..ooTTSooSo.....",
            ".oTSSsSoSSSoooo.",
            ".oSSsSsSsSsLLLbo",
            ".oBSsSsSsSsLEpLo",
            ".oBBbSsbbbbLLLLo",
            "..oBBBBBBBbbbLo.",
            "...ooooooooooo..",
        ])
        c.legs([4, 8, 11], 13, lift)
        return c

    L = [set(), {2, 5}, set(), {10, 13}]
    R = [set(), {4, 11}, set(), {8}]
    return sheet([walk4(down, L), walk4(up, L), walk4(right, R)])


# ---------------------------------------------------------------- Rock Crab: a crab in a stone shell
def rock_crab():
    def down(lift):
        c = Cell()
        c.sym(3, [
            ".....oEo",
            ".....opo",
            "...ooooo",
            "..oTTTSS",
            "oCCoTSSs",
            "oCcoSSss",
            "oCCoSsss",
            ".ooosSss",
            "...ooBBB",
        ])
        c.legs([3, 5, 10, 12], 12, lift)
        return c

    def up(lift):
        c = Cell()
        c.sym(3, [
            "........",
            "...ooooo",
            "..oTTTSS",
            ".oTTSSSs",
            "oCoTSSss",
            "oCCSSsss",
            ".ooSSsss",
            "..osSsss",
            "...ooBBB",
        ])
        c.legs([3, 5, 10, 12], 12, lift)
        return c

    def right(lift):
        c = Cell()
        c.rows(4, [
            "....ooooo...oo..",
            "..ooTTTSSoo.oEo.",
            ".oTTTSSSSSo.opo.",
            ".oTTSSSssSSoooCC",
            ".oTSSSsssSSsoCCo",
            ".oSSssssssssCoCo",
            "..oossssssoo.oo.",
            "....ooBBBBo.....",
        ])
        c.legs([4, 6, 8, 10], 12, lift)
        return c

    def sleep():
        c = Cell()
        c.ellipse(8, 11, 6.5, 5, "o", "T", "S", "s")
        c.rows(6, [
            ".....oTt.....",
            "...",
        ][:1])
        c.put(9, 9, "ss")
        c.put(10, 4, "o")
        c.put(11, 5, "o")
        c.put(12, 10, "mm")
        c.put(11, 11, "m")
        return c

    L = [set(), {3, 10}, set(), {5, 12}]
    R = [set(), {4, 8}, set(), {6, 10}]
    rows = [walk4(down, L), walk4(up, L), walk4(right, R)]
    blank = Cell()
    rows.append([sleep(), blank, blank, blank])
    return sheet(rows)


# ---------------------------------------------------------------- Mossbeetle: a round beetle, moss on the shell
def mossbeetle():
    def moss(c, spots):
        for r, col, s in spots:
            c.put(r, col, s)

    def down(lift):
        c = Cell()
        c.ellipse(8, 7, 6.5, 5.5, "e", "M", "m", "n")
        moss(c, [(4, 5, "Mn"), (6, 10, "Mm"), (8, 4, "mn"), (9, 9, "ss"), (5, 8, "SS")])
        c.rows(11, [
            ".....oooooo.....",
            "....obbLLbbo....",
            "....obEpppEo....",
            ".....ooBBoo.....",
        ])
        c.put(12, 6, "E"); c.put(12, 9, "E")
        c.put(12, 7, "p"); c.put(12, 8, "p")
        c.legs([1, 3, 12, 14], 9, lift)
        return c

    def up(lift):
        c = Cell()
        c.ellipse(8, 9, 6.5, 6, "e", "M", "m", "n")
        moss(c, [(5, 5, "Mn"), (7, 10, "Mm"), (9, 4, "mn"), (11, 9, "ss"), (6, 8, "SS")])
        for r in range(5, 14):
            c.px(r, 8, "n")
        c.put(14, 4, "oo"); c.put(14, 10, "oo")
        c.legs([1, 3, 12, 14], 10, lift)
        c.put(15, 7, "")
        return c

    def right(lift):
        c = Cell()
        c.ellipse(7, 8.5, 6.5, 5.5, "e", "M", "m", "n")
        moss(c, [(5, 3, "Mn"), (6, 8, "Mm"), (8, 2, "mn"), (9, 7, "ss"), (4, 6, "SS")])
        c.rows(9, [
            ".............ooo",
            "............obbo",
            "............oEpo",
            "............oLbo",
        ])
        c.put(7, 13, "o"); c.put(6, 14, "o"); c.put(7, 15, "o")
        c.legs([3, 6, 9, 11], 13, lift)
        return c

    L = [set(), {1, 12}, set(), {3, 14}]
    R = [set(), {3, 9}, set(), {6, 11}]
    return sheet([walk4(down, L), walk4(up, L), walk4(right, R)])


# ---------------------------------------------------------------- Dustmoth: a dusty brown-grey moth
def dustmoth():
    def frame(near, far, by):
        c = Cell()
        ba, bb = (5, by), (11, by - 1)
        for tip in far:
            c.tri([ba, bb, tip], "o", "S")
        c.ellipse(7.5, by + 1.5, 3.4, 2.2, "o", "T", "w", "d")
        c.put(by, 10, "oE")
        c.put(by + 1, 10, "op")
        c.put(by - 1, 11, "o"); c.put(by - 2, 12, "o")
        c.put(by - 1, 9, "o"); c.put(by - 2, 9, "o")
        for tip in near:
            c.tri([ba, bb, tip], "o", "T")
        return c

    spec = [([(1, 0), (6, 0)], [(8, 1), (12, 3)], 9), ([(0, 5), (1, 10)], [(5, 4), (9, 5)], 9),
            ([(1, 15), (6, 15)], [(8, 14), (12, 13)], 7), ([(0, 6), (2, 11)], [(5, 5), (9, 6)], 9)]
    cells = [frame(n, f, by) for n, f, by in spec]
    for c in cells:  # dust spots on the wings
        for ch, step in (("T", 5), ("S", 4)):
            ys, xs = np.nonzero(c.a == CH[ch])
            for y, x in list(zip(ys, xs))[::step]:
                c.a[y, x] = CH["w" if ch == "T" else "s"]
    return sheet([cells])


# ---------------------------------------------------------------- Gloop: a green slime
def gloop():
    def blob(cx, cy, rx, ry, eyes_y, lift):
        c = Cell()
        c.ellipse(cx, cy - lift, rx, ry, "e", "N", "M", "m", lt=-0.3, st=0.3)
        r = eyes_y - lift
        ex = int(cx)
        c.put(r, ex - 2, "E"); c.put(r, ex + 1, "E")
        c.put(r + 1, ex - 2, "p"); c.put(r + 1, ex + 1, "p")
        c.put(r + 2, ex - 1, "pp") if rx > 6 else None
        # highlight blob top left
        c.put(int(cy - ry * 0.7) - lift + 1, int(cx - rx * 0.5), "H")
        return c

    f0 = blob(8, 11.5, 7, 4.5, 9, 0)      # rest, wide and low
    f1 = blob(8, 9.5, 5, 6.5, 6, 0)       # stretch up
    f2 = blob(8, 9, 5.5, 5.5, 7, 3)       # in the air
    f3 = blob(8, 12, 7.5, 4, 10, 0)       # landing squash
    return sheet([[f0, f1, f2, f3]])


def main():
    out = {"pebbleback": pebbleback(), "rock-crab": rock_crab(), "mossbeetle": mossbeetle(),
           "dustmoth": dustmoth(), "gloop": gloop()}
    for name, idx in out.items():
        px.write_indexed(idx, os.path.join(HERE, f"{name}.png"))
        print(f"wrote {name}.png {idx.shape[1]}x{idx.shape[0]}")


if __name__ == "__main__":
    main()
