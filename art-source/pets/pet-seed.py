#!/usr/bin/env python3
"""FROZEN: art-source/pets/<kind>.png carry the shape pass of 2026-12-04 (note 122): the cat's
round head, ears and raised tail, the beaver's hump and paddle tail, the up views, the step
paws, sit and sleep poses. The PNGs are the source now. This seed refuses to run at all, not
even with --force or --out; the code below is kept only as a record of the first seed.

pet-seed: the four pet sheets of note 122 (art bullet), a first seed for a shape pass.

Writes art-source/pets/<kind>.png for cat, dog, fox and beaver: indexed on the shared
palette, index 0 transparent, 4 columns by 5 rows of 16 by 16 cells:
  row 0 walk down, row 1 walk right (left is the game's mirror), row 2 walk up (4 frames:
  idle, step, idle, step; a step frame drops the body 1 row and the legs alternate in
  diagonal pairs), row 3 sit down, sit right, sleep (curled), empty,
  row 4 the sleep again one row lower (breathing), the rest empty.

Colour: the main fur is the `wool` ramp (o0 to o5, a neutral grey the game recolours step
for step to the coat colour, as people do with trousers). Fixed, never recoloured: the
eyes and noses (hair 0), the white parts (linen: the fox's chest, muzzle and tail tip, the
beaver's teeth).

Seed rule (art-source/README.md): run once; the shape pass follows and then the PNGs are the
source and this seed is frozen (done 2026-12-04, see the top).
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 16
KINDS = ["cat", "dog", "fox", "beaver"]
CH = {str(i): px.INDEX_OF[("wool", i)] for i in range(6)}
CH.update({"W": px.INDEX_OF[("linen", 4)], "w": px.INDEX_OF[("linen", 3)],
           "k": px.INDEX_OF[("hair", 0)]})


class Cell:
    def __init__(self):
        self.a = np.zeros((N, N), np.uint8)

    def put(self, r, c, s):
        """Draw a string at row r from column c; '.' leaves the pixel, ' ' too."""
        for i, ch in enumerate(s):
            if ch in ". ":
                continue
            if 0 <= r < N and 0 <= c + i < N:
                self.a[r, c + i] = CH[ch]

    def puts(self, items, dy=0):
        for r, c, s in items:
            self.put(r + dy, c, s)


# ---------------------------------------------------------------- side view (facing right)
# Each kind: head+body+tail parts (drawn with the body bob), and the leg geometry.
SIDE = {
    "cat": dict(
        body=[(8, 3, "000000"), (9, 2, "04444333"), (10, 2, "0333333333"),
              (11, 2, "0333333332"), (12, 3, "0222222220"), (12, 11, "0"),
              (9, 10, "3"), (10, 12, "0"), (11, 12, "0")],
        head=[(3, 10, "0..0"), (4, 10, "030.030"), (5, 10, "0333330"), (6, 9, "0333330"), (7, 9, "0333k30"), (8, 9, "03333k0"),
              (9, 10, "0330"), (9, 8, "03")],
        tail=[(3, 1, "000"), (4, 0, "0330"), (5, 0, "030"), (6, 0, "030"), (7, 0, "030"), (8, 0, "030"), (9, 0, "030"),
              (10, 0, "030"), (4, 1, "3")],
        legs=(4, 5, 10, 11), h=2, bottom=12),
    "dog": dict(
        body=[(8, 3, "00000000"), (9, 2, "044444333"), (10, 2, "03333333330"),
              (11, 2, "03333333320"), (12, 3, "0222222220")],
        head=[(5, 10, "000"), (6, 9, "0333300"), (7, 8, "0033k300"), (8, 9, "0333330k"),
              (9, 10, "0222k0"), (7, 8, "0"), (8, 8, "1"), (9, 8, "1"), (10, 9, "0")],
        ear=[(6, 9, "01"), (7, 8, "011"), (8, 8, "011"), (9, 9, "01"), (10, 9, "00")],
        tail=[(6, 1, "00"), (7, 0, "0320"), (8, 1, "030"), (9, 2, "03"), (9, 1, "0")],
        legs=(4, 5, 10, 11), h=2, bottom=12),
    "fox": dict(
        body=[(8, 4, "00000"), (9, 3, "044443330"), (10, 3, "0333333330"),
              (11, 3, "0333333320"), (12, 4, "02222220"), (10, 11, "0"), (11, 10, "WWW")],
        head=[(4, 10, "0.0"), (5, 10, "030.0"), (6, 9, "0333330"), (7, 9, "03333kk"),
              (8, 9, "0WWWW0"), (9, 10, "0WWW0"), (10, 10, "0WW0"), (7, 8, "0")],
        tail=[(8, 0, "000"), (9, 0, "0330"), (10, 0, "03330"), (11, 0, "0333340"),
              (12, 1, "0444") , (13, 0, "000"), (8, 3, "0"), (9, 0, "0"),
              (10, 0, "0"), (11, 0, "0"), (12, 0, "WW"), (13, 0, "0WW"), (11, 1, "WW")],
        legs=(5, 6, 10, 11), h=2, bottom=12),
    "beaver": dict(
        body=[(8, 3, "000000000"), (9, 2, "0444433330"), (10, 2, "0333333333"),
              (11, 2, "0333333333"), (12, 2, "0333333332"), (13, 3, "022222222")],
        head=[(6, 9, "0000"), (7, 8, "03333"), (8, 8, "03k330"), (9, 8, "0333kk"),
              (10, 9, "0WW0"), (11, 9, "0000")],
        tail=[(11, 0, "0000"), (12, 0, "01110"), (13, 0, "01110"), (14, 0, "0000"), (12, 4, "1")],
        legs=(4, 5, 10, 11), h=1, bottom=13),
}


def side_frame(kind, f):
    d = SIDE[kind]
    c = Cell()
    bob = 1 if f in (1, 3) else 0
    # tail wag for the dog
    tail = d["tail"]
    c.puts(tail, bob)
    c.puts(d["body"], bob)
    if "ear" in d:
        c.puts(d["head"], bob)
        c.puts(d["ear"], bob)
    else:
        c.puts(d["head"], bob)
    hf, hn, nf, ff = d["legs"]
    top = d["bottom"] + 1 + bob
    legs = [(hf, "1", -1, f == 1), (hn, "3", -1, f == 3), (nf, "3", 1, f == 1), (ff, "1", 1, f == 3)]
    for col, fur, dx, lifted in sorted(legs, key=lambda L: L[1]):
        bot = 14 if not lifted else 13
        cc = col + (dx if lifted else 0)
        for r in range(top, bot + 1):
            c.put(r, cc, fur + "0" if r < bot else "00")
    return c


# ---------------------------------------------------------------- front and back views
FRONT = {
    "cat": dict(
        head=[(3, 4, "0.....0"), (4, 4, "0300030"), (5, 4, "03333330"), (6, 4, "03k33k30"),
              (7, 4, "033kk330"), (8, 5, "022220")],
        body=[(9, 4, "03333330"), (10, 4, "03444330"), (11, 4, "03333330"), (12, 4, "02333320")],
        legs=(4, 9), bottom=12),
    "dog": dict(
        head=[(4, 5, "000000"), (5, 4, "01333310"), (6, 3, "0113k3k11"), (7, 3, "0113333110"),
              (8, 4, "013kk310"), (9, 5, "033330")],
        body=[(10, 4, "03333330"), (11, 4, "03444330"), (12, 4, "03333330")],
        legs=(4, 9), bottom=12),
    "fox": dict(
        head=[(3, 4, "0.....0"), (4, 4, "030.030"), (5, 4, "03333330"), (6, 4, "03k33k30"),
              (7, 5, "0WWWW0"), (8, 6, "0WkW0"), (9, 7, "000")],
        body=[(9, 4, "03333330"), (10, 4, "03WWWW30"), (11, 4, "03WWWW30"), (12, 4, "02WWWW20")],
        legs=(4, 9), bottom=12),
    "beaver": dict(
        head=[(5, 5, "000000"), (6, 4, "03333330"), (7, 4, "03k33k30"), (8, 4, "033kk330"),
              (9, 5, "0WWWW0"), (10, 5, "0W00W0")],
        body=[(10, 3, "0333333330"), (11, 3, "0344444330"), (12, 3, "0333333330"),
              (13, 4, "02222220")],
        legs=(4, 9), bottom=13),
}
# fixes for strings with spaces (a space leaves the pixel; used for tidy columns)
BACK_TAIL = {
    "cat": [(10, 7, "0"), (11, 7, "2"), (12, 6, "020")],
    "dog": [(9, 7, "0"), (10, 8, "0"), (11, 8, "3"), (12, 8, "0")],
    "fox": [(10, 5, "000000"), (11, 4, "034333330"), (12, 4, "034333330"),
            (13, 5, "0WWWW0"), (14, 6, "000"), (11, 3, "0"), (12, 3, "0")],
    "beaver": [(13, 5, "011110"), (14, 5, "000000")],
}


def front_frame(kind, f, back):
    d = FRONT[kind]
    c = Cell()
    bob = 1 if f in (1, 3) else 0
    c.puts(d["head"], bob)
    c.puts(d["body"], bob)
    if back:
        # head seen from behind: no face, ears kept
        face = {"k", "W"}
        for r in range(N):
            for col in range(N):
                pass
        blank_face(c, kind, bob)
        c.puts(BACK_TAIL[kind], bob if kind != "fox" else 0)
    elif kind == "fox":
        c.puts([(11, 12, "00"), (12, 12, "0W0"), (13, 11, "0WW0"), (14, 12, "00")], 0)
    lg, rg = d["legs"]
    top = d["bottom"] + 1 + bob
    for col, lifted in ((lg, f == 1), (rg, f == 3)):
        bot = 14
        if lifted:
            continue
        for r in range(top, bot + 1):
            c.put(r, col, "030" if r < bot else "000")
    if f in (1, 3):
        lifted_col = lg if f == 1 else rg
        c.put(13, lifted_col, "000")
    return c


def blank_face(c, kind, bob):
    """Back of the head: repaint the face rows as fur (eyes, nose, muzzle gone)."""
    k, W = CH["k"], CH["W"]
    a = c.a
    base = CH["3"]
    for y in range(N):
        for x in range(N):
            if a[y, x] in (k, W):
                a[y, x] = base


# ---------------------------------------------------------------- sit and sleep
SIT_DOWN = {
    "cat": [(3, 4, "0.....0"), (4, 4, "0300030"), (5, 4, "03333330"), (6, 4, "03k33k30"),
            (7, 4, "033kk330"), (8, 4, "02222220"), (9, 4, "03333330"), (10, 3, "033333330"),
            (11, 3, "033333330"), (12, 3, "033333330"), (13, 3, "0330003330"),
            (14, 3, "000.0000.0"), (13, 11, "00"), (12, 12, "0"), (11, 12, "0")],
    "dog": [(4, 5, "000000"), (5, 4, "01333310"), (6, 3, "0113k3k110"), (7, 3, "0113333110"),
            (8, 4, "013kk310"), (9, 5, "033330"), (10, 4, "03333330"), (11, 3, "033333330"),
            (12, 3, "033333330"), (13, 3, "0330003330"), (14, 3, "000.0000.0"),
            (13, 12, "00"), (12, 13, "0")],
    "fox": [(3, 4, "0.....0"), (4, 4, "030.030"), (5, 4, "03333330"), (6, 4, "03k33k30"),
            (7, 5, "0WWWW0"), (8, 6, "0WkW0"), (9, 5, "03WWW30"), (10, 4, "03WWWW30"),
            (11, 3, "03WWWWW30"), (12, 3, "033WWW330"), (13, 3, "0330003330"),
            (14, 3, "000.0000.0"), (12, 12, "000"), (13, 12, "0W0"), (14, 11, "0WW0")],
    "beaver": [(6, 5, "000000"), (7, 4, "03333330"), (8, 4, "03k33k30"), (9, 4, "033kk330"),
               (10, 5, "0WWWW0"), (11, 3, "0W00W330"), (12, 3, "0333333330"),
               (13, 3, "0330003330"), (14, 3, "000.0000.0"), (14, 11, "01110"),
               (13, 12, "00")],
}
SIT_RIGHT = {
    "cat": [(3, 10, "00.00"), (4, 9, "0333330"), (5, 9, "0333k30"), (6, 9, "03333k0"),
            (7, 9, "0330"), (7, 8, "03"), (8, 6, "000333"), (9, 5, "03333330"),
            (10, 4, "033333330"), (11, 3, "0333333330"), (12, 3, "0333333330"),
            (13, 3, "0333333330"), (14, 3, "0000000000"), (14, 10, "0"),
            (13, 1, "00"), (12, 0, "0300"), (11, 0, "030"), (10, 1, "0"), (9, 1, "0")],
    "dog": [(3, 10, "000"), (4, 9, "0333300"), (5, 8, "0033k300"), (6, 9, "0333330k"),
            (7, 10, "0222k0"), (4, 8, "01"), (5, 8, "11"), (6, 8, "11"), (7, 8, "0"),
            (8, 6, "000333"), (9, 5, "03333330"), (10, 4, "033333330"),
            (11, 3, "0333333330"), (12, 3, "0333333330"), (13, 3, "0333333330"),
            (14, 3, "0000000000"), (14, 1, "0000"), (13, 0, "0320"), (12, 0, "0300")],
    "fox": [(2, 10, "0.0"), (3, 10, "030.0"), (4, 9, "0333330"), (5, 9, "03333kk"),
            (6, 9, "0WWWW0"), (7, 10, "0WWW0"), (8, 9, "0WW0"), (9, 6, "0033WW0"),
            (10, 5, "03333WW0"), (11, 4, "033333WW0"), (12, 3, "0333333330"),
            (13, 3, "0333333330"), (14, 3, "0000000000"), (14, 0, "000"),
            (13, 0, "03330"), (12, 0, "0333340"), (11, 0, "0044W0"), (12, 1, "WW"), (13, 0, "0WW")],
    "beaver": [(6, 8, "0000"), (7, 7, "03333"), (8, 7, "03k330"), (9, 7, "0333kk"),
               (10, 8, "0WW0"), (11, 5, "0003330"), (12, 3, "0333333330"),
               (13, 2, "03333333330"), (14, 2, "00000000000"), (14, 0, "0110"),
               (13, 0, "0110")],
}
SLEEP = {  # curled, one cell; (breathe) the same one row lower, the top row repeated
    "cat": [(9, 3, "00000000"), (10, 2, "0444333330"), (11, 2, "0333333330"),
            (12, 2, "03333333330"), (13, 2, "03333k3k30"), (14, 3, "000000000"),
            (11, 10, "0"), (12, 11, "0"), (10, 10, "00"), (13, 11, "0"), (13, 4, "k"), (14, 2, "0")],
    "dog": [(9, 3, "00000000"), (10, 2, "0444433330"), (11, 2, "0333333330"),
            (12, 2, "03333333330"), (13, 2, "0113k3330"), (14, 2, "0011000000"),
            (12, 12, "00"), (11, 11, "0")],
    "fox": [(9, 3, "00000000"), (10, 2, "0444433330"), (11, 2, "0333333330"),
            (12, 2, "033333333330"), (13, 2, "0333kk3WW30"), (14, 2, "00000000000"),
            (10, 12, "00"), (11, 12, "0WW0"), (12, 13, "0WW0"), (13, 13, "00")],
    "beaver": [(9, 3, "000000000"), (10, 2, "0444443330"), (11, 2, "0333333330"),
               (12, 2, "03333333330"), (13, 2, "0333k33WW0"), (14, 2, "000000000000"),
               (13, 12, "0"), (14, 11, "0110")],
}


def sit_cell(table, kind):
    c = Cell()
    c.puts(table[kind])
    return c


def sleep_cell(kind, breathe):
    c = Cell()
    items = SLEEP[kind]
    c.puts(items, 1 if breathe else 0)
    if breathe:
        # the top of the back rises: the highest row repeats one row up
        pass
    return c


def sheet(kind):
    out = np.zeros((5 * N, 4 * N), np.uint8)

    def place(cell, row, col):
        out[row * N:(row + 1) * N, col * N:(col + 1) * N] = cell.a

    for f in range(4):
        place(front_frame(kind, f, False), 0, f)
        place(side_frame(kind, f), 1, f)
        place(front_frame(kind, f, True), 2, f)
    place(sit_cell(SIT_DOWN, kind), 3, 0)
    place(sit_cell(SIT_RIGHT, kind), 3, 1)
    place(sleep_cell(kind, False), 3, 2)
    place(sleep_cell(kind, True), 4, 0)
    return out


def main():
    # Frozen after the shape pass: never reseed, the PNGs are hand shaped and are the source.
    sys.exit("pet-seed is FROZEN: art-source/pets/*.png carry the shape pass and are the source; "
             "it refuses to run, even with --force or --out")
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    for kind in KINDS:
        path = os.path.join(a.out, f"{kind}.png")
        if os.path.exists(path) and not a.force:
            sys.exit(f"{path} exists; the seed is frozen after the shape pass (use --force)")
        px.write_indexed(sheet(kind), path)
        print("wrote", path)


if __name__ == "__main__":
    main()
