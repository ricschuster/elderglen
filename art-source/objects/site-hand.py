#!/usr/bin/env python3
"""site-hand: the F5o hand draw round on the building site pictures (note 137, ruling 10).

Reads the eight F5n pictures at commit 8bf91e57 with `git show` (so a rerun never applies the round
twice), edits the summer timbers and stones, carries them to winter wherever no snow lies, and
writes objects/site-{coop,barn,stable,silo}.png and their -winter siblings. The stone helper comes
from site-shape-pass.py, loaded without running it. Sizes, anchors, footprints, openings and
compositions unchanged (site-spec.json).

  1. Winter ground: the pale blue sheet is gone; boot prints lead in, with a little kicked up snow
     (PRINTS, KICKED). Bare earth only as a thin broken line under the boards (SHELTER).
  2. Summer earth: an uneven back edge (TOP), worn spots and scuffs (LIGHT, DARK), grass at the rim
     (TUFTS).
  3. Silo: the next course's first two stones, lit and bedded on the ledge (COURSE); the foot's
     stones laid wider, their joints on the steps of the curve (FOOT).
  4. Stable: the two leaning rafters step one px every four rows (RAFTERS).
  5. Hand marks: grain, end grain and a few adze marks (CLEAN, MARKS), cracks and lit
     corners on the stones (STONES), uneven board ends (BOARDS).

Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/site-hand.py
"""
import importlib.util
import io
import os
import subprocess

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("sp", os.path.join(HERE, "site-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)
px, c, ramp = sp.px, sp.c, sp.ramp
REV = "8bf91e57"                                    # the F5n pictures

# the characters of the hand drawn cells: digits siding, a to e stone, "_" cleared, "." left alone
KEY = {**{str(i): ("siding", i) for i in range(8)}, **{"abcde"[i]: ("stone", i) for i in range(5)},
       "S": ("lawn", 7), "s": ("lawn", 5)}


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


def cells(a, patches):
    for x, y, rows in patches:
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".":
                    a[y + j, x + i] = 0 if ch == "_" else c(*KEY[ch])


# ================================================================= 1 and 2: the ground
EARTH, WORN, SCUFF = ("thatch", 4), ("siding", 4), ("post", 3)
# the earth's back edge: first and last column, its top row. The front edge is F5n's
TOP = {
    "coop": ((9, 10, 51), (11, 13, 49), (14, 19, 48), (20, 21, 49), (22, 27, 48), (28, 30, 50), (31, 32, 49),
             (40, 41, 50), (42, 47, 48), (48, 54, 49)),
    "barn": ((9, 10, 70), (11, 15, 68), (16, 18, 69), (19, 24, 67), (25, 29, 68), (30, 32, 70),
             (40, 41, 70), (42, 46, 68), (47, 48, 67), (49, 54, 66), (55, 56, 68), (57, 63, 67), (64, 67, 68),
             (68, 71, 70), (79, 80, 70), (81, 86, 68), (87, 93, 67), (94, 95, 69), (96, 102, 68)),
    "stable": ((9, 10, 39), (11, 17, 37), (18, 22, 38), (23, 29, 37), (30, 32, 38), (33, 40, 37), (41, 43, 39),
               (44, 49, 38), (50, 54, 39)),
}
# worn pale where people walk, darker where they scuff or a thing stands: row, first, last column
LIGHT = {
    "coop": ((69, 22, 26), (70, 20, 28), (71, 21, 29), (72, 23, 27), (61, 15, 19), (62, 13, 21), (63, 14, 18)),
    "barn": ((98, 51, 57), (99, 47, 52), (99, 56, 60), (100, 46, 51), (97, 26, 29), (98, 25, 30), (99, 25, 28),
             (75, 60, 65), (76, 57, 64)),
    "stable": ((56, 24, 30), (57, 21, 31), (58, 23, 28), (43, 37, 41), (44, 36, 43)),
}
DARK = {
    "coop": ((53, 13, 16), (54, 15, 18), (57, 25, 28), (66, 26, 29), (67, 28, 30), (53, 44, 46)),
    "barn": ((73, 45, 49), (74, 48, 52), (96, 46, 53), (96, 58, 64), (84, 28, 31), (85, 27, 29), (72, 27, 29),
             (73, 84, 88), (74, 87, 90), (90, 10, 12)),
    "stable": ((41, 20, 24), (42, 23, 26), (55, 14, 21), (55, 26, 32), (49, 36, 38), (42, 46, 49)),
}
# grass biting into the rim: x, y, rows; "_" is where the meadow shows
TUFTS = {
    "coop": ((18, 71, ("_..", "__.", "___")), (29, 69, ("..._", "._._", "____")), (9, 56, ("_.", "__", "_.")),
             (24, 48, ("___", "_._"))),
    "barn": ((17, 98, ("_..", "__.", "___")), (40, 96, ("_...", "_._.", "____")), (53, 99, ("_..", "_._")),
             (30, 93, (".._", "_._", "___")), (49, 66, ("____", "__._", ".._.")), (88, 67, ("___", "_.."))),
    "stable": ((10, 55, ("_..", "__.", "___")), (34, 56, (".._.", "_._.", "____")), (9, 45, ("_.", "__")),
               (26, 37, ("___", "._."))),
}
# winter: a boot print is two wide and three high, left and right in turn: x, y of its top
PRINTS = {
    "coop": ((21, 72), (25, 69), (21, 65), (25, 61), (22, 57)),
    "barn": ((26, 100), (29, 96), (26, 92), (55, 100), (59, 97), (64, 99), (69, 95), (70, 90)),
    "stable": ((32, 57), (36, 54), (36, 48), (34, 43)),
}
PRINT, RIM = ("glass", 3), ("lawn", 6)
KICKED = {                                          # lumps of kicked up snow: row, first, last column
    "coop": ((73, 18, 19), (74, 17, 20), (68, 29, 30), (69, 28, 32), (60, 18, 20), (61, 17, 19)),
    "barn": ((100, 49, 51), (101, 47, 52), (98, 68, 69), (99, 67, 71), (95, 30, 31), (96, 31, 32),
             (101, 29, 31)),
    "stable": ((56, 26, 28), (57, 25, 29), (41, 38, 40), (42, 37, 41)),
}
SHELTER = {                                         # a thin dark line of bare earth right under the boards
    "coop": ((66, 45, 48), (69, 73, 78)),
    "barn": ((94, 51, 58), (95, 51, 53), (93, 85, 89)),
    "stable": ((54, 19, 25), (57, 43, 46)),
}


def lines(g, rows, v):
    for y, x0, x1 in rows:
        g[y, x0:x1 + 1] = v


def summer_ground(name, old):
    g = np.where(np.isin(old, (c("thatch", 4), c("bark", 4))), c(*EARTH), 0)
    for x0, x1, top in TOP[name]:
        for x in range(x0, x1 + 1):
            g[:top, x] = 0
            g[top:top + 24, x] = c(*EARTH)
    lines(g, LIGHT[name], c(*WORN))
    lines(g, DARK[name], c(*SCUFF))
    for x, y, rows in TUFTS[name]:
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".":
                    g[y + j, x + i] = 0
    return g


def winter_ground(name, shape):
    g = np.zeros(shape, np.uint8)
    lines(g, KICKED[name], c(*RIM))
    for k, (x, y) in enumerate(PRINTS[name]):
        g[y:y + 2, x:x + 2] = c(*PRINT)
        g[y + 2, x + 1 - k % 2] = c(*PRINT)         # the heel, on the inner side
    lines(g, SHELTER[name], c("post", 2))
    return g


# ================================================================= 3: the silo
# the foot's stones: x, y, width, height, tone; row 0 is the ledge's lit edge
FOOT = ((3, 3, 4, 4, 3), (8, 3, 7, 4, 3), (16, 3, 8, 4, 3), (25, 3, 8, 4, 2), (34, 3, 6, 4, 2), (41, 3, 4, 4, 2),
        (3, 8, 6, 3, 3), (10, 8, 9, 3, 2), (20, 8, 8, 3, 3), (29, 8, 8, 3, 2))
COURSE = ((10, 74, ("aaaaab", "eeeedb", "edddcb", "ddddcb", "dddccb", "ccccbb", "bbbbbb")),
          (16, 75, ("aaaaa", "eeeed", "edddc", "ddddc", "ddddc", "ccccb", "bbbbb")))
COURSE_SNOW = ((10, 75, ("SSSSs", "Ss.ss")), (16, 76, ("SSSSs", "s.sSs")))


def foot(a):
    """The ring's face under its ledge, inside the outline it has."""
    front = sp.masonry(FOOT)
    for x in range(3, 45):
        top = 81 - int(round(sp.arc(24, 6) - sp.arc(x, 6)))
        ys = [y for y in range(top + 2, 93) if ramp(a[y, x]) == "stone" and a[y, x] != c("stone", 0)]
        for y in ys:
            s = 1 if y == top + 2 else front.get((x, y - top), 1)
            a[y, x] = c("stone", max(1, s - 1 if x > 34 and s > 2 else s))


# ================================================================= 4: the stable's rafters
RAFTERS = ((6, 0), (19, 1))                         # the left edge at the top, and whether a seat is cut


def rafters(a):
    a[4:20, 17:23][np.isin(a[4:20, 17:23], [c("siding", i) for i in range(8)])] = 0
    a[7:20, 3:10] = 0
    a[4, 16:23], a[5, 16:23], a[6, 16:23] = c("siding", 5), c("siding", 4), c("siding", 1)
    a[3, 18:24] = c("siding", 5)
    a[7:20, 16:18] = 0
    for x0, seat in RAFTERS:
        if seat:
            a[3, x0:x0 + 5] = c("siding", 1)
        for y in range(4 if seat else 7, 20):
            x = x0 - (y - 4) // 4
            for i, ch in enumerate("16541"):
                a[y, x + i] = c("siding", int(ch))
    for y in range(4, 20):                          # the back post beside it
        for i, ch in enumerate("15431"):
            if y > 4 or i:
                a[y, 11 + i] = c("siding", int(ch))


# ================================================================= 5: hand marks
# the rafters' old grain, a checker, taken up: x, y, rows
CLEAN = {
    "coop": tuple((x, y, ("5",)) for x, y in ((14, 24), (13, 25), (12, 26), (11, 27)))
    + tuple((x, y, ("4",)) for x, y in ((46, 21), (47, 22), (48, 23), (49, 24)))
    + tuple((40, y, ("_",)) for y in range(62, 67)),
    "barn": ((16, 19, ("5",)), (16, 20, ("5",)), (16, 21, ("5",)), (49, 32, ("5",)), (49, 33, ("5",)),
             (81, 85, ("_1641_",)), (81, 86, ("_1641_",)), (81, 87, ("_1641_",)),
             (81, 88, ("1641__",)), (81, 89, ("1641__",)), (81, 90, ("1641__",)),
             (80, 91, ("1641__",)), (80, 92, ("1641__",)), (80, 93, ("1641__",)),
             (93, 85, ("_1461__",) * 3), (94, 88, ("_1461_",) * 3), (95, 91, ("_1461",) * 3)),
    "stable": ((14, 45, ("1",)),),
    "silo": (),
}
# a mark: x, y, length, step, the way it runs ("v", "h", "/" and "\\" one px a row)
MARKS = {
    "coop": ((10, 29, 5, 4, "/"), (38, 14, 5, 3, "\\"), (52, 28, 6, 3, "\\"),
             (47, 39, 2, 4, "v"), (50, 39, 1, 4, "v"), (52, 39, 2, 4, "v"),
             (73, 57, 7, 5, "h"), (84, 56, 4, 5, "h"), (71, 66, 5, 4, "h"), (45, 59, 4, 4, "h"),
             (67, 60, 1, 7, "v")),
    "barn": ((19, 15, 5, 4, "v"), (12, 27, 3, 4, "v"), (5, 46, 1, 4, "v"), (27, 24, 5, 3, "v"), (25, 37, 5, 3, "v"),
             (46, 35, 1, 4, "v"), (64, 8, 1, 4, "v"), (30, 10, 2, 4, "v"), (33, 9, 2, 4, "v"), (35, 10, 1, 4, "v"),
             (71, 9, 1, 4, "v"), (48, 82, 8, 5, "h"), (58, 81, 5, 5, "h"), (49, 88, 6, 4, "h"),
             (60, 91, 5, 4, "h"), (46, 64, 1, 4, "v"), (88, 82, 5, 4, "h"), (97, 64, 3, 4, "\\")),
    "stable": ((7, 9, 2, 4, "v"), (32, 10, 5, 4, "v"), (50, 9, 4, 3, "v"), (13, 31, 4, 3, "v"),
               (33, 23, 2, 4, "v"), (35, 22, 2, 4, "v"), (19, 44, 6, 5, "h"), (22, 47, 7, 5, "h"),
               (25, 51, 5, 4, "h"), (44, 48, 4, 4, "h")),
    "silo": ((23, 22, 4, 4, "v"), (23, 64, 5, 3, "v"), (19, 39, 5, 4, "h"), (27, 58, 4, 4, "h"),
             (35, 90, 5, 4, "h")),
}
STONES = {                                          # a lit corner, a crack
    "coop": ((9, 68, ("e",)), (41, 69, ("c.", "b.", ".b")), (58, 68, ("e",))),
    "barn": ((34, 95, ("e",)), (81, 96, ("c.", ".b", ".b")), (100, 96, ("e",))),
    "stable": ((56, 57, ("c", "b")),),
    "silo": ((11, 85, ("c.", ".b")),),
}
BOARDS = {                                          # board ends made uneven
    "barn": ((63, 80, ("1.__", "71__", "71__", "71__")),),
    "stable": ((29, 42, ("11__", "71___", "71___")),),
}
BOARDS_SNOW = {"barn": ((65, 79, ("__",) * 5),), "stable": ((31, 41, ("___",) * 4),)}    # and the snow there


def mark(a, marks):
    for x, y, n, s, way in marks:
        for i in range(n):
            dx, dy = {"v": (0, i), "h": (i, 0), "/": (-i, i), "\\": (i, i)}[way]
            assert ramp(a[y + dy, x + dx]) == "siding", (x, y, i)
            a[y + dy, x + dx] = c("siding", s)


def pictures(name):
    s0, w0 = load(f"site-{name}"), load(f"site-{name}-winter")
    old = s0.copy()
    if name != "silo":                              # lift the old ground; the snow's soft edge stays
        s0[np.isin(s0, (c("thatch", 4), c("bark", 4)))] = 0
        soft = np.zeros_like(s0, bool)
        soft[:-1] = (w0[:-1] == c("lawn", 2)) & (s0[1:] > 0) & np.isin(w0[1:], (c("lawn", 7), c("lawn", 5)))
        w0[np.isin(w0, (c("lawn", 1), c("lawn", 2), c("thatch", 4))) & ~soft] = 0
    s1 = s0.copy()
    if name == "silo":
        foot(s1)
        cells(s1, COURSE)
    if name == "stable":
        rafters(s1)
    cells(s1, CLEAN[name])
    cells(s1, BOARDS.get(name, ()))
    mark(s1, MARKS[name])
    cells(s1, STONES[name])
    w1 = np.where(w0 == s0, s1, w0)
    if name == "silo":
        for x, y, rows in COURSE:
            for j, r in enumerate(rows):
                w1[y + j, x:x + len(r)] = s1[y + j, x:x + len(r)]
        cells(w1, COURSE_SNOW)
        w1[s0 == c(*EARTH)] = np.where(s1 == c(*EARTH), c("lawn", 4), w1)[s0 == c(*EARTH)]
    cells(w1, BOARDS_SNOW.get(name, ()))
    if name != "silo":
        s1 = np.where(s1 == 0, summer_ground(name, old), s1)
        w1 = np.where(w1 == 0, winter_ground(name, w1.shape), w1)
    return s1, w1


if __name__ == "__main__":
    for nm in ("coop", "barn", "stable", "silo"):
        for sfx, pic in zip(("", "-winter"), pictures(nm)):
            px.write_indexed(pic, os.path.join(HERE, f"site-{nm}{sfx}.png"))
        print("wrote", nm, pic.shape)
