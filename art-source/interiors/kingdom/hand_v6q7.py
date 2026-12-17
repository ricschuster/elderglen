"""V6q7 (note 136, V6): the hand draw round on the Long Table pieces of the T plan hall key frame. Run once (the PNGs
are the source afterwards; `seed_long_table.py` stays FROZEN). Every procedural texture of the V6q2 pieces is replaced by
marks placed one by one from the explicit lists below (strokes `(x, y0, y1)`, pixels `(x, y, op)`, row strings): the cloth's
gold threads, the drape folds and gold hem, the oak grain, bench plank grain, knots and seat wear, the stool's weave and leg
grain, the stall mat's rush weave and the hall runner's pattern threads. Fill colours and outlines stay (from `hand_v6q2`).
Writes `long-table-l/-r/-m/-m2/-m3/-ml/-ml2/-mc/-mc2`, `long-bench-*` (m also `-m2`), `long-bench-n-*`, `long-stool`,
`mat-stall` and `runner-v7` (the runner body; `runner-v` stays as V6n2 left it).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6n2 as n2  # noqa: E402
import hand_v6q2 as q2  # noqa: E402

px, Sd, Au, Rd, Cm, O, O1, K, load, save = n2.px, n2.Sd, n2.Au, q2.Rd, q2.Cm, n2.O, n2.O1, n2.K, n2.load, n2.save
SH = (K(1), K(2))
COUNT = {}


def count(n, k=1):
    COUNT[n] = COUNT.get(n, 0) + k


def op(v, c):
    """c: d darker, u lighter, D two darker, U two lighter."""
    f = {"d": n2.dn, "u": n2.up}
    if c in "dD":
        v = n2.dn(v)
        return n2.dn(v) if c == "D" else v
    v = n2.up(v)
    return n2.up(v) if c == "U" else v


def pts(a, lst, name):
    for x, y, c in lst:
        if a[y, x]:
            a[y, x] = op(a[y, x], c) if isinstance(c, str) else c
            count(name)


def strokes(a, lst, c, name, x_min=2):
    for x, y0, y1 in lst:
        if x < x_min:
            continue
        for y in range(y0, y1 + 1):
            a[y, x] = op(a[y, x], c)
        count(name, y1 - y0 + 1)


# ---- the table: four mark sets, A to D, each written out ------------------------------------------------------------
# grain: dashes (x0, x1, y, op) on the oak border rows 4 and 5, nicks on the lit edge row 3, one knot
# thread: (x, y, 'G' bright or 'g' dull) gold stitches on the cloth rows 9 to 12
# hi / sh: lit and shaded fold strokes (x, y0, y1) on the drape rows 17 to 23
# hem: columns where the cloth hangs one row longer, bright (Au3) hem pixels; shadow: ground specks rows 26 to 28
SETS = {
    "A": dict(
        grain=[(4, 8, 4, "u"), (13, 17, 5, "d"), (21, 24, 4, "d"), (26, 30, 5, "u"), (7, 9, 5, "d")],
        nicks=[(6, 3, "d"), (15, 3, "d"), (16, 3, "d"), (27, 3, "d")], knot=(10, 4),
        thread=[(3, 10, "G"), (4, 11, "g"), (8, 10, "g"), (9, 11, "G"), (14, 10, "G"), (15, 11, "g"), (19, 11, "g"),
                (20, 10, "G"), (25, 10, "g"), (26, 11, "G"), (29, 10, "G")],
        hi=[(4, 17, 21), (9, 17, 22), (10, 17, 19), (15, 18, 23), (21, 17, 20), (26, 17, 22), (27, 18, 21)],
        sh=[(6, 18, 23), (7, 20, 23), (12, 17, 23), (13, 19, 22), (18, 17, 21), (19, 19, 23), (23, 17, 23), (29, 17, 22)],
        hem=[(3, 7), (10, 13), (15, 19), (22, 27), (29, 30)], hemlit=[4, 6, 11, 16, 17, 24, 26, 29],
        shadow=[(4, 26), (9, 26), (13, 26), (21, 26), (28, 26), (6, 27), (17, 27), (25, 27), (11, 28), (30, 28)]),
    "B": dict(
        grain=[(3, 6, 5, "d"), (9, 14, 4, "u"), (16, 18, 5, "u"), (22, 29, 4, "d"), (24, 27, 5, "d")],
        nicks=[(8, 3, "d"), (20, 3, "d"), (21, 3, "d"), (28, 3, "d")], knot=(19, 5),
        thread=[(4, 11, "G"), (5, 10, "g"), (10, 10, "G"), (11, 11, "g"), (12, 10, "g"), (17, 11, "G"), (22, 10, "g"),
                (23, 11, "G"), (27, 11, "g"), (28, 10, "G")],
        hi=[(3, 18, 22), (5, 17, 23), (11, 18, 22), (17, 17, 21), (18, 18, 20), (24, 17, 23), (30, 17, 21)],
        sh=[(4, 19, 23), (8, 17, 22), (9, 20, 23), (14, 17, 23), (20, 18, 23), (21, 17, 19), (26, 17, 22), (27, 19, 23)],
        hem=[(4, 6), (8, 14), (17, 20), (24, 28)], hemlit=[5, 9, 12, 18, 25, 27],
        shadow=[(5, 26), (11, 26), (16, 26), (24, 26), (3, 27), (14, 27), (22, 27), (29, 27), (8, 28), (19, 28), (26, 28)]),
    "C": dict(
        grain=[(5, 7, 4, "d"), (11, 19, 5, "d"), (14, 16, 4, "u"), (23, 26, 4, "u"), (27, 30, 5, "d")],
        nicks=[(4, 3, "d"), (12, 3, "d"), (24, 3, "d"), (25, 3, "d"), (30, 3, "d")], knot=(8, 5),
        thread=[(3, 11, "g"), (6, 10, "G"), (7, 11, "G"), (13, 10, "g"), (16, 11, "G"), (17, 10, "g"), (21, 11, "G"),
                (24, 10, "G"), (25, 11, "g"), (30, 11, "G")],
        hi=[(5, 17, 20), (6, 18, 22), (12, 17, 23), (16, 17, 19), (19, 18, 22), (25, 17, 22), (28, 17, 20), (29, 19, 23)],
        sh=[(3, 17, 21), (8, 18, 23), (14, 19, 23), (15, 17, 21), (22, 17, 22), (23, 20, 23), (27, 18, 23)],
        hem=[(3, 5), (9, 13), (16, 22), (26, 29)], hemlit=[3, 10, 13, 17, 21, 27],
        shadow=[(7, 26), (14, 26), (19, 26), (26, 26), (4, 27), (12, 27), (24, 27), (30, 27), (9, 28), (20, 28), (27, 28)]),
    "D": dict(
        grain=[(3, 5, 5, "u"), (8, 12, 4, "d"), (15, 21, 5, "d"), (19, 22, 4, "u"), (25, 29, 5, "u")],
        nicks=[(5, 3, "d"), (11, 3, "d"), (18, 3, "d"), (22, 3, "d"), (29, 3, "d")], knot=(23, 5),
        thread=[(4, 10, "g"), (5, 11, "G"), (9, 11, "G"), (13, 10, "G"), (14, 11, "g"), (18, 10, "g"), (19, 11, "G"),
                (24, 10, "G"), (28, 11, "g"), (29, 10, "G"), (30, 11, "G")],
        hi=[(4, 17, 22), (7, 18, 21), (13, 17, 22), (14, 17, 19), (20, 17, 23), (22, 18, 21), (27, 17, 21), (28, 18, 23)],
        sh=[(5, 18, 23), (10, 17, 23), (11, 20, 23), (16, 18, 22), (17, 17, 20), (24, 19, 23), (25, 17, 22), (30, 17, 21)],
        hem=[(5, 9), (12, 15), (20, 24), (27, 30)], hemlit=[6, 8, 13, 21, 23, 28],
        shadow=[(8, 26), (12, 26), (23, 26), (29, 26), (3, 27), (15, 27), (20, 27), (27, 27), (6, 28), (17, 28), (25, 28)]),
}
GRAINC = {"d": "d", "u": "u"}


def table(kind, s):
    a = q2.table(kind)
    S = SETS[s]
    x_min = 2 if kind == "l" else 0
    # 1. undo the procedural marks, then place the hand ones
    for x in (5, 19):
        if a[5, x] == Sd(2):
            a[5, x] = Sd(3)
    if a[4, 11] == Sd(2):
        a[4, 11] = Sd(3)
    for x in range(1, 32, 4):  # undo the old stitch rows (the only loop here: it removes, it does not place)
        if a[10, x] == Au(3):
            a[10, x] = Rd(3)
        if x + 1 < 32 and a[11, x + 1] == Au(2):
            a[11, x + 1] = Rd(3)
    for x0, x1, y, c in S["grain"]:
        for x in range(x0, x1 + 1):
            if x >= x_min:
                a[y, x] = op(a[y, x], c)
        count("table grain", x1 - x0 + 1)
    pts(a, [(x, y, c) for x, y, c in S["nicks"] if x >= x_min], "table grain")
    kx, ky = S["knot"]
    a[ky, kx], a[ky, kx + 1] = Sd(1), Sd(2)
    count("table grain", 2)
    for x, y, c in S["thread"]:
        if x >= x_min and a[y, x] == Rd(3):
            a[y, x] = Au(3) if c == "G" else Au(2)
            count("table thread")
    # 2. the drape, rows 17 to 24, columns from x_min: base fill, then listed folds and hem
    long_cols = set()
    for x0, x1 in S["hem"]:
        long_cols.update(range(x0, x1 + 1))
    for x in range(x_min, 32):
        end = 24 if x in long_cols else 23
        for y in range(17, 24):
            a[y, x] = Rd(3) if y < 21 else Rd(2)
        for y in range(end, 25):
            a[y, x] = 0
        a[end, x] = Au(2)
        for y in range(end + 1, 26):
            if y == 25 and a[y, x] not in (0, O1):
                continue  # the trestle's top stays
            a[y, x] = O1
        count("table hem")
    for x in S["hemlit"]:
        if x >= x_min:
            a[24 if x in long_cols else 23, x] = Au(3)
    strokes(a, S["hi"], "u", "table drape", x_min)
    strokes(a, S["sh"], "d", "table drape", x_min)
    # 3. the ground shadow specks rows 26 to 28 (legs stay)
    for x in range(32):
        for y in (26, 27, 28):
            if a[y, x] in SH:
                a[y, x] = 0
    for x, y in S["shadow"]:
        if a[y, x] == 0:
            a[y, x] = K(2)
            count("table shadow")
    if kind == "mc":  # the candle's shadow on the cloth keeps its place
        pass
    return a


# ---- the benches ----------------------------------------------------------------------------------------------------
# grain strokes (x0, x1, dy, op) on the seat rows (dy 0..2 under the seat top), nicks on the nosing and the front edge,
# joints on the face, wear on the seat edge, shadow specks under the seat
BENCH = {
    "l": dict(grain=[(3, 7, 0, "d"), (9, 14, 1, "u"), (4, 6, 2, "d")], knots=[(11, 0)], nose=[(5, "d"), (12, "d")],
              edge=[(7, "d"), (8, "d"), (13, "d")], face=[(6, 0, "d"), (7, 1, "d"), (11, 0, "D")], shadow=[(8, 0), (12, 0), (14, 1)]),
    "m": dict(grain=[(1, 5, 0, "u"), (8, 13, 1, "d"), (3, 4, 2, "d"), (11, 14, 2, "u")], knots=[(6, 1)],
              nose=[(2, "d"), (9, "d"), (10, "d")], edge=[(4, "d"), (12, "d")], face=[(5, 0, "d"), (6, 0, "d"), (13, 1, "d")],
              shadow=[(1, 0), (5, 1), (10, 0), (14, 0), (7, 1)]),
    "m2": dict(grain=[(0, 3, 1, "d"), (6, 9, 0, "d"), (11, 15, 1, "u"), (7, 10, 2, "u")], knots=[(13, 2)],
               nose=[(4, "d"), (13, "d")], edge=[(1, "d"), (7, "d"), (8, "d")], face=[(3, 1, "d"), (9, 0, "D"), (10, 0, "d")],
               shadow=[(3, 0), (8, 1), (12, 0), (15, 1)]),
    "ml": dict(grain=[(1, 4, 1, "d"), (8, 12, 0, "u"), (11, 15, 2, "d"), (2, 3, 2, "u")], knots=[(13, 1)],
               nose=[(3, "d"), (11, "d")], edge=[(5, "d"), (14, "d")], face=[(2, 0, "d"), (12, 1, "d")],
               shadow=[(1, 0), (4, 1), (13, 0), (15, 0)]),
}
BLEG = {"l": (2, [(3, 1, "d"), (3, 2, "u")]), "ml": (6, [(7, 2, "d"), (7, 3, "u")])}


def bench(kind, north=False, var=None):
    v = var or kind
    a = q2.bench(kind if kind != "m2" else "m", north)
    r = 1 if north else 0
    T = BENCH[v]
    top = Sd(2) if north else Sd(3)
    for x in (4, 12):  # undo the two old specks
        a[6 + r, x] = Sd(1) if north else Sd(2)
        a[6 + r, x] = top
    for x in range(16):  # undo the old dithered shadow
        for y in (12 + r, 13 + r):
            if a[y, x] in SH:
                a[y, x] = 0
    x_min = 1 if kind == "l" else 0
    for x0, x1, dy, c in T["grain"]:
        for x in range(max(x0, x_min), x1 + 1):
            a[5 + r + dy, x] = op(a[5 + r + dy, x], c)
        count("bench grain", x1 - x0 + 1)
    for x, dy in T["knots"]:
        if x >= x_min:
            a[5 + r + dy, x] = n2.dn(n2.dn(top))
            a[5 + r + dy, x + 1] = n2.dn(top)
            count("bench knot", 2)
    pts(a, [(x, 4 + r, c) for x, c in T["nose"] if x >= x_min], "bench wear")
    pts(a, [(x, 8 + r, c) for x, c in T["edge"] if x >= x_min], "bench wear")
    pts(a, [(x, 9 + r + dy, c) for x, dy, c in T["face"] if x >= x_min], "bench face")
    for x, dy in T["shadow"]:
        if a[12 + r + dy, x] == 0:
            a[12 + r + dy, x] = K(2)
            count("bench shadow")
    if kind in BLEG:
        pts(a, [(x, 12 + r + dy - 1, c) for x, dy, c in BLEG[kind][1]], "bench leg")
    return a


# ---- the stool ------------------------------------------------------------------------------------------------------
def stool():
    a = q2.stool()
    pad = [(6, 4, "d"), (4, 5, "d"), (9, 5, "d"), (11, 5, "u"), (5, 6, "d"), (10, 6, "u"), (3, 7, "d"), (6, 7, "d"), (9, 7, "d"),
           (11, 7, "d"), (7, 8, "d"), (9, 8, "u"), (5, 4, "d"), (8, 6, "u"), (12, 6, "d"), (4, 7, "u")]
    pts(a, pad, "stool weave")
    pts(a, [(5, 12, "D"), (4, 13, "u"), (8, 13, "D"), (7, 12, "u"), (11, 12, "D"), (10, 14, "u"), (5, 14, "d"), (8, 11, "d")], "stool leg")
    return a


# ---- the stall mat: interior rows 2 to 15, columns 2 to 41 as row strings (. = T4 body, d = T3, l = T5, g = lawn) ----------
MAT = {
    2: ["..dd....l.", ".dd...ddd.", "....l..dd.", "d...dd..l."],
    3: [".l..dd...d", "d..l....dd", "..dd..l...", "dd...l..d."],
    4: ["l.gg.l.gg.", "l..gg.l.gg", "..l.gg.l.g", "g.l..gg.l."],
    5: [".gg.l..gg.", "l.gg..l.gg", "g.l.gg..l.", ".gg.l.gg.l"],
    6: ["d..dd..l..", ".dd...dd.l", "l..dd.....", "dd..l..dd."],
    7: [".l..dd..dd", "..dd.l....", "dd...dd.l.", "..l.dd..d."],
    8: ["l...c..l..", "..c.....l.", "l...c.l...", "..l...c..l"],
    9: ["..l.c.....", "c...l..c.l", "....l.c...", "l.c...l..."],
    10: ["dd..l..dd.", "..l.dd...d", "d..dd..l..", "..l..dd.dd"],
    11: ["..dd.l..d.", "dd...l.dd.", "..l.dd....", "d.dd..l.d."],
    12: ["g.l.gg..l.", "gg.l..gg.l", ".l.gg.l.gg", "gg..l.gg.l"],
    13: [".l.gg.l.gg", "l.gg..l.gg", "gg.l.gg..l", ".gg.l..gg."],
    14: ["..d..dd.l.", "dd.l...dd.", "l.dd..d..l", ".dd..l.dd."],
    15: ["dd.l.dd...", "..dd.l..dd", "l..dd..l..", "dd.l..dd.l"],
}
MATBASE = {2: "c", 3: "c", 4: "d", 5: "d", 6: "c", 7: "c", 8: "d", 9: "d", 10: "c", 11: "c", 12: "d", 13: "d", 14: "c", 15: "c"}


def mat_stall():
    a = load("mat-stall")  # the V6q2 rim and corners stay; the interior is redrawn from the rows below
    thatch = {c: px.INDEX_OF[("thatch", s)] for c, s in (("d", 3), ("c", 4), ("l", 5))}
    lawn = px.INDEX_OF[("lawn", 3)]
    for y, groups in MAT.items():
        row = "".join(groups)
        assert len(row) == 40, (y, len(row))
        base = thatch["c"] if MATBASE[y] == "c" else thatch["l"]
        for i, ch in enumerate(row):
            x = 2 + i
            if not a[y, x]:
                continue
            v = base
            if ch == "d":
                v = thatch["d"]
            elif ch == "l" and MATBASE[y] == "c":
                v = thatch["l"]
            elif ch == "g":
                v = lawn
            elif ch == "c" and MATBASE[y] == "d":
                v = thatch["c"]
            elif ch == "l" and MATBASE[y] == "d":
                v = thatch["l"]
            if v != a[y, x]:
                pass
            a[y, x] = v
            if ch != ".":
                count("mat weave")
    return a


# ---- the runner body (cols 7 to 24, rows 4 to 90 of the 96 px strip): lozenges, thread runs, single ticks -----------------
LOZ = [(11, 9), (20, 19), (13, 30), (18, 41), (10, 52), (21, 62), (15, 72), (19, 84), (12, 88)]
RUNS = [(9, 14, 25), (22, 26, 37), (12, 40, 47), (20, 46, 58), (9, 62, 71), (22, 70, 81), (16, 76, 86), (13, 6, 8), (18, 52, 59)]
TICKS = [(8, 4, "s"), (17, 13, "s"), (23, 22, "s"), (10, 34, "s"), (22, 45, "s"), (14, 56, "s"), (8, 66, "s"), (20, 78, "s"),
         (11, 82, "s"), (16, 24, "c"), (9, 44, "c"), (21, 69, "c"), (14, 90, "c")]


def runner():
    a = px.read_indexed(os.path.join(HERE, "runner-v.png")).copy()
    c1, c2 = px.INDEX_OF[("cloth", 1)], px.INDEX_OF[("cloth", 2)]
    cream, sage = px.INDEX_OF[("cream", 2)], px.INDEX_OF[("sage", 3)]
    for y in range(2, 94):  # the body fill: one flat colour, the checker is gone
        for x in range(7, 25):
            a[y, x] = c2
    for cx, cy in LOZ:
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            a[cy + dy, cx + dx] = c1
        a[cy, cx] = cream
        count("runner lozenge", 5)
    for x, y0, y1 in RUNS:
        for y in range(y0, y1 + 1):
            if a[y, x] == c2:
                a[y, x] = c1
        count("runner thread", y1 - y0 + 1)
    for x, y, k in TICKS:
        a[y, x] = sage if k == "s" else cream
        count("runner tick")
    return a


def main():
    t = {}
    t["long-table-l"] = table("l", "D")
    t["long-table-r"] = table("l", "D")[:, ::-1].copy()
    t["long-table-m"] = table("m", "A")
    t["long-table-m2"] = table("m", "B")
    t["long-table-m3"] = table("m", "C")
    t["long-table-ml"] = table("ml", "B")
    t["long-table-ml2"] = table("ml", "C")
    t["long-table-mc"] = table("mc", "D")
    t["long-table-mc2"] = table("mc", "A")
    for k in ("l", "m", "ml"):
        t["long-bench-" + k] = bench(k)
        t["long-bench-n-" + k] = bench(k, True)
    t["long-bench-m2"] = bench("m", False, "m2")
    t["long-bench-n-m2"] = bench("m", True, "m2")
    t["long-bench-r"] = bench("l")[:, ::-1].copy()
    t["long-bench-n-r"] = bench("l", True)[:, ::-1].copy()
    t["long-stool"] = stool()
    t["mat-stall"] = mat_stall()
    t["runner-v7"] = runner()
    for n, a in t.items():
        save(n, a)
    print("V6q7 saved:", ", ".join(t))
    print("marks:", COUNT, "total", sum(COUNT.values()))


if __name__ == "__main__":
    main()
