#!/usr/bin/env python3
"""barn-big-seed: the big barn (note 137, F2Ba), the second barn tier, grown from the base barn.

Proposal 2: "the big barn a loft door and hoist"; it steps up as the big coop did (F2a). Starts
from the four base barn pictures as committed at `REV` (read with `git show`, so a rerun gives
the same result) and writes objects/barn-big.png, barn-big-winter.png (gate closed),
barn-big-open.png and barn-big-open-winter.png (gate open). Same size 112 by 128, anchor
(56, 127), footprint, people door (door tile (1, 3)), animal gate, window, hat peg and plinth:
every row from the wall plate down (80 to 127) is the base barn's own, closed and open.

  1. Roof: weathered oak shingle (the big coop's material: warm oak in bark 4 to 6, silver in
     timber 3 and 4, a few newer browner shingles in siding) in place of the thatch, on the base
     barn's silhouette (the long hip and the cross gable kept). The front plane's courses run
     along the eave (rows, 4 each: butt, two face rows, the butt shadow), the joints staggered
     course by course; the hips and the cross gable's planes have their courses running back
     (columns), the left faces lit, the right in shade. An oak ridge capping, oak hip cappings
     along both arrises, a short capping back from the cross gable's apex, a valley line where
     the cross gable meets the front plane, a thin shingle eave over a dark fascia.
  2. Cross gable: a thin shingle verge over a scalloped oak bargeboard (three rows) with drops
     every 4 px, a carved finial on the apex. The round vent gives way to a boarded loft door
     (frame, three planks, a ledge, strap hinges, a lit sill) under a hoist beam projecting
     from the apex (top face, end grain), a pulley under its end, the rope down to a hook and a
     tied off end. Two short struts from the tie beam into the gable's corners (more joinery).
  3. Winter: the base winter below the plate; snow as shape on the front plane, the hips and
     the cross gable's planes down to a ragged lower edge with the eave courses showing under
     it, a lip on the verge, caps on the ridge capping, the finial, the hoist beam, the loft
     sill and the tie beam. The shingle colour is the same all year.
  4. Open: the base barn's open gate (rows 82 to 127 of barn-open.png) under the new roof.

Structure pass only (F2Ba); a shape pass, a review and a hand round follow. No dither, noise or
generated streaks: per shingle choices only. Numbers in objects/barn-big-spec.json.
Run from art-source/:  python3 objects/barn-big-seed.py   (refuses to overwrite once FROZEN)
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = False
REV = "2b16b8c9"     # the commit holding the base barn pictures (F2bg) this seed grows from
W, H = 112, 128
NAMES = ("barn-big.png", "barn-big-winter.png", "barn-big-open.png", "barn-big-open-winter.png")
if FROZEN and "--force" not in sys.argv:
    for _n in NAMES:
        if os.path.exists(os.path.join(HERE, _n)):
            sys.exit(f"{_n} exists; it is the source now (use --force to reseed)")


def committed(name):
    raw = subprocess.run(["git", "show", f"{REV}:art-source/objects/{name}"], cwd=HERE,
                         check=True, capture_output=True).stdout
    path = os.path.join(HERE, "..", "build", f"f2Ba-src-{name}")
    with open(path, "wb") as fh:
        fh.write(raw)
    return px.read_indexed(path)


def c(ramp, s):
    return px.INDEX_OF[(ramp, s)]


def rs(img, x, y):
    i = img[y, x]
    return (px.RAMP_OF[i], px.STEP_OF[i]) if i else (None, -1)


def h2(a, b, salt):
    n = (a * 374761393 + b * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


# ---------------------------------------------------------------- geometry
PLATE = 80                 # rows from here down are the base barn's own
RIDGE = (8, 12)            # the ridge capping's rows (outline row 8 to the shadow row 12)
EAVE = 77                  # the front plane's lowest butt row; 78 fascia, 79 its underside
ARRIS = ((25, 12), (7, 77))   # the left arris from the ridge end to the eave corner
GC = 55.5                  # the cross gable's centre (apex columns 55 and 56)
GD = 14                    # how far the cross gable's planes run back above the verge
VERGE = 3                  # the shingle verge's rows above the bargeboard
BOARD = 3                  # the bargeboard's rows
LOFT = (50, 58, 62, 73)    # the loft door: x0, y0 (head), x1, y1 (sill), frame included
BEAM = (53, 49, 58, 57)    # the hoist beam: x0, y0 (at the gable), x1, y1 (end grain's foot)
PULLEY = (55, 58)          # the pulley's top left
ROPE_X, HOOK_Y = 57, 73    # the load rope and the hook's foot row
TAIL_X, TAIL_Y = 54, 64    # the tied off end
STRUTS = (((40, 75), 1), ((71, 75), -1))   # the gable struts: foot (x, y), direction


def arris_l(y):
    (x0, y0), (x1, y1) = ARRIS
    return x0 + (x1 - x0) * (y - y0) / (y1 - y0)


# ---------------------------------------------------------------- 1, 2: summer
def build(base):
    img = base.copy()
    roof = np.zeros((H, W), bool)
    for y in range(PLATE):
        for x in range(W):
            if img[y, x] and px.RAMP_OF[img[y, x]] in ("thatch", "bark"):
                roof[y, x] = True
    # the rake: the first row under the old verge, per column of the cross gable
    yb = {}
    for x in range(35, 78):
        yb[x] = next(y for y in range(30, PLATE + 1) if not roof[y, x])
    for k in range(1, 5):                                   # the verge's ends over the eave
        yb[35 - k] = min(PLATE, yb[35] + round(1.5 * k))
        yb[77 + k] = min(PLATE, yb[77] + round(1.5 * k))
    old_rake = dict(yb)

    left_out = {y: next((x for x in range(W) if roof[y, x]), None) for y in range(PLATE)}
    bottom = {x: max((y for y in range(PLATE) if roof[y, x]), default=None) for x in range(W)}

    # widths of the front plane's shingles, course by course (hand weighted choices)
    widths = (4, 5, 5, 6, 4, 3, 5)

    def joints(k):
        xs, x = set(), -int(7 * h2(k, 1, 7))
        i = 0
        while x < W:
            xs.add(x)
            x += widths[int(len(widths) * h2(k, i, 11))]
            i += 1
        return xs

    JOINTS = {k: joints(k) for k in range(20)}

    def shingle_no(k, x):
        return sum(1 for j in JOINTS[k] if j <= x)

    def tone(kind, a, b, salt):
        r = h2(a, b, salt)
        if kind == "f":
            return ("silver" if r < 0.38 else "old" if r < 0.52 else
                    "newer" if r > 0.93 else "oak")
        return "silver" if r < 0.3 else ("newer" if r > 0.92 else "oak")

    # (the butt's lit end, the face): oak, silver, old (weathered brown), newer (browner)
    FRONT = {"oak": (("bark", 6), ("bark", 5)), "silver": (("timber", 4), ("timber", 3)),
             "old": (("bark", 5), ("bark", 4)), "newer": (("siding", 5), ("siding", 4))}
    LIT = {"oak": (("bark", 6), ("bark", 6)), "silver": (("timber", 4), ("timber", 4)),
           "newer": (("siding", 5), ("siding", 5))}
    SHADE = {"oak": (("bark", 5), ("bark", 4)), "silver": (("timber", 3), ("timber", 2)),
             "newer": (("siding", 4), ("siding", 3))}

    def front(x, y):
        if y > EAVE:
            return c("bark", 3) if y == EAVE + 1 else c("timber", 0)   # the fascia
        k, p = divmod(EAVE - y, 4)
        t = tone("f", k, shingle_no(k, x), 3)
        butt, face = FRONT[t]
        if p == 3:
            return c("timber", 2 if y < 45 else 1)          # the butt shadow
        if x in JOINTS[k]:
            return c("timber", 2) if p in (1, 2) else c(*face)
        if p == 0 and x - 1 in JOINTS[k]:
            return c(*butt)                                 # the lit end of the butt
        return c(*face)

    def running_back(d, y, lit, salt):
        """Courses running back (columns): d counts from the high side (arris or ridge)."""
        k, q = divmod(int(d), 4)
        span = 3 + int(3 * h2(k, 0, salt))
        off = int(7 * h2(k, 2, salt))
        n = (y + off) // span
        t = tone("b", k, n, salt)
        butt, face = (LIT if lit else SHADE)[t]
        if q == 0:
            return c("timber", 3 if lit else 1)             # the butt shadow
        if (y + off) % span == 0:
            return c("timber", 2 if lit else 1)             # a joint
        return c(*(butt if q == 3 else face))

    out = img.copy()
    for y, x in zip(*np.nonzero(roof)):
        out[y, x] = 0
    new = np.zeros((H, W), bool)

    def put(x, y, v):
        out[y, x] = v
        new[y, x] = True

    for y, x in zip(*np.nonzero(roof)):
        xa = arris_l(y)
        ra = (W - 1) - xa
        in_gable = x in yb and yb[x] - VERGE - GD <= y < yb[x]
        if in_gable:
            d = abs(x + 0.5 - GC - 0.5)
            lit = x < GC
            if y >= yb[x] - VERGE:                          # the verge
                r = y - (yb[x] - VERGE)
                put(x, y, c(*((("bark", 6), ("bark", 5), ("timber", 0)) if lit else
                              (("bark", 5), ("bark", 4), ("timber", 0)))[r]))
            else:
                put(x, y, running_back(d, y, lit, 21 if lit else 23))
        elif y <= RIDGE[1]:
            put(x, y, c("siding", (0, 5, 4, 3, 1)[y - RIDGE[0]]))
        elif x < xa - 1 or x > ra + 1:                      # the hips
            lit = x < xa
            d = (xa - x) if lit else (x - ra)
            put(x, y, running_back(d, y, lit, 31 if lit else 33))
        elif x <= xa or x >= ra:                            # the hip cappings
            put(x, y, c("siding", (5 if x < xa else 3) if x < W / 2 else (3 if x < ra + 0.5 else 1)))
        else:
            put(x, y, front(x, y))
    for x in range(W):                                      # ridge capping joints
        if x % 9 == 4 and new[RIDGE[0] + 2, x]:
            out[RIDGE[0] + 1:RIDGE[0] + 4, x] = c("siding", 2)
    for x in range(W):                                      # the valley and the eave
        if x in yb:
            top = yb[x] - VERGE - GD
            if 0 <= top - 1 and new[top - 1, x]:
                out[top, x] = c("timber", 1)
                out[top - 1, x] = c("timber", 0)
        b = bottom[x]
        if b is not None and not (x in yb and yb[x] >= b - 1):
            out[b, x] = c("timber", 0)
            if b - 1 >= 0 and new[b - 1, x]:
                out[b - 1, x] = c("bark", 3)                 # the fascia
    # the outline against the sky
    for y, x in zip(*np.nonzero(new)):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if not (0 <= xx < W and 0 <= yy < H) or out[yy, xx] == 0:
                out[y, x] = c("timber", 0)
                break

    # the gable ridge capping back from the apex, the finial
    top = yb[56] - VERGE - GD
    for y in range(top + 1, yb[56] - VERGE - 3):
        for x, s in ((54, 5), (55, 4), (56, 3), (57, 1)):
            out[y, x] = c("siding", s)
    # a small carved finial on the verge's apex (the hoist beam takes the pendant's place)
    FIN = ["5..", "52.", "530", ".0."]
    fy = yb[56] - VERGE - 3
    for dy, row in enumerate(FIN):
        for dx, ch in enumerate(row):
            if ch != ".":
                out[fy + dy, 55 + dx] = c("siding", int(ch))

    # the gable wall: the vent cleared to limewash
    for y in range(56, 72):
        for x in range(46, 67):
            if y >= old_rake[x] + 2 and rs(out, x, y)[0] in ("siding", "void", "limewash"):
                out[y, x] = c("limewash", 5)
    # the bargeboard over the old one: three rows, scalloped with drops
    for x in range(35, 78):
        lit = x < GC
        b0 = yb[x]
        for r in range(BOARD):
            out[b0 + r, x] = c("siding", ((4, 3, 2) if lit else (3, 2, 1))[r])
        for r, s in ((BOARD, 1), (BOARD + 1, 2), (BOARD + 2, 3)):     # the board's shade
            y = b0 + r
            if y < 76 and rs(out, x, y)[0] == "limewash" and rs(out, x, y)[1] > s:
                out[y, x] = c("limewash", s)
        if abs(x - 55.5) > 2 and (x - 56) % 4 == 0:        # the drops
            for r, s in ((BOARD, 2), (BOARD + 1, 1)):
                if b0 + r < 76 and rs(out, x, b0 + r)[0] == "limewash":
                    out[b0 + r, x] = c("siding", s)
    # the apex pendant: the board's two sides meet in a short drop
    out[yb[55] + BOARD, 55] = c("siding", 4)
    out[yb[56] + BOARD, 56] = c("siding", 2)

    # the loft door
    x0, y0, x1, y1 = LOFT
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y in (y0, y0 + 1):
                s = 5 if y == y0 else 3
            elif y == y1 - 1:
                s = 6
            elif y == y1:
                s = 2
            elif x in (x0, x0 + 1):
                s = 5 if x == x0 else 2
            elif x in (x1 - 1, x1):
                s = 3 if x == x1 - 1 else 1
            else:
                k = (x - x0 - 2) % 3
                s = (1, 3, 2)[k]
                if y == y0 + 2:
                    s = max(0, s - 2)                          # the head's shadow on the boards
            out[y, x] = c("siding", s)
    ly = (y0 + y1) // 2
    out[ly, x0 + 2:x1 - 1] = c("siding", 5)                    # the ledge
    out[ly + 1, x0 + 2:x1 - 1] = c("siding", 2)
    for hy in (y0 + 4, y1 - 4):                                # strap hinges
        out[hy, x0 + 2:x0 + 8] = c("stone", 1)
        out[hy - 1, x0 + 2:x0 + 7] = c("stone", 3)
    for x in range(x0, x1 + 2):                                # the sill's shadow
        if rs(out, x, y1 + 1)[0] == "limewash":
            out[y1 + 1, x] = c("limewash", 2)
    for y in range(y0 + 1, y1):
        if rs(out, x1 + 1, y)[0] == "limewash":
            out[y, x1 + 1] = c("limewash", 3)

    # the hoist beam: its top face running out of the gable, the end grain, the shadow
    bx0, by0, bx1, by1 = BEAM
    for y in range(by0, by1 + 1):
        end = y >= by1 - 2
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y == by1:
                out[y, x] = c("siding", 0)                  # the beam's outline
            elif end:
                out[y, x] = c("bark", (6, 5)[y - (by1 - 2)])   # the end grain
            else:
                out[y, x] = c("siding", (6, 5, 4, 2)[x - bx0 - 1])
    for y in range(by0 + 1, by1 + 2):
        if rs(out, bx1 + 1, y)[0] == "limewash":
            out[y, bx1 + 1] = c("limewash", 1)
    for x in range(bx0 + 1, bx1 + 2):
        if rs(out, x, by1 + 1)[0] == "limewash":
            out[by1 + 1, x] = c("limewash", 1)
    # the pulley under the beam's end, the rope down to a hook, the tied off end
    px0, py0 = PULLEY
    for dx, dy, r, s in ((0, 0, "stone", 1), (1, 0, "stone", 1), (-1, 1, "stone", 0),
                         (0, 1, "stone", 3), (1, 1, "stone", 2), (2, 1, "stone", 0),
                         (-1, 2, "stone", 0), (0, 2, "stone", 2), (1, 2, "stone", 1),
                         (2, 2, "stone", 0), (0, 3, "stone", 0), (1, 3, "stone", 0)):
        out[py0 + dy, px0 + dx] = c(r, s)
    for y in range(py0 + 4, HOOK_Y - 1):
        out[y, ROPE_X] = c("linen", 3)
        if rs(out, ROPE_X + 1, y)[0] in ("siding", "limewash"):
            out[y, ROPE_X + 1] = c("siding", 1) if rs(out, ROPE_X + 1, y)[0] == "siding" else \
                c("limewash", 3)
    for dx, dy, s in ((0, -1, 3), (0, 0, 1), (-1, 1, 1), (-2, 0, 3), (-1, 0, 0)):
        out[HOOK_Y + dy, ROPE_X + dx] = c("stone", s)
    for y in range(py0 + 4, TAIL_Y + 1):
        out[y, TAIL_X] = c("linen", 2)
    out[TAIL_Y + 1, TAIL_X] = c("linen", 3)
    out[TAIL_Y + 1, TAIL_X - 1] = c("stone", 1)                   # the cleat

    # the gable struts from the tie beam into the corners
    for (fx, fy), d in STRUTS:
        for k in range(6):
            x, y = fx + d * k, fy - k
            out[y, x] = c("siding", 4 if d > 0 else 3)
            out[y, x + d] = c("siding", 2 if d > 0 else 1)
            if rs(out, x + 1, y + 1)[0] == "limewash":
                out[y + 1, x + 1] = c("limewash", 3)
    return out, new, yb


# ---------------------------------------------------------------- 3: winter
# the snow's lower edge on the roof, an offset per column (hand list, repeats every 23)
EDGE_Y = 66
EDGE = [0, 1, 1, 2, 1, 0, -1, 0, 1, 2, 3, 2, 2, 1, 0, -1, -1, 0, 1, 1, 0, 2, 1]


def winter(summer_new, new, yb, wbase):
    out = wbase.copy()
    out[:PLATE] = summer_new[:PLATE]
    a = summer_new
    for y, x in zip(*np.nonzero(new)):
        if a[y, x] == c("timber", 0):
            if any(not (0 <= x + dx < W and 0 <= y + dy < H) or a[y + dy, x + dx] == 0
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                continue                                        # the outline stays
            if x in yb and y == yb[x] - VERGE - GD - 1:
                out[y, x] = c("lawn", 2)                        # the valley under the snow
                continue
        e = EDGE_Y + EDGE[x % len(EDGE)]
        if y <= RIDGE[1]:
            if y <= RIDGE[0] + 2:
                out[y, x] = c("lawn", 7 if y == RIDGE[0] + 1 else 6)
            continue
        in_gable = x in yb and yb[x] - VERGE - GD <= y < yb[x]
        if in_gable:
            vt = yb[x] - VERGE
            lit = x < GC
            if y < vt:
                out[y, x] = c("lawn", 6 if lit else 4)
            elif y == vt:
                out[y, x] = c("lawn", 7 if lit else 5)          # the lip on the verge
            continue
        if y > e:
            if y == e + 1:
                out[y, x] = c("timber", 1)                      # the snow's shadow
            continue
        xa = arris_l(y)
        ra = (W - 1) - xa
        if x < xa - 1:
            s = 7
        elif x > ra + 1:
            s = 4
        elif x <= xa:
            s = 7
        elif x >= ra:
            s = 2
        else:
            s = 6 if y < e - 2 else (5 if y < e else 3)
        out[y, x] = c("lawn", s)
    # gable ridge capping and finial tops, the hoist beam, the loft sill, the tie beam
    top = yb[56] - VERGE - GD
    for y in range(top + 1, yb[56] - VERGE - 3):
        out[y, 54:57] = c("lawn", 7)
        out[y, 57] = c("lawn", 4)
    out[yb[56] - VERGE - 3, 55] = c("lawn", 7)
    bx0, by0, bx1, by1 = BEAM
    for y in range(by0, by1 - 2):
        out[y, bx0 + 1:bx1 - 1] = c("lawn", 7)
        out[y, bx1 - 1] = c("lawn", 4)
    x0, y0, x1, y1 = LOFT
    out[y1 - 1, x0:x1 + 1] = c("lawn", 7)
    out[y1 - 2, x0] = out[y1 - 2, x1] = c("lawn", 6)
    for x in range(36, 77):
        if rs(out, x, 77) == ("siding", 5):
            out[77, x] = c("lawn", 7)
    for (fx, fy_), d in STRUTS:
        for k in range(1, 6):
            out[fy_ - k - 1, fx + d * k] = c("lawn", 7) if d > 0 else c("lawn", 5)
    return out


def main():
    base = {n: committed(n) for n in ("barn.png", "barn-winter.png", "barn-open.png",
                                      "barn-open-winter.png")}
    assert base["barn.png"].shape == (H, W)
    summer, new, yb = build(base["barn.png"])
    w_closed = winter(summer, new, yb, base["barn-winter.png"])
    opened = base["barn-open.png"].copy()
    opened[:PLATE] = summer[:PLATE]
    w_open = base["barn-open-winter.png"].copy()
    w_open[:PLATE] = w_closed[:PLATE]
    for img, name in zip((summer, w_closed, opened, w_open), NAMES):
        px.write_indexed(img, os.path.join(HERE, name))
    print("wrote objects/" + ", ".join(NAMES))


if __name__ == "__main__":
    main()
