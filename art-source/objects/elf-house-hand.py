#!/usr/bin/env python3
"""elf-house-hand: the review fixes and hand draw round on the beach elf house (note 138, O4,
"Review and hand draw", 2026-12-19), kept as a record.

Runs the frozen shape pass (elf-house-shape-pass.py, which gives the committed PNGs byte for byte)
with three of its parts swapped, then places marks by hand from the lists below. No noise and no
random numbers in any part here: every stroke length, reed tone and mark comes from a table.

  crown    holes in the level map filled, so the wall no longer shows through as dark slits (HOLES);
           the shade side repainted as the same dune grass in shadow: a less saturated blue-green
           (sage 2, 1, 0 for the old needle 3, 2, 1), each clump's shade body combed into downward
           strokes, light at the clump top and dark below with the comb line set per column (COMB),
           dark blade tips hanging from each rim over the clump below (BLADES), dry straw tips (STRAW)
  winter   the dried thrift specks gone; a few pale seed heads on stems instead (SEEDHEADS); a snow
           ledge past the crown's right edge cut back
  shut     the screen redrawn as single reeds of uneven tone (REEDS), ragged tops under the arch
           (RAGGED), joints (JOINTS), two cord ties that bow and shade the reeds under them, the
           shell toggle on its loop
  marks    light on the ribs' edges (RIB_LIGHT), blade tips over the crown's outline (TIPS), sand
           crumbs at the foot (CRUMBS), glints on the float and the windows (GLINTS)

Run from anywhere:  python3 art-source/objects/elf-house-hand.py
The PNGs are the source; this overwrites them with the same bytes each run.
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv
sys.argv = [sys.argv[0]]
_spec = importlib.util.spec_from_file_location("elf_shape", os.path.join(HERE, "elf-house-shape-pass.py"))
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)
sys.argv = _argv

px, mb, I = sp.px, sp.mb, sp.I
W, H, CX = sp.W, sp.H, sp.CX
DCX, DBASE, DR, DCY, DHT = sp.DCX, sp.DBASE, sp.DR, sp.DCY, sp.DHT
arch_hw = sp.arch_hw

# ---- tables ------------------------------------------------------------------------------------

# the comb line: share of each shade run left light at its top, read per column (x * 5 + run top)
COMB = (0.45, 0.25, 0.6, 0.35, 0.7, 0.3, 0.5, 0.2, 0.55, 0.4, 0.65, 0.28, 0.48)
# blade tips hanging from a rim into the clump below: length per column (x % 9), 0 = none
BLADES = (1, 0, 2, 1, 0, 0, 2, 1, 0)
# light blade tips at the top of a shade run: every column where (x % 7) is in this set
LIGHT_TIP = (1, 4)
# dry straw tips on the shade side: columns; each sits on the top of the topmost shade run
STRAW = (64, 71, 77, 83, 88, 93, 97, 101)
# winter: dry seed heads (x, y) on the lit side, a pale head on a short stem
SEEDHEADS = ((22, 58), (33, 44), (46, 34), (15, 70))

# the shut screen: one tone per reed from the left jamb (21 reeds); 'w' a dark reed, 't' a straw one
REEDS = ("4", "5", "3", "4", "6", "4", "w", "5", "4", "3", "5", "t", "4", "3", "5", "4", "w", "5", "3", "4", "4")
RAGGED = (1, 0, 2, 1, 0, 1, 3, 0, 1, 2, 0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 1)   # rows short of the arch
JOINTS = (3, 7, 1, 5, 9, 2, 6, 0, 4, 8, 3, 6, 1, 7, 2, 5, 9, 0, 4, 8, 2)   # joint row below the spring

# marks: rib light catches (rib offset, row), blade tips over the outline (column), sand crumbs,
# glints on the float and window panes
RIB_LIGHT = ((-37, 84), (-37, 101), (-24, 88), (-24, 109), (-12, 95), (12, 86), (24, 99), (37, 92))
TIPS = (27, 47, 59, 70, 90, 103)
CRUMBS = (((3, 114), "cream", 3), ((9, 112), "cream", 2), ((14, 113), "cream", 3), ((100, 112), "cream", 2),
          ((106, 114), "cream", 2), ((40, 124), "cream", 2), ((66, 125), "cream", 2), ((92, 123), "cream", 2),
          ((18, 126), "cream", 2), ((48, 122), "cream", 3))
GLINTS = (((7, 97), "limewash", 6), ((25, 95), "glass", 3), ((81, 95), "glass", 3))


# ---- the crown ---------------------------------------------------------------------------------

def fill_holes(L):
    """Pixels outside the level map that the outside cannot reach take a neighbour's level."""
    out = L < 0
    seen = np.zeros_like(out)
    stack = [(y, x) for y in range(H) for x in (0, W - 1) if out[y, x]]
    stack += [(y, x) for x in range(W) for y in (0, H - 1) if out[y, x]]
    while stack:
        y, x = stack.pop()
        if seen[y, x]:
            continue
        seen[y, x] = True
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and out[yy, xx] and not seen[yy, xx]:
                stack.append((yy, xx))
    holes = out & ~seen
    for y, x in zip(*np.nonzero(holes)):
        L[y, x] = 2  # the shade body; the comb then treats it as any other clump
    return int(holes.sum())


def blades(L):
    """Dark blade tips hanging from each rim (level 0 or 1) into the shade body below."""
    out = L.copy()
    for x in range(W):
        n = BLADES[x % 9]
        if not n:
            continue
        for y in range(H - 1):
            if 0 <= L[y, x] <= 1 and L[y + 1, x] == 2:
                for j in range(1, n + 1):
                    if y + j < H and L[y + j, x] == 2:
                        out[y + j, x] = 1
    return out


_orig_comb = sp.comb


def comb_and_fill(L, seed_):
    L = _orig_comb(L, seed_)
    HOLES.append(fill_holes(L))
    return blades(L)


HOLES = []

SUMMER = {7: ("silver", 5), 6: ("silver", 4), 5: ("silver", 3), 4: ("sage", 3), 3: ("sage", 2),
          1: ("sage", 1), 0: ("sage", 0)}
WINTER = sp.WINTER


def paint_crown(c, L, winter, seed_):
    """The frozen pass's colours on the lit side; the shade body (level 2) combed by table."""
    sp_rng = np.random.default_rng(seed_)  # the frozen pass's straw tips on lit tops, same draws
    pal = WINTER if winter else SUMMER
    light, dark = (("needle", 2), ("needle", 1)) if winter else (("sage", 2), ("sage", 1))
    for y, x in zip(*np.nonzero(L >= 0)):
        s = int(L[y, x])
        if s == 6 and not winter and sp_rng.random() < 0.07:
            c.put(x, y, *(("thatch", 5) if sp_rng.random() < 0.5 else ("cream", 3)))
            continue
        if s != 2:
            c.put(x, y, *pal[s])
    for x in range(W):
        y = 0
        while y < H:
            if L[y, x] != 2:
                y += 1
                continue
            y0 = y
            while y < H and L[y, x] == 2:
                y += 1
            run = y - y0
            t = max(1, int(round(run * COMB[(x * 5 + y0) % len(COMB)])))
            for yy in range(y0, y):
                c.put(x, yy, *(light if yy - y0 < t else dark))
            if not winter and x % 7 in LIGHT_TIP and run >= 3:
                c.put(x, y0, "sage", 3)
    if not winter:
        for x in STRAW:
            ys = np.nonzero(L[:, x] == 2)[0]
            if len(ys):
                c.put(x, int(ys[0]), "thatch", 5)


_orig_thrift = sp.thrift


def thrift(c, winter, clusters, seed_):
    if not winter:
        _orig_thrift(c, winter, clusters, seed_)


sp.comb, sp.paint_crown, sp.thrift = comb_and_fill, paint_crown, thrift


# ---- marks -------------------------------------------------------------------------------------

def opaque(a, x, y):
    return 0 <= x < W and 0 <= y < H and a[y, x] != 0


def marks(a, winter):
    put = lambda x, y, r, s: a.__setitem__((y, x), I[(r, s)])  # noqa: E731
    if not winter:  # the frozen pass's tufts in leaf green: the crown's own grey-green instead
        for y, x in zip(*np.nonzero(a[:80] != 0)):
            if px.RAMP_OF[a[y, x]] == "needle" and px.STEP_OF[a[y, x]] >= 3:
                put(x, y, "sage", 4 if px.STEP_OF[a[y, x]] >= 5 else 3)
    for o, y in RIB_LIGHT:
        rx = int(round(sp.rib_x(o, y)))
        put(rx - 2 if o < 0 else rx - 1, y, "silver", 5)
    for x in TIPS:  # a blade tip over the outline: the outline moves up one, the crown fills under
        ys = np.nonzero(a[:, x])[0]
        if not len(ys):
            continue
        y0 = int(ys[0])
        if px.RAMP_OF[a[y0 + 1, x]] in ("lawn", "shoal"):
            continue  # under snow
        a[y0 - 1, x] = a[y0, x]
        a[y0, x] = a[y0 + 1, x]
    for (x, y), r, s in CRUMBS:
        if winter:
            r, s = "lawn", 5 if s == 2 else 6
        if r == "lawn" or not opaque(a, x, y) or px.RAMP_OF[a[y, x]] == "cream":
            put(x, y, r, s)
    for (x, y), r, s in GLINTS:
        put(x, y, r, s)
    if winter:
        for y in range(50, 57):  # a ledge of snow ran past the crown's right edge: cut back, outlined
            for x in range(107, W):
                if a[y, x] and px.RAMP_OF[a[y, x]] == "lawn":
                    a[y, x] = 0
        for y in range(51, 54):
            if px.RAMP_OF[a[y, 106]] == "lawn":
                put(107, y, "lawn", 0)
        for x, y in SEEDHEADS:
            put(x, y, "limewash", 5)
            put(x + 1, y, "wool", 4)
            put(x, y + 1, "wool", 3)


def build(winter):
    a = sp.build(winter)
    marks(a, winter)
    return a


# ---- the shut screen ---------------------------------------------------------------------------

def overlay_shut():
    """Single reeds of uneven tone across the arch, ragged at the top, two bowed cord ties."""
    c = mb.C(W, H, 5)
    x0 = DCX - DR
    tone = {}
    for i, k in enumerate(REEDS):
        x = x0 + i
        if k == "w":
            st = ("wool", 4)
        elif k == "t":
            st = ("wool", 5)
        else:
            st = ("limewash", int(k))
        if x > DCX + 3 and st[0] == "limewash":
            st = ("limewash", max(3, st[1] - 1))
        tone[x] = st
    ties = []
    for ty in (DCY - 4, DCY + 9):
        ties.append({x: ty + (1 if abs(x - DCX) <= 5 else 0) for x in tone})
    for x, st in tone.items():
        i = x - x0
        top = None
        for y in range(DCY - DHT, DBASE + 1):
            hw = arch_hw(y)
            if hw < 0 or abs(x - DCX) > hw:
                continue
            if top is None:
                top = y + RAGGED[i]
            if y < top:
                continue
            s = st
            if abs(x - DCX) >= hw - 0.5:
                s = ("wool", 3)  # the jamb's shadow on the outer reeds
            elif y == top and s[0] == "limewash":
                s = ("limewash", min(6, s[1] + 1))  # the cut end catches the light
            elif y == DCY - 6 + JOINTS[i] or y == DCY + 3 + JOINTS[i] or y == DBASE:
                s = (s[0], max(2, s[1] - 1))
            if any(y == t[x] + 1 for t in ties):
                s = (s[0], max(2, s[1] - 1))  # the cord's shadow on the reed below it
            c.put(x, y, *s)
    for t in ties:
        for x, y in t.items():
            if abs(x - DCX) <= arch_hw(y):
                c.put(x, y, *(("thatch", 3) if (x + y) % 2 else ("thatch", 1)))
        xl, xr = min(t), max(t)
        c.put(xl + 1, t[xl] - 1, "thatch", 2)  # the cord wraps the outer reeds
        c.put(xr - 1, t[xr] - 1, "thatch", 2)
    tx, ty = DCX + 6, DCY + 2  # the shell toggle on a loop of cord
    c.put(tx, ty - 2, "thatch", 1)
    c.put(tx, ty - 1, "thatch", 3)
    c.put(tx, ty, "limewash", 6)
    c.put(tx + 1, ty, "blossom", 1)
    c.put(tx, ty + 1, "blossom", 1)
    c.put(tx + 1, ty + 1, "blossom", 0)
    return c.a.copy()


if __name__ == "__main__":
    out = {"beach-elf-house": build(False), "beach-elf-house-winter": build(True),
           "beach-elf-house-door-shut": overlay_shut(), "beach-elf-house-door-open": sp.overlay_open(),
           "beach-elf-house-props": sp.props()}
    for n, a in out.items():
        px.write_indexed(a, os.path.join(HERE, n + ".png"))
    print(f"wrote {', '.join(out)} (hand round; crown holes filled: {HOLES})")
