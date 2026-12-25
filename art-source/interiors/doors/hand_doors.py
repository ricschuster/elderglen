"""The doors of people's private rooms (note 146 G6), drawn as `<kind>-<frame>`, frame 0 shut, 1 swinging, 2 open.

    python3 art-source/interiors/doors/hand_doors.py      (rewrite the PNGs beside this file)
    python3 art-source/interiors/export.py doors          (pack them as `int-door-<kind>-<frame>`)

Front doors (32 by 48) fill a two tile opening in a wall seen from the front, foot on the gate's tile row. The
frame is the same in every frame, only the two leaves turn. Side doors (32 by 80) stand in a one tile wall with
the opening two tiles tall: the cell starts 8 px left of the gate's tile and 48 px above it, and the leaf swings
to the RIGHT (the game mirrors it). The hatch (24 by 12) closes the hole over the fisher's ladder.
"""
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "human"))
from seed import px  # noqa: E402

_idx = {}
with open(os.path.join(HERE, "..", "..", "palette", "elderglen.gpl")) as f:
    rows = [m for m in (re.match(r"\s*\d+\s+\d+\s+\d+\s+(.*\S)", ln) for ln in f) if m]
for i, m in enumerate(rows):
    _idx[m.group(1)] = i


def c(name):
    return _idx[name]


T = {k: [c(f"{r} {s}") for s in range(n)] for k, r, n in [
    ("H", "siding", 8), ("M", "timber", 5), ("K", "stone", 5), ("P", "post", 5), ("t", "thatch", 8), ("g", "gold", 5),
    ("m", "cream", 5), ("v", "silver", 6), ("w", "limewash", 7), ("o", "wool", 6), ("G", "glass", 4)]}


def at(tok):
    return T[tok[0]][int(tok[1])]


# --- front doors -------------------------------------------------------------------------------------------

FRONT = {
    # rim: outer edge, body, lit, shade, inner outline; leaf: lit edge, board, board b, seam, deep; band, stud
    "brimmer": dict(rim=["H1", "t5", "t6", "t4", "M0"], leaf=["H5", "H4", "H3", "H2", "H1"], band=["K1", "K3"],
                    stud="g3", arch="round"),
    "dwarf": dict(rim=["K0", "K2", "K3", "K1", "M0"], leaf=["H3", "M3", "M2", "M1", "M0"], band=["K1", "K3"],
                  stud="g3", arch="square"),
    "wizard": dict(rim=["K0", "K2", "K3", "K1", "M0"], leaf=["H5", "H4", "H3", "H2", "H1"], band=["o1", "o3"],
                   stud="g4", arch="point"),
}
JAMB = 3


def arch_top(kind):
    """The first open row of each column of the 32 px wide frame."""
    tops = []
    for x in range(32):
        d = abs(x - 15.5)
        if d > 15.5 - JAMB:
            tops.append(48)
        elif kind == "round":
            tops.append(int(round(18 - (max(0.0, 13.2 ** 2 - d * d)) ** 0.5)))
        elif kind == "point":
            tops.append(int(round(5 + (d / 12.5) ** 1.6 * 12)))
        else:
            tops.append(5 + max(0, int(d - 9)))
    return tops


def leaf_front(s, top):
    """One leaf, 13 px wide, hinge at column 0, free edge at column 12: four boards, two bands, a ring."""
    lit, a, b, seam, deep = map(at, s["leaf"])
    out = np.zeros((48, 13), np.uint8)
    for x in range(13):
        col = {0: deep, 1: lit, 4: seam, 5: lit, 8: seam, 9: lit, 12: deep}.get(x, a)
        out[top[JAMB + x]:47, x] = col
    out[26:38, 6] = b  # one board a little darker than its neighbours, below the first band
    dark, light = map(at, s["band"])
    for y in (21, 39):
        out[y, 1:11] = light
        out[y + 1, 1:11] = dark
        out[y + 1, 11] = dark
        for x in (2, 6, 10):
            out[y, x] = at(s["stud"])
    out[29:32, 10] = at(s["stud"])
    out[31, 9:11] = at("g2")
    out[44:46, 1:12] = seam
    out[46, :] = at("M0")
    return out


def grain(a, seam, spots):
    """The hand pass: short grain marks and knots, placed by eye."""
    for x, y, n in spots:
        if a[y, x] and a[y + n - 1, x]:
            a[y:y + n, x] = seam


def front(kind):
    s = FRONT[kind]
    top = arch_top(s["arch"])
    edge, body, lit, shade, line = map(at, s["rim"])
    frame = np.zeros((48, 32), np.uint8)
    for x in range(32):
        frame[:top[x], x] = body
    frame[0, :] = edge
    frame[1, 1:31] = lit
    frame[:, 0] = edge
    frame[:, 31] = edge
    frame[1:47, 1] = lit
    if s["arch"] == "round":
        for x, y in ((0, 0), (31, 0)):
            frame[y, x] = 0
        frame[1, 1] = frame[1, 30] = edge
    # the reveal: a dark line all round the opening, and a shade over it
    for x in range(JAMB, 32 - JAMB):
        frame[top[x] - 1, x] = line
        if top[x] >= 3:
            frame[top[x] - 2, x] = shade
        for n in (x - 1, x + 1):
            if JAMB <= n < 32 - JAMB and top[n] > top[x] + 1:
                frame[top[x]:top[n], n] = line
    side = top[JAMB]
    frame[side - 1:47, JAMB - 1] = line
    frame[side - 1:47, 32 - JAMB] = line
    frame[47, :JAMB] = frame[47, 32 - JAMB:] = line
    if s["arch"] == "round":  # a hat peg's worth of trim: the keystone boss
        frame[1:4, 15:17] = at("H4")
        frame[2, 15:17] = at("g3")
        frame[3, 14] = frame[3, 17] = shade
    elif s["arch"] == "square":  # cut stone joints and a rune over the door
        for x in (7, 24):
            frame[1:4, x] = edge
        for x, y in ((14, 2), (15, 1), (16, 1), (17, 2), (15, 3), (16, 3)):
            frame[y, x] = at("g2")
        for y in (15, 30):
            frame[y, 1:3] = frame[y, 29:31] = edge
    else:  # rough courses, a small star
        for x, y in ((5, 5), (6, 5), (26, 4), (25, 4), (9, 3), (22, 3)):
            frame[y, x] = edge
        for x, y in ((15, 1), (16, 1), (14, 2), (15, 2), (16, 2), (17, 2)):
            frame[y, x] = at("G2")
        for y in (20, 34):
            frame[y, 1:3] = frame[y, 29:31] = edge
    leaf = leaf_front(s, top)
    grain(leaf, at(s["leaf"][2]), [(3, 24, 4), (2, 33, 3), (7, 13, 5), (10, 15, 3), (11, 24, 3), (10, 34, 4), (3, 17, 2)])
    out = []
    # columns of the leaf kept when it is turned away: shut, half, folded back on the jamb
    for keep in (list(range(13)), [0, 1, 2, 3, 4, 5, 6, 12], [0, 1, 6, 12]):
        a = frame.copy()
        n = len(keep)
        for k, src in enumerate(keep):
            for x in (JAMB + k, 31 - JAMB - k):
                col = leaf[:, src].copy()
                # a turned leaf follows the arch where it stands, and its free edge drops towards us
                y0 = max(top[JAMB + k], top[JAMB + src]) if n < 13 else top[JAMB + k]
                col[:y0] = 0
                if n < 13 and y0 < 47:
                    col[y0] = at("M0")
                put = col > 0
                a[put, x] = col[put]
        if n < 13:  # the light on the free edge
            for x in (JAMB + n - 1, 31 - JAMB - n + 1):
                on = a[:, x] > 0
                on[:20] = False
                on[46:] = False
                a[on, x] = at(s["leaf"][1])
                a[20 + 24:47, x] = at("M0")
        out.append(a)
    return out


# --- side doors --------------------------------------------------------------------------------------------

SIDE = {
    # outline, lit, body, panel, panel deep, shade, cap light, metal, metal dark
    "oak": ["M0", "H5", "H4", "H3", "H2", "H2", "H6", "g3", "g2"],
    "dwarf": ["M0", "H3", "M3", "M2", "M1", "M1", "K3", "K3", "K1"],
    "elf": ["v1", "v5", "v4", "m3", "m2", "v3", "w5", "g3", "G2"],
}
OX, OY = 8, 48  # the gate's tile inside the cell


def side(kind):
    o, lit, body, panel, deep, shade, cap, metal, mdark = map(at, SIDE[kind])
    # shut: the leaf edge on, 10 wide and 42 tall, its foot on the south jamb
    a = np.zeros((80, 32), np.uint8)
    x0, x1, y0, y1 = OX + 3, OX + 12, OY - 10, OY + 31
    a[y0:y1 + 1, x0:x1 + 1] = o
    a[y0 + 1:y0 + 4, x0 + 1:x1] = cap
    a[y0 + 3, x0 + 1:x1] = body
    a[y0 + 4, x0 + 1:x1] = o
    a[y0 + 5:y1, x0 + 1] = lit
    a[y0 + 5:y1, x0 + 2:x1 - 1] = body
    a[y0 + 5:y1, x1 - 1] = shade
    for p0, p1 in ((y0 + 8, y0 + 20), (y0 + 26, y1 - 5)):
        a[p0:p1, x0 + 3:x1 - 2] = panel
        a[p0, x0 + 3:x1 - 2] = deep
        a[p0:p1, x0 + 3] = deep
    for y in (y0 + 6, y1 - 3):  # hinge straps
        a[y, x0 + 1:x1] = metal if kind == "dwarf" else mdark
    a[y0 + 22:y0 + 24, x0 + 4:x0 + 6] = metal  # the knob, and its shade
    a[y0 + 24, x0 + 4:x0 + 6] = mdark
    a[y0 + 13:y0 + 15, x0 + 5] = body  # hand marks: a knot, a rubbed foot
    a[y1 - 1, x0 + 2:x0 + 5] = deep
    if kind == "elf":  # a leaf cut in the panel
        for x, y in ((5, 12), (4, 13), (5, 13), (4, 14), (5, 14), (5, 15)):
            a[y0 + y, x0 + x] = at("G2")
    if kind != "elf":
        a[y0, x0] = a[y0, x1] = 0

    # swinging: the leaf at an angle, hinge on the north jamb, free edge out to the right and down
    b = np.zeros((80, 32), np.uint8)
    w = 14
    for i in range(w):
        x = OX + 7 + i
        foot = OY + 3 + i
        head = foot - 38
        col = body
        if i in (0, w - 1):
            col = o
        elif i == 1:
            col = lit
        elif i == w - 2:
            col = shade
        b[head:foot + 1, x] = col
        b[head, x] = b[foot, x] = o
        if 0 < i < w - 1:
            b[head + 1, x] = cap
        if 3 <= i <= w - 4:
            for p0, p1 in ((6, 18), (23, 34)):
                b[head + p0:head + p1, x] = deep if i == 3 else panel
                b[head + p0, x] = deep
        if 1 <= i <= w - 2:
            b[head + 4, x] = mdark
            b[foot - 2, x] = mdark
    kx, ky = OX + 7 + w - 4, OY + 3 + w - 4 - 18
    b[ky:ky + 2, kx:kx + 2] = metal

    # open: folded back flat on the room side of the north jamb, only its edge to be seen
    d = np.zeros((80, 32), np.uint8)
    x0, x1, y0, y1 = OX + 12, OX + 16, OY - 38, OY + 2
    d[y0:y1 + 1, x0:x1 + 1] = o
    d[y0 + 1:y0 + 3, x0 + 1:x1] = cap
    d[y0 + 4:y1, x0 + 1] = lit
    d[y0 + 4:y1, x0 + 2] = body
    d[y0 + 4:y1, x0 + 3] = shade
    for y in (y0 + 7, y1 - 4):
        d[y, x0 + 1:x1] = mdark
    d[y0 + 21:y0 + 23, x0 + 2:x1] = metal
    return [a, b, d]


def hatch():
    """The trapdoor over the loft ladder: shut, half drawn back, gone."""
    a = np.zeros((12, 24), np.uint8)
    a[:, :] = at("M0")
    for k in range(4):
        x = 1 + k * 6 - (k == 3)
        a[1:11, x:x + 5] = at("H4")
        a[1:11, x] = at("H5")
        a[1, x:x + 5] = at("H6")
    a[1:11, 23] = at("M0")
    for y in (3, 8):
        a[y, 1:23] = at("H2")
        a[y, [2, 9, 14, 21]] = at("g3")
    a[5:7, 11:13] = at("g3")
    a[7, 11:13] = at("g2")
    a[5, [4, 17]] = at("H3")
    b = a.copy()
    b[:, :13] = 0
    b[:, 13] = at("M0")
    return [a, b, np.zeros_like(a)]


def load():
    out = {}
    for k in FRONT:
        for i, a in enumerate(front(k)):
            out[f"front-{k}-{i}"] = a
    for k in SIDE:
        for i, a in enumerate(side(k)):
            out[f"side-{k}-{i}"] = a
    for i, a in enumerate(hatch()):
        if i < 2:
            out[f"hatch-{i}"] = a
    return out


if __name__ == "__main__":
    pics = load()
    for n, a in pics.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    print(len(pics), "pictures")
