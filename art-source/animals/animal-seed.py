#!/usr/bin/env python3
"""animal-seed: the coop animal sheets of note 140 (A2a), a first seed for a shape pass.

Writes art-source/animals/<kind>.png and <kind>-young.png for chicken, duck and rabbit: indexed
on the shared palette, index 0 transparent, 4 columns by 5 rows of 16 by 16 cells, the same
layout in every sheet (as the pet sheets, note 122):
  row 0 walk down 0 to 3, row 1 walk right 0 to 3 (left is the game's mirror), row 2 walk up,
  row 3 graze down 0, graze down 1, graze right 0, graze right 1 (head down, two frames),
  row 4 sleep 0, sleep 1 (lying, swells 1 px to breathe), then two empty spare cells.
Walk frames: 0 and 2 stand, 1 and 3 step (chicken and duck drop the body 1 row, the rabbit
hops it up 1 row). Feet touch row 15 in every standing frame.

Colour: the main feather or fur is the `wool` ramp (steps 0 to 5, recoloured to the coat in
src/content/animal-coats.json). Fixed, never recoloured: eyes (hair 0), beaks and feet
(amber, gold), combs and wattles (fruit), the drake's green head (leaf), white parts (linen),
the rabbit's pink ears and nose (blossom).

Seed rule (art-source/README.md): run once; the shape pass follows and then the PNGs are the
source and this seed is frozen. Set FROZEN True when that is done.
"""
import argparse
import os
import sys

import numpy as np

FROZEN = False

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 16
KINDS = ["chicken", "duck", "rabbit"]
CH = {str(i): px.INDEX_OF[("wool", i)] for i in range(6)}
CH.update({
    "k": px.INDEX_OF[("hair", 0)],
    "W": px.INDEX_OF[("linen", 4)], "w": px.INDEX_OF[("linen", 3)],
    "O": px.INDEX_OF[("amber", 3)], "o": px.INDEX_OF[("amber", 2)],
    "Y": px.INDEX_OF[("gold", 3)], "y": px.INDEX_OF[("gold", 2)],
    "R": px.INDEX_OF[("fruit", 3)], "r": px.INDEX_OF[("fruit", 1)],
    "G": px.INDEX_OF[("leaf", 2)], "g": px.INDEX_OF[("leaf", 1)], "h": px.INDEX_OF[("leaf", 3)],
    "P": px.INDEX_OF[("blossom", 1)], "p": px.INDEX_OF[("blossom", 0)],
})
FIXED = set("kWwOoYyRrGghPp")


class Cell:
    def __init__(self):
        self.a = np.zeros((N, N), np.uint8)

    def px(self, r, c, ch):
        if 0 <= r < N and 0 <= c < N and ch not in ". ":
            self.a[r, c] = CH[ch]

    def put(self, r, c, s):
        for i, ch in enumerate(s):
            self.px(r, c + i, ch)

    def rows(self, r0, rows, dy=0):
        for i, s in enumerate(rows):
            assert len(s) <= N, (r0 + i, s)
            self.put(r0 + i + dy, 0, s)

    def items(self, items, dy=0):
        for r, c, s in items:
            self.put(r + dy, c, s)

    def ellipse(self, cx, cy, rx, ry, base="3", light="4", shade="2", out="0", lt=-0.45, st=0.45):
        """Filled ellipse, outlined, shaded top light and bottom dark (pixel centres at +0.5)."""
        inside = np.zeros((N, N), bool)
        ys, xs = np.mgrid[0:N, 0:N]
        inside = ((xs + 0.5 - cx) / rx) ** 2 + ((ys + 0.5 - cy) / ry) ** 2 <= 1.0
        pad = np.pad(inside, 1)
        edge = inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(N):
            for x in range(N):
                if not inside[y, x]:
                    continue
                if edge[y, x]:
                    ch = out
                else:
                    d = (y + 0.5 - cy) / ry
                    ch = light if d < lt else shade if d > st else base
                self.px(y, x, ch)

    def blank_face(self, repl):
        for ch, to in repl.items():
            self.a[self.a == CH[ch]] = CH[to]

    def shifted(self, dy):
        c = Cell()
        for y in range(N):
            if 0 <= y + dy < N:
                c.a[y + dy] = self.a[y]
        return c


def merge(*cells):
    c = Cell()
    for x in cells:
        m = x.a > 0
        c.a[m] = x.a[m]
    return c


# ================================================================ adults: hand drawn standing cells
# Each kind: side/front body strings (row0, rows), legs per frame (list of (row, col, str)),
# the body drop on step frames (+1 down for birds, -1 hop for the rabbit).
A = {}

A["chicken"] = dict(
    drop=1,
    side=(2, [
        ".........rRr....",
        "..0.....0333k0..",
        ".010....03334OOo",
        ".0210...0333R0..",
        ".02310.0033330..",
        ".033440 0333330."[:7] + "0333330..",
        "..033333333330..",
        "..033443333330..",
        "..032333333320..",
        "...0322222220...",
        "....000000000...",
    ]),
    side_legs=[
        [(13, 6, "O..O"), (14, 6, "O..O"), (15, 6, "OO.OO")],
        [(14, 5, "O.....O"), (15, 4, "OO.....OO")],
        [(13, 6, "O..O"), (14, 6, "O..O"), (15, 6, "OO.OO")],
        [(14, 7, "O.O"), (15, 7, "OOOO")],
    ],
    front=(2, [
        "......rRRr......",
        ".....0333330....",
        ".....03k3k30....",
        ".....033O330....",
        "......0RR0......",
        "....033333330...",
        "...03333333330..",
        "...03233333230..",
        "...03233333230..",
        "....032222230...",
        ".....0000000....",
    ]),
    front_legs=[
        [(13, 6, "O..O"), (14, 6, "O..O"), (15, 5, "OO..OO")],
        [(14, 6, "O"), (15, 5, "OOO")],
        [(13, 6, "O..O"), (14, 6, "O..O"), (15, 5, "OO..OO")],
        [(14, 9, "O"), (15, 8, "OOO")],
    ],
    back_rows={5: ".....0333330....", 6: "......03330.....", 4: ".....0333330....",
               11: "....0322222 30..."[:4] + "0444440...", 12: ".....0444440....."[:16]},
    blank={"k": "3", "O": "3", "R": "3"},
    graze_erase=(7, 2, 6),  # cols from, rows from..to erased from the side body for the head
    graze_heads=[
        [(8, 12, "rRr"), (9, 11, "0333"), (10, 11, "0k330"), (11, 11, "0330"), (12, 12, "0O0"), (13, 13, "OO")],
        [(9, 12, "rRr"), (10, 11, "0333"), (11, 11, "0k330"), (12, 11, "0330"), (13, 12, "0O0"), (14, 13, "OO")],
    ],
    face_end=6, graze_dy=(3, 4), graze_beak="O",
)
A["duck"] = dict(
    drop=1,
    side=(3, [
        "........0GGGG0..",
        "........0GGkGYYy",
        ".........0GGG0y.",
        ".........0WWW0..",
        "..0.....0333330.",
        ".0340.033333330.",
        ".03340333333330.",
        "..034433333330..",
        "..032333333320..",
        "...0322222220...",
        "....000000000...",
    ]),
    side_legs=[
        [(14, 6, "O...O"), (15, 5, "OOO.OOO")],
        [(15, 4, "OOO...OOO")],
        [(14, 6, "O...O"), (15, 5, "OOO.OOO")],
        [(15, 7, "OOO")],
    ],
    front=(3, [
        ".....0GGGGG0....",
        ".....0GkGkG0....",
        ".....0YYYYY0....",
        "......0yyy0.....",
        ".....0WWWWW0....",
        "...03333333330..",
        "..0333333333330.",
        "..0322333332230.",
        "..0322333332230.",
        "...03222222230..",
        "....000000000...",
    ]),
    front_legs=[
        [(14, 6, "O...O"), (15, 5, "OOO.OOO")],
        [(15, 5, "OOO")],
        [(14, 6, "O...O"), (15, 5, "OOO.OOO")],
        [(15, 8, "OOO")],
    ],
    back_rows={4: ".....0GGGGG0....", 5: ".....0GGGGG0....", 6: "......0GGG0.....",
               13: "....0444440....."},
    blank={"k": "G", "Y": "G", "y": "G"},
    graze_erase=(8, 3, 6),
    graze_heads=[
        [(8, 12, "0WW0"), (9, 12, "0GGG"), (10, 12, "0GkG"), (11, 13, "0YY"), (12, 13, "YYy")],
        [(9, 12, "0WW0"), (10, 12, "0GGG"), (11, 12, "0GkG"), (12, 13, "0YY"), (13, 13, "YYy")],
    ],
    face_end=7, graze_dy=(3, 4), graze_beak="Y",
)
A["rabbit"] = dict(
    drop=-1,
    side=(1, [
        ".......00.......",
        "......0P30......",
        "......0P30......",
        "......0P3000....",
        ".......0333330..",
        ".......0333k30..",
        "......033333P0..",
        "....0003333330..",
        ".WW034444333330.",
        "WWW033333333330.",
        ".WW032333333230.",
        "...03222222230..",
        "....000000000...",
    ]),
    side_legs=[
        [(14, 3, "0330...0330"), (15, 3, "00000..00000")],
        [(13, 2, "0330.....0330"), (14, 1, "0330.......030"), (15, 0, "00000......0000")],
        [(14, 3, "0330...0330"), (15, 3, "00000..00000")],
        [(13, 3, "0330....0330"), (14, 2, "0330.....030"), (15, 1, "00000....0000")],
    ],
    front=(1, [
        ".....000.000....",
        ".....0P3.3P0....",
        ".....0P3.3P0....",
        "....03333330....",
        "....03k33k30....",
        "....033PP330....",
        ".....033330.....",
        "...0333333330...",
        "..0334444333330.",
        "..0333333333330.",
        "..0323333333230.",
        "...03222222230..",
        "....000000000...",
    ]),
    front_legs=[
        [(14, 4, "0330.0330"), (15, 4, "0000.0000")],
        [(13, 4, "0330.0330"), (14, 4, "0330.0330"), (15, 4, "0000.0000")],
        [(14, 4, "0330.0330"), (15, 4, "0000.0000")],
        [(13, 4, "0330.0330"), (14, 4, "0330.0330"), (15, 4, "0000.0000")],
    ],
    back_rows={11: "..032333WWW3230.", 12: "...0222WWW2220.."},
    blank={"k": "3", "P": "3"},
    graze_erase=(6, 1, 7),
    graze_heads=None,  # drawn by rabbit_graze_side
    face_end=7, graze_dy=(2, 3), graze_beak=None,
)


def adult_stand(kind, view, f):
    d = A[kind]
    c = Cell()
    step = f in (1, 3)
    r0, rows = d[view]
    c.rows(r0, rows, d["drop"] if step else 0)
    key = "side_legs" if view == "side" else "front_legs"
    c.items(d[key][f])
    return c


def adult_back(kind, f):
    d = A[kind]
    c = Cell()
    step = f in (1, 3)
    r0, rows = d["front"]
    rows = list(rows)
    for r, s in d["back_rows"].items():
        rows[r - r0] = s
    c.rows(r0, rows, d["drop"] if step else 0)
    c.blank_face(d["blank"])
    c.items(d["front_legs"][f])
    return c


def erase_head(cell, d):
    col, r1, r2 = d["graze_erase"]
    cell.a[r1:r2 + 1, col:] = 0


def adult_graze_side(kind, f):
    d = A[kind]
    base = adult_stand(kind, "side", 0)
    if kind == "rabbit":
        erase_head(base, d)
        c = base
        cy = 10.6 + f
        c.ellipse(12.2, cy, 2.7, 2.4)
        c.put(int(cy) - 1, 13, "k")
        c.px(int(cy), 14, "P")
        c.items([(int(cy) - 4, 7, "0P30"), (int(cy) - 3, 7, "0P30"), (int(cy) - 2, 8, "030")])
        return c
    base = base.shifted(1)
    erase_head(base, {"graze_erase": (d["graze_erase"][0], d["graze_erase"][1] + 1, d["graze_erase"][2] + 1)})
    base.a[:, 0] = 0
    base.a[:, :-1] = base.a[:, 1:].copy()  # one column left, the head gets room
    c = base
    c.items(d["graze_heads"][f])
    return c


def adult_graze_front(kind, f):
    d = A[kind]
    r0, rows = d["front"]
    body = Cell()
    body.rows(r0, rows)
    body.items(d["front_legs"][0])
    face_end = d["face_end"]
    head = Cell()
    head.a[:face_end + 1] = body.a[:face_end + 1]
    if kind != "rabbit":
        head.blank_face(d["blank"])
    rest = Cell()
    rest.a[face_end + 1:] = body.a[face_end + 1:]
    dy = d["graze_dy"][f]
    out = merge(rest.shifted(0), head.shifted(dy))
    # keep the feet on row 15
    if d["graze_beak"]:
        out.px(face_end + dy + 1, 8, d["graze_beak"])
        out.px(face_end + dy + 1, 7, d["graze_beak"])
    return out


def adult_sleep(kind, breathe):
    c = Cell()
    if kind == "chicken":
        cy, ry = (11.5, 4.5) if not breathe else (11.0, 5.0)
        c.ellipse(8, cy, 6.2, ry)
        c.items([(int(cy) - 1, 11, "R"), (int(cy), 11, "k"), (int(cy) + 1, 4, "22"), (int(cy), 4, "4")])
    elif kind == "duck":
        cy, ry = (12.5, 3.5) if not breathe else (12.0, 4.0)
        c.ellipse(7.5, cy, 7.0, ry)
        c.ellipse(12.2, cy - 0.5, 2.4, 2.2, base="G", light="h", shade="G", out="g", lt=-0.6, st=0.9)
        c.items([(int(cy) - 1, 12, "k"), (int(cy), 14, "Y")])
    else:
        cy, ry = (12.5, 3.5) if not breathe else (12.0, 4.0)
        c.ellipse(7.5, cy, 6.6, ry)
        c.ellipse(12.2, cy + 0.3, 2.6, 2.4)
        c.items([(int(cy) - 1, 12, "k"), (int(cy), 14, "P"), (int(cy) - 3, 9, "0P30"), (int(cy) - 2, 9, "0P30"),
                 (int(cy), 2, "WW"), (int(cy) + 1, 1, "WW")])
    return c


# ================================================================ young: ellipse built
def young(kind, view, f):
    c = Cell()
    step = f in (1, 3)
    hop = kind == "rabbit"
    dy = (-1 if hop else 1) if step else 0
    rx, ry = (4.5, 3.2)
    if view == "side":
        c.ellipse(6, 10.5 + dy, rx, ry if kind != "duck" else 2.9)
        hx, hy = 10.5, 8.0 + dy
        c.ellipse(hx, hy, 2.6, 2.6)
        c.px(int(hy), 11, "k")
        if kind == "chicken":
            c.put(int(hy) + 1, 13, "OO")
        elif kind == "duck":
            c.put(int(hy) + 1, 13, "YY")
            c.put(int(hy) + 2, 13, "y")
        else:
            c.px(int(hy), 13, "P")
            c.items([(int(hy) - 4, 8, "00"), (int(hy) - 3, 8, "0P0"), (int(hy) - 2, 8, "0P0")], 0)
            c.items([(9 + dy, 1, "WW"), (10 + dy, 1, "WW")])
        legs = {0: [(14, 5, "O"), (14, 8, "O"), (15, 4, "OO"), (15, 7, "OO")],
                1: [(15, 4, "OO"), (15, 8, "OO")],
                3: [(15, 6, "OO"), (15, 9, "OO")]}
        legs[2] = legs[0]
        if kind == "rabbit":
            legs = {0: [(14, 3, "0W0"), (15, 3, "000"), (14, 8, "0W0"), (15, 8, "000")],
                    1: [(14, 2, "0W0"), (15, 2, "000"), (13, 9, "0W0"), (14, 9, "000")],
                    3: [(14, 2, "0W0"), (15, 2, "000"), (14, 9, "0W0"), (15, 9, "000")]}
            legs[2] = legs[0]
        c.items(legs[f])
    else:
        back = view == "back"
        c.ellipse(8, 10.5 + dy, 4.3, ry if kind != "duck" else 2.9)
        c.ellipse(8, 7.5 + dy, 2.8, 2.8)
        if kind == "rabbit":
            c.items([(2 + dy, 6, "0P0"), (3 + dy, 6, "0P0"), (4 + dy, 6, "0"), (2 + dy, 9, "0P0"),
                     (3 + dy, 9, "0P0"), (4 + dy, 9, "0")])
            if back:
                c.put(10 + dy, 7, "WW")
                c.put(11 + dy, 7, "WW")
        if not back:
            c.put(6 + dy, 6, "k")
            c.put(6 + dy, 9, "k")
            if kind == "chicken":
                c.put(8 + dy, 7, "OO")
            elif kind == "duck":
                c.put(8 + dy, 6, "YYYY")
            else:
                c.put(8 + dy, 7, "PP")
        c.items([(9 + dy, 4, "2"), (10 + dy, 4, "2"), (9 + dy, 11, "2"), (10 + dy, 11, "2")])
        if kind == "rabbit":
            legs = {0: [(14, 5, "0W0"), (15, 5, "000"), (14, 9, "0W0"), (15, 9, "000")],
                    1: [(13, 5, "0W0"), (14, 5, "0W0"), (15, 5, "000"), (13, 9, "0W0"), (14, 9, "0W0"), (15, 9, "000")]}
            legs[2] = legs[0]
            legs[3] = legs[1]
        else:
            legs = {0: [(14, 6, "O"), (14, 9, "O"), (15, 5, "OO"), (15, 9, "OO")],
                    1: [(15, 5, "OOO")], 3: [(15, 9, "OOO")]}
            legs[2] = legs[0]
        c.items(legs[f])
    return c


def young_graze(kind, view, f):
    c = Cell()
    if view == "side":
        c.ellipse(6, 10.5, 4.5, 3.2 if kind != "duck" else 2.9)
        hx, hy = 11, 11.0 + f
        c.ellipse(hx, hy, 2.4, 2.4)
        c.px(int(hy) - 1, 11, "k")
        if kind == "chicken":
            c.put(int(hy) + 1, 13, "O")
        elif kind == "duck":
            c.put(int(hy) + 1, 13, "YY")
        else:
            c.px(int(hy), 13, "P")
            c.items([(int(hy) - 3, 8, "0P0"), (int(hy) - 2, 9, "0P0")])
            c.items([(9, 1, "WW"), (10, 1, "WW")])
        c.items([(14, 5, "O"), (14, 8, "O"), (15, 4, "OO"), (15, 7, "OO")] if kind != "rabbit"
                else [(14, 3, "0W0"), (15, 3, "000"), (14, 7, "0W0"), (15, 7, "000")])
    else:
        c.ellipse(8, 10.5, 4.3, 3.2 if kind != "duck" else 2.9)
        c.ellipse(8, 9.0 + f, 2.8, 2.6)
        if kind == "rabbit":
            c.items([(5 + f, 6, "0P0"), (6 + f, 6, "0P0"), (5 + f, 9, "0P0"), (6 + f, 9, "0P0")])
        else:
            c.put(11 + f, 7, "OO" if kind == "chicken" else "YY")
        c.items([(14, 6, "O"), (14, 9, "O"), (15, 5, "OO"), (15, 9, "OO")] if kind != "rabbit"
                else [(14, 5, "0W0"), (15, 5, "000"), (14, 9, "0W0"), (15, 9, "000")])
    return c


def young_sleep(kind, breathe):
    c = Cell()
    cy, ry = (12.5, 3.0) if not breathe else (12.0, 3.5)
    c.ellipse(8, cy, 4.8, ry)
    c.px(int(cy), 10, "k")
    if kind == "chicken":
        c.px(int(cy) + 1, 12, "O")
    elif kind == "duck":
        c.put(int(cy) + 1, 12, "YY")
    else:
        c.items([(int(cy) - 3, 11, "0P0"), (int(cy) - 2, 11, "0P0"), (int(cy) + 1, 3, "WW")])
    return c


def sheet(kind, is_young):
    out = np.zeros((5 * N, 4 * N), np.uint8)

    def place(cell, row, col):
        out[row * N:(row + 1) * N, col * N:(col + 1) * N] = cell.a

    for f in range(4):
        if is_young:
            place(young(kind, "front", f), 0, f)
            place(young(kind, "side", f), 1, f)
            place(young(kind, "back", f), 2, f)
        else:
            place(adult_stand(kind, "front", f), 0, f)
            place(adult_stand(kind, "side", f), 1, f)
            place(adult_back(kind, f), 2, f)
    for f in range(2):
        if is_young:
            place(young_graze(kind, "front", f), 3, f)
            place(young_graze(kind, "side", f), 3, 2 + f)
            place(young_sleep(kind, f == 1), 4, f)
        else:
            place(adult_graze_front(kind, f), 3, f)
            place(adult_graze_side(kind, f), 3, 2 + f)
            place(adult_sleep(kind, f == 1), 4, f)
    return out


def main():
    if FROZEN:
        sys.exit("animal-seed is FROZEN: art-source/animals/*.png carry the shape pass and are the "
                 "source; it refuses to run")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    n = 0
    for kind in KINDS:
        for is_young in (False, True):
            path = os.path.join(a.out, f"{kind}{'-young' if is_young else ''}.png")
            px.write_indexed(sheet(kind, is_young), path)
            n += 1
    print(f"animal-seed: wrote {n} sheets (64 by 80) to {a.out}")


if __name__ == "__main__":
    main()
