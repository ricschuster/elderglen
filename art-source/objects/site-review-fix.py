#!/usr/bin/env python3
"""site-review-fix: the F5n review fixes on the building site pictures (note 137, ruling 10).

Reads the four F5m summer pictures at commit 2f559b9b with `git show` (so a rerun never applies a
fix twice), mends them and writes objects/site-{coop,barn,stable,silo}.png; the -winter siblings
are the mended summer under its own snow. Helpers come from site-shape-pass.py, loaded without
running it. Sizes, anchors, footprints, openings and compositions unchanged (site-spec.json).

  1. Back course: gone. Trodden bare earth lies inside the frame instead (EARTH, WORN, TUFTS),
     so the stack and the trestle stand on something; trampled snow with
     the earth coming through in winter (BARE).
  2. Timbers: the beams' and posts' edges run straight (BEAMS, POSTS); one rare step a picture
     is kept (KEEP). Trestle legs cleaned (PATCH).
  3. Silo: the ring is the finished tower's foot, a lit ledge over large stones (FOOT) with the
     tower's first course begun on it (COURSE); the poles stand on the ledge, the hoops lap them
     and end at their outer edge (BEND); a lower pile (PILE).
  4. Coop: a taller crown on the hat (HAT), capped with a thin line of snow in winter.
  5. Shavings: a small heap of sawdust by each trestle (DUST), none elsewhere.
  6. Winter: the plinths' feet stand in an even drift, as the finished barn's (DRIFT).

Frozen since the F5o hand draw round (site-hand.py); the PNGs are the source, and a run here would
write the F5n pictures over them.
Hand lists only: no dither, noise or generated streaks.
Run from art-source/:  python3 objects/site-review-fix.py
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
REV = "2f559b9b"                                    # the F5m pictures


def load(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}.png"],
                         cwd=HERE, check=True, capture_output=True).stdout
    return px.read_indexed(io.BytesIO(raw)).copy()


# ================================================================= 1: the ground inside the frame
# bare earth: row, first and last column; it lies behind everything drawn
EARTH = {
    "coop": ((48, 14, 27), (48, 41, 50), (49, 10, 53), (50, 8, 56), (51, 7, 57), (52, 6, 57), (53, 7, 58),
             (54, 5, 58), (55, 5, 58), (56, 6, 58), (57, 5, 58), (58, 5, 58), (59, 5, 58), (60, 5, 58),
             (61, 5, 58), (62, 5, 58), (63, 5, 58), (64, 5, 58), (65, 5, 58), (66, 5, 58), (67, 5, 58),
             (68, 17, 32), (69, 17, 32), (70, 17, 31), (71, 18, 32), (72, 18, 30), (73, 20, 29), (74, 22, 26)),
    "barn": ((66, 47, 54), (67, 14, 23), (67, 44, 58), (67, 87, 93), (68, 11, 30), (68, 42, 66),
             (68, 84, 96), (69, 10, 69), (69, 80, 101), (70, 8, 103), (71, 7, 104),
             (72, 6, 104), (73, 6, 105), (74, 7, 105), (75, 5, 106), (76, 5, 106), (77, 6, 106), (78, 5, 106),
             (79, 5, 106), (80, 5, 106), (81, 5, 106), (82, 5, 106), (83, 5, 106), (84, 5, 106), (85, 5, 106),
             (86, 5, 106), (87, 5, 106), (88, 5, 106), (89, 5, 106), (90, 5, 106), (91, 5, 106), (92, 5, 106),
             (93, 5, 106), (94, 5, 106), (95, 17, 71), (96, 17, 71), (97, 17, 32), (97, 39, 71), (98, 17, 31),
             (98, 40, 71), (99, 18, 32), (99, 39, 70), (100, 18, 30), (100, 41, 69), (101, 21, 28),
             (101, 43, 52), (101, 56, 66), (102, 46, 50), (102, 59, 63)),
    "stable": ((36, 10, 17), (36, 47, 52), (37, 9, 21), (37, 45, 55), (38, 8, 26), (38, 42, 56), (39, 8, 29),
               (39, 39, 56), (40, 7, 33), (40, 36, 57), (41, 7, 57), (42, 8, 57), (43, 7, 57), (44, 6, 57), (45, 7, 58),
               (46, 5, 58), (47, 5, 58), (48, 5, 58), (49, 5, 58), (50, 5, 58), (51, 5, 58), (52, 5, 58),
               (53, 5, 58), (54, 5, 58), (55, 10, 53), (56, 11, 52), (57, 12, 53), (58, 14, 33),
               (58, 37, 50), (59, 18, 27), (59, 41, 46)),
}
# short darker scuffs where feet have gone, and blades of grass left standing: row, first, last
WORN = {
    "coop": ((53, 12, 16), (54, 14, 18), (58, 22, 27), (63, 11, 15), (64, 26, 29), (69, 21, 26), (70, 23, 27),
             (54, 43, 46), (64, 48, 49)),
    "barn": ((73, 44, 49), (74, 46, 52), (76, 60, 65), (74, 85, 90), (75, 26, 29), (84, 27, 31), (85, 28, 30),
             (91, 9, 11), (97, 48, 55), (98, 51, 57), (97, 63, 66), (96, 25, 29), (82, 90, 93), (90, 88, 92)),
    "stable": ((46, 35, 37), (47, 35, 38), (44, 19, 22), (55, 33, 37), (56, 18, 24), (57, 20, 26), (44, 44, 49),
               (54, 47, 48)),
}
TUFTS = {
    "coop": ((51, 20, 22), (52, 21, 21), (57, 11, 12), (61, 17, 18), (62, 17, 17), (71, 29, 30)),
    "barn": ((71, 28, 30), (72, 29, 29), (72, 56, 58), (73, 57, 57), (78, 41, 42), (79, 41, 41), (72, 94, 96),
             (73, 95, 95), (99, 60, 62), (98, 61, 61), (90, 29, 30), (89, 30, 30)),
    "stable": ((43, 35, 37), (44, 36, 36), (51, 9, 10), (57, 45, 46), (42, 47, 48)),
}
GROUND = {False: (("thatch", 4), ("bark", 4)), True: (("lawn", 2), ("lawn", 1))}     # body, scuffs
# winter: where the feet have gone through to the earth
BARE = {
    "coop": ((69, 20, 27), (70, 19, 29), (71, 21, 28), (72, 23, 26), (65, 44, 49), (66, 43, 50)),
    "barn": ((96, 47, 57), (97, 45, 59), (98, 50, 55), (92, 86, 92), (93, 85, 93)),
    "stable": ((54, 15, 28), (55, 14, 30), (56, 18, 25), (55, 43, 47), (56, 42, 48)),
}


def lay_earth(a, name, snowed):
    body, worn = (c(*k) for k in GROUND[snowed])
    g = np.zeros_like(a)
    for rows, v in ((EARTH, body), (WORN, worn), (TUFTS, 0)):
        for y, x0, x1 in rows[name]:
            g[y, x0:x1 + 1] = v
    for y, x0, x1 in BARE[name] if snowed else ():
        g[y, x0:x1 + 1] = c(*GROUND[False][0])
    return np.where(a == 0, g, a)


# ================================================================= 2: the timbers
# a beam's edge made straight: "T" or "B", its outline row, first and last column
BEAMS = {
    "coop": (("T", 36, 15, 21), ("B", 42, 44, 50)),
    "barn": (("T", 6, 35, 46), ("B", 12, 62, 68), ("B", 60, 83, 91), ("T", 54, 86, 97)),
    "stable": (("T", 1, 37, 45), ("B", 26, 26, 35), ("T", 20, 40, 45)),
}
# a post made straight: outer columns, first and last row
POSTS = {
    "coop": ((2, 8, 43, 66), (33, 39, 43, 66), (55, 61, 43, 66), (29, 34, 21, 25), (91, 95, 59, 64)),
    "barn": ((2, 8, 61, 93), (33, 39, 61, 93), (72, 78, 61, 93), (103, 109, 61, 93), (53, 58, 38, 43)),
    "stable": ((2, 8, 27, 54), (55, 61, 27, 54)),
}
KEEP = {"coop": (33, 47, 50), "barn": (103, 67, 71), "stable": (55, 45, 49)}     # post, rows of its step
# cells set by hand: x, y, rows of siding steps, "." left alone, "_" cleared
PATCH = {
    "coop": ((41, 62, ("1641", "1641", "1641", "1641", "1641")), (50, 62, ("1541",) * 5)),
    "barn": ((82, 88, (".164.", ".164.")), (94, 91, ("_1461", "_1461")), (95, 92, ("1461",))),
    "stable": (),
}
CHIPS = {                                           # the scattered shavings taken up: x, y, width
    "coop": ((27, 66, 2), (28, 67, 1), (22, 72, 3), (24, 73, 1), (80, 73, 2), (81, 74, 1), (68, 74, 3),
             (70, 75, 1)),
    "barn": ((27, 99, 2), (28, 100, 1), (65, 100, 3), (67, 101, 1)),
    "stable": ((14, 57, 3), (16, 58, 1), (26, 58, 2), (27, 59, 1), (36, 57, 2), (37, 58, 1)),
}
# the sawdust under the trestle: x, y, rows
DUST = {
    "coop": ((45, 64, (".66..", "66566")),),
    "barn": ((87, 91, ("..66...", ".66566.", "6656655")),),
    "stable": ((42, 55, (".66..", "66566")),),
}


def cells(a, x, y, rows):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ".":
                a[y + j, x + i] = 0 if ch == "_" else c("siding", int(ch))


def straighten(a, name):
    for side, at, x0, x1 in BEAMS[name]:
        d = 1 if side == "T" else -1
        for k, s in enumerate((1, 6 if d > 0 else 4, 5)):
            a[at + k * d, x0:x1 + 1] = c("siding", s)
    kx, k0, k1 = KEEP[name]
    for x0, x1, y0, y1 in POSTS[name]:
        for y in range(y0, y1 + 1):
            if x0 == kx and k0 <= y <= k1:
                continue
            for x, s in ((x0, 1), (x0 + 1, 6), (x1 - 1, 4), (x1, 1)):
                a[y, x] = c("siding", s)
            if a[y, x0 + 2] == c("siding", 6):      # the light edge that had moved in
                a[y, x0 + 2] = c("siding", 5)


HAT = (66, 35, ("....00000....",
                "...0333210...",
                "...0332210...",
                "...0332210...",
                "...0bbbbb0...",
                ".00333222100.",
                "0332222221110",
                ".00000000000."))


def frame(name):
    """The mended summer picture without the ground."""
    a = load(f"site-{name}")
    for x, y, n in CHIPS[name]:
        assert all(ramp(v) == "siding" for v in a[y, x:x + n]), (name, x, y)
        a[y, x:x + n] = 0
    top = {"coop": 60, "barn": 80, "stable": 50}[name]              # the back course and its crumbs
    old = np.isin(np.vectorize(ramp)(a), ("stone", "soil"))
    old[top:] = False
    a[old] = 0
    straighten(a, name)
    for p in PATCH[name]:
        cells(a, *p)
    if name == "coop":
        x0, y0, rows = HAT
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".":
                    a[y0 + j, x0 + i] = c("linen", 1) if ch == "b" else c("cloth", int(ch))
    return a


# ================================================================= 3: the silo
# the foot's stones laid flat, row 0 the ledge's lit edge; each column drops by the ring's curve
FOOT = ((3, 3, 4, 4, 2), (8, 3, 8, 4, 2), (17, 3, 9, 4, 3), (27, 3, 6, 4, 2), (34, 3, 6, 4, 2), (41, 3, 4, 4, 2),
        (3, 8, 7, 3, 2), (11, 8, 9, 3, 2), (21, 8, 8, 3, 3), (30, 8, 7, 3, 2), (38, 8, 7, 3, 2))
COURSE = ((11, -6, 4, 4, 3), (16, -6, 5, 4, 3))     # the tower's first stones, on the ledge
PILE = ((29, 46, 91, 2), (31, 47, 88, 2))           # as site-shape-pass.STACKS
BEND = "0000001223334444444"                        # a hoop's drop from its left pole's edge to the middle
MIDROW = 75


def bend(x):
    k = min(x, 47 - x) - 4
    return int(BEND[min(k, len(BEND) - 1)])


def hoop(a, cy, front, x0, x1):
    p = {}
    for x in range(x0, x1 + 1):
        for k in range(3 if front else 2):
            s = (6, 5, 4)[k] - (x > 36) if front else 3 - k + (x < 14)
            p[x, cy + bend(x) + k if front else cy - 3 - bend(x) + k] = s
    if front:
        for k in range(3):                          # it turns away at the pole's outer edge
            for x in (5, 42):
                if (x, cy + k) in p:
                    p[x, cy + k] = 4 if x < 24 else 3
    for x, y in p:
        for j in (-1, 1):
            if (x, y + j) not in p:
                a[y + j, x] = c("siding", 1)
    for x in (x0 - 1, x1 + 1):
        for y in {y for q, y in p if q in (x - 1, x + 1)}:
            a[y, x] = c("siding", 1)
    for (x, y), s in p.items():
        a[y, x] = c("siding", s)


def silo():
    a = np.zeros_like(load("site-silo"))
    drop = [int(round(sp.arc(x, 6))) for x in range(48)]
    for x in range(3, 45):                          # inside: the far wall and the floor
        rim = MIDROW - drop[x]
        for y in range(rim, MIDROW + 1 + drop[x]):
            a[y, x] = c(*GROUND[False][0]) if y > rim + 7 else c("stone", 1)
        a[rim - 1, x] = c("stone", 0)
        for k, s in ((0, 4), (1, 3)):
            a[rim + k, x] = c("stone", s - (x > 34))
    for (x, y), s in sp.body(sp.INNER).items():
        if y < 8 and y < 2 * drop[x]:
            a[MIDROW - drop[x] + y, x] = c("stone", min(s, 2))
    for cy, x1 in ((53, 38), (34, 38), (15, 30)):
        hoop(a, cy, False, 10, x1)
    sp.post(a, 21, 25, 4, 80, back=1)
    a[80, 21:26] = c("siding", 1)
    front = sp.masonry(FOOT)
    for (x, y), s in front.items():
        yy = MIDROW + y + drop[min(44, max(3, x))]
        if 0 <= yy < 96:
            s = 1 if y == 2 and 2 < x < 45 else s
            a[yy, x] = c("stone", s - 1 if x > 34 and s > 2 else s)
    for x in range(2, 46):
        y = MIDROW + drop[min(44, max(3, x))]
        for k, s in ((0, 4), (1, 3)):
            a[y + k, x] = c("stone", 0 if x in (2, 45) else s - (x > 34))
        foot = [q for q in range(96) if a[q, x]][-1]
        a[y + 2:foot, x][a[y + 2:foot, x] == 0] = c("stone", 1)     # the joint runs on where the curve steps
    for (x, y), s in sp.masonry(COURSE).items():
        a[MIDROW + y + drop[x], x] = c("stone", 1 if y == -2 else s)
    sp.post(a, 4, 9, 0, 78)
    sp.post(a, 38, 43, 8, 78)
    for x, y, n in ((6, 6, 5), (7, 42, 4), (6, 64, 5), (40, 13, 4), (41, 43, 5), (40, 66, 4)):
        a[y:y + n, x] = c("siding", 4)
    for cy in (53, 34):
        hoop(a, cy, True, 5, 42)
    hoop(a, 15, True, 5, 19)
    sp.end_grain(a, (19, 19, 21))
    for x, y in ((6, 54), (41, 54), (6, 35), (41, 35), (6, 16)):    # one dark peg through each lap
        a[y, x] = c("siding", 2)
    sp.stack(a, PILE, (32, 41), 95)
    return a


# ================================================================= 6: winter
# the F5m snow (site-shape-pass.SNOW) without the back course, the plinths' feet, the hat and the silo
DROPPED = {
    "coop": ((9, 45), (40, 45), (0, 75), (33, 75), (1, 74), (36, 74), (17, 52), (66, 35)),
    "barn": ((9, 65), (26, 65), (51, 65), (79, 65), (0, 103), (33, 103), (72, 103), (2, 102), (75, 102), (43, 73)),
    "stable": ((9, 36), (16, 36), (34, 36), (0, 59), (53, 59), (20, 43)),
}
SNOW_SILO = (
    (5, 0, "2332"), (39, 7, "2322"), (22, 3, "222"),
    (10, 14, "2233222211"),
    (10, 33, "12233222321"), (21, 37, "23322"), (26, 33, "223322222211"),
    (10, 52, "12232233221"), (21, 56, "22332"), (26, 52, "232223322111"),
    (10, (74, -1), "12222222122"), (26, (74, -1), "222212222211"),
    (11, 70, "2232222331"),
    (2, (75, 1), "12"), (10, (75, 1), "12222322232223222222232222"), (44, (75, 1), "21"),
    (31, 87, "12233222322321"))
# the drift at a plinth's foot: first column, then its upper and lower row; 7 and 5 snow, "." stone
DRIFT = {
    "coop": ((0, "7777.....7777...7", "57555777775557755"),
             (33, "77....7777......777......77777", "5577775555777777555777777555577")),
    "barn": ((0, "777......7777...7", "55577777755557777"), (33, "77...7", "557775"),
             (72, "777....77777.......7777......777.......7", "5557777555557777777555577777755577777775")),
    "stable": ((0, "777....7777", "55577775555"), (53, "7777...777.", "55557775557")),
}
DRIFT_SILO = "0000777700007770000007777000077700000077770"   # 1 row over the foot's lower edge, from column 2
HAT_SNOW = ((70, 35, "77777"), (67, 40, "77"), (76, 40, "77"))


def winter(a, name):
    """a: the picture without its ground (the silo whole)."""
    out = a.copy()
    snow = SNOW_SILO if name == "silo" else [s for s in sp.SNOW[name] if s[:2] not in DROPPED[name]]
    assert name == "silo" or len(snow) == len(sp.SNOW[name]) - len(DROPPED[name])
    for x0, y0, depths in snow:
        for i, d in enumerate(depths):
            x, d = x0 + i, int(d)
            if x >= a.shape[1]:
                break
            y = y0 if isinstance(y0, int) else y0[0] + y0[1] * int(round(sp.arc(min(44, max(3, x)), 6)))
            while y < a.shape[0] and not a[y, x]:
                y += 1
            if not d or y == a.shape[0]:
                continue
            if y and not a[y - 1, x] and 0 < i < len(depths) - 1:
                out[y - 1, x] = c("lawn", 2)                    # the soft edge on white ground
            for k in range(d):
                if y + k < a.shape[0] and a[y + k, x]:
                    out[y + k, x] = c("lawn", 7 if k < d - 1 or d == 1 else 5)
    h = a.shape[0]
    for x0, *rows in DRIFT.get(name, ()):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != "." and a[h - 2 + j, x0 + i]:
                    out[h - 2 + j, x0 + i] = c("lawn", int(ch))
    if name == "coop":
        for x, y, r in HAT_SNOW:
            for i, ch in enumerate(r):
                out[y, x + i] = c("lawn", int(ch))
    if name == "silo":
        out[a == c(*GROUND[False][0])] = c(*GROUND[True][0])
        for x in range(2, 46):                                  # the foot's own drift
            ys = [y for y in range(80, 95) if ramp(a[y, x]) == "stone"]
            if ys and (max(ys) == 95 or not a[max(ys) + 1, x]):
                out[max(ys), x] = c("lawn", 5)
                if DRIFT_SILO[min(x - 2, len(DRIFT_SILO) - 1)] == "7":
                    out[max(ys) - 1, x] = c("lawn", 7)
    return out


def pictures(name):
    if name == "silo":
        a = silo()
        return a, winter(a, name)
    a = frame(name)
    w = lay_earth(winter(a, name), name, True)
    for x, y, rows in DUST[name]:
        cells(a, x, y, rows)
    return lay_earth(a, name, False), w


if __name__ == "__main__":
    for nm in ("coop", "barn", "stable", "silo"):
        for sfx, pic in zip(("", "-winter"), pictures(nm)):
            px.write_indexed(pic, os.path.join(HERE, f"site-{nm}{sfx}.png"))
        print("wrote", nm, pic.shape)
