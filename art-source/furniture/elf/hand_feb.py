"""FEb (note 130): the shape pass redraws for the elf furniture set.

The seed (`hand_fe.py`) is frozen; this script holds the redraw code used in the shape pass so
it stays in the repo. It reuses the seed's masks, stamps and shader with the FEb changes: the
pale ash keeps its lit tones but its shadow and shade step down to the cooler, deeper `timber`
2 and 3 (birch grey), and big forms turn away from the light sooner, so every piece holds
against a light floor.

    python3 art-source/furniture/elf/hand_feb.py GROUP [GROUP ...] [--view]

Groups: colour (every piece in the seed shapes, new ash), fern (potted fern), bench (window
bench and grown chair turn 1), bed (grown bed turn 1), lamp (elf wall lamp and its lit
picture), hearth (grown hearth and lit). Each writes its PNGs over the ones on disk; the PNGs
stay the source. Run colour first: it redraws every seed shape. `--view` writes 8x crops to the
scratch folder given by `FEB_VIEW` (default `art-source/build/review/feb-crops`).
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fe as fe  # noqa: E402
from hand_fe import (px, blank, tube, taper, ell, rect, profile, sh, put, dots, subst,  # noqa: E402
                     grain, weave_reed, cushion, bud, SPROUT, LEAF_L, LEAF_R, LEAF_S, BUD_LIT,
                     WOOD, DWOOD, COVER, SHEET, REED, STONE)

# ---------------------------------------------------------------- FEb colours
fe.KEY.update({
    "1": ("timber", 2),      # ash shadow: deeper and cooler than the seed's cream 1
    "2": ("timber", 3),      # ash shade and grain: birch grey
})


def part(g, m, t, outline=True, turn=0.62):
    """The seed's shader, with big forms turning away from the light sooner."""
    sd, sha, base, lit, hi = t
    inner = m & sh(m, 1, 0) & sh(m, -1, 0) & sh(m, 0, 1) & sh(m, 0, -1) if outline else m
    lx, uy = ~sh(inner, -1, 0), ~sh(inner, 0, -1)
    rx, dy = ~sh(inner, 1, 0), ~sh(inner, 0, 1)
    L, R = lx | uy, rx | dy
    R2 = ~sh(inner, 2, 0) | ~sh(inner, 0, 2) | ~sh(inner, 1, 1)
    tone = np.full(m.shape, base, dtype="<U1")
    tone[R2] = sha
    tone[R & ~L] = sd
    tone[L & ~R] = lit
    tone[lx & uy & ~R] = hi
    tone[L & R] = lit
    tone[(rx & lx) & dy] = sha
    ys, xs = np.nonzero(inner)
    if len(xs) > 30:
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        pdiag = ((xx - x0) / max(1, x1 - x0) + (yy - y0) / max(1, y1 - y0)) / 2
        tone[(pdiag > turn) & (tone == base)] = sha
    g[m & ~inner] = "O"
    g[inner] = tone[inner]
    return inner


fe.part = part   # the seed's pieces pick up the deeper shading too


# ---------------------------------------------------------------- potted fern, 16x32
def frond(g, p0, c, p2, maxl, tones):
    """A fern frond: a midrib on a curve with paired leaflets every other pixel, slanted to
    the tip and shortening towards it; the outline runs into the gaps (a herringbone)."""
    pts = []
    for i in range(121):
        t = i / 120
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p2[1]
        q = (int(round(x)), int(round(y)))
        if not pts or pts[-1] != q:
            pts.append(q)
    H, W = g.shape
    P = {}
    n = len(pts)
    for k, (x, y) in enumerate(pts):
        P[(x, y)] = tones[2]
        if k < 2 or k % 2 or k >= n - 1:
            continue
        ax, ay = pts[min(n - 1, k + 1)]
        bx, by = pts[k - 1]
        tx, ty = ax - bx, ay - by
        tl = math.hypot(tx, ty)
        if not tl:
            continue
        tx, ty = tx / tl, ty / tl
        span = max(1, int(round(maxl * (1 - k / n) ** 0.7)))
        for nx, ny in ((-ty, tx), (ty, -tx)):
            dx, dy = nx + 0.55 * tx, ny + 0.55 * ty
            dl = math.hypot(dx, dy)
            dx, dy = dx / dl, dy / dl
            lit = nx + ny < 0
            for s in range(1, span + 1):
                q = (int(round(x + dx * s)), int(round(y + dy * s)))
                P.setdefault(q, tones[3] if lit else tones[1])
    for (x, y) in P:
        for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + ox, y + oy)
            if q not in P and 0 <= q[0] < W and 0 <= q[1] < H:
                g[q[1], q[0]] = "O"
    for (x, y), ch in P.items():
        if 0 <= x < W and 0 <= y < H:
            g[y, x] = ch
    tip = pts[-1]
    if 0 <= tip[0] < W and 0 <= tip[1] < H:
        g[tip[1], tip[0]] = tones[3]


def fern():
    W, H = 16, 32
    g = blank(W, H)
    back = ("a", "a", "b", "c", "c")
    front = ("a", "b", "c", "d", "e")
    frond(g, (5, 21), (0, 3), (0, 9), 2, back)
    frond(g, (10, 21), (16, 3), (15, 9), 2, back)
    frond(g, (6, 21), (0, 12), (0, 18), 2, front)
    frond(g, (9, 21), (16, 12), (15, 18), 2, front)
    frond(g, (7, 21), (6, 8), (9, 0), 2, front)
    pot = profile(W, H, 22, [6, 6.5, 6.5, 6.5, 6, 6, 5.5, 5.5, 5, 4.5], 7.5)
    pi = part(g, pot, REED)
    weave_reed(g, pi, 3)
    part(g, tube(W, H, [(1.5, 22.5), (13.5, 22.5)], 1.1), REED)
    return g


# ---------------------------------------------------------------- grown chair turn 1, 16x32
def chair_side():
    """Faces left: the leaf back seen edge on as a slim tapering blade rising from the back
    leg and leaning back a little, a sprout on top (the seed's back bent over like a cane)."""
    W, H = 16, 32
    g = blank(W, H)
    part(g, tube(W, H, [(4, 22), (8, 27.5), (11, 23)], 0.9), DWOOD)   # a curved stretcher
    bi = part(g, taper(W, H, [(11.5, 31), (11.5, 20), (11.5, 12), (12, 7), (12.5, 4)],
                       1.5, 1.9), WOOD)
    grain(g, bi, 3, 4)
    put(g, SPROUT, 7, 0)
    put(g, LEAF_L, 8, 10)
    fe.reed_seat(g, 2, 17, 12, 21)
    part(g, tube(W, H, [(2, 22), (12, 22)], 1.0), WOOD)
    part(g, tube(W, H, [(3.5, 22), (3.5, 27), (3, 31)], 1.5), WOOD)
    return g


# ---------------------------------------------------------------- window bench turn 1, 16x48
def bench_side():
    """Faces left: the seat seen from above with two cushions along it, the curved back as a
    reed band and rail down the right, a scroll arm and the front of the seat at the bottom."""
    W, H = 16, 48
    g = blank(W, H)
    part(g, tube(W, H, [(3, 14), (3, 18)], 1.0), DWOOD)          # rear legs, mostly hidden
    back = rect(W, H, 10, 3, 14, 37)
    inner = part(g, back, REED)
    weave_reed(g, inner)
    si = part(g, rect(W, H, 1, 12, 11, 39), WOOD)
    grain(g, si, 19, 5)
    part(g, rect(W, H, 1, 39, 11, 42), ("0", "1", "1", "2", "2"))  # the seat's front edge
    cushion(g, 2, 13, 10, 25)
    cushion(g, 2, 26, 10, 38)
    # the rail: the back's curved top seen from above, high at the far end, low at the front
    ri = part(g, tube(W, H, [(13, 2.5), (13.5, 12), (13.5, 24), (13, 34)], 1.5), WOOD)
    grain(g, ri, 17, 4)
    part(g, tube(W, H, [(2.5, 42), (2.5, 47)], 1.3), WOOD)          # front legs
    part(g, tube(W, H, [(13, 34), (13.5, 40), (13.5, 47)], 1.5), WOOD)
    part(g, tube(W, H, [(13, 33), (10.5, 32), (9.5, 34.5), (11.5, 36)], 1.1), WOOD)  # scroll
    put(g, LEAF_L, 8, 0)
    put(g, LEAF_R, 12, 0)
    return g


# ---------------------------------------------------------------- grown bed turn 1, 32x48
def bed_side():
    """Head on the left: the living headboard as a curling trunk, the mattress seen from above
    with its pillow, fold and leaf cover, the cover's front fall and a grown side rail."""
    W, H = 32, 48
    g = blank(W, H)
    for x in (5, 28):
        part(g, tube(W, H, [(x, 42), (x, 47)], 1.1), WOOD)
    top = rect(W, H, 6, 11, 28, 37) & ~rect(W, H, 28, 11, 28, 11) & ~rect(W, H, 28, 37, 28, 37)
    part(g, top, COVER)
    pm = ell(W, H, 10, 24, 3.6, 11.5) & rect(W, H, 6, 12, 14, 36)
    pi = part(g, pm, SHEET)
    for y in (20, 28):
        for x in (8, 9, 10, 11):
            if pi[y, x]:
                g[y, x] = "C" if x < 10 else "V"
    part(g, rect(W, H, 14, 11, 17, 37), SHEET)
    ci = part(g, rect(W, H, 17, 11, 28, 37), COVER)
    for (lx, ly) in ((20, 16), (24, 21), (20, 27), (24, 32)):
        for x, y, c in ((lx, ly, "k"), (lx + 1, ly - 1, "k"), (lx + 1, ly, "j"),
                        (lx + 2, ly - 1, "j"), (lx, ly + 1, "h")):
            if ci[y, x] and g[y, x] in "ij":
                g[y, x] = c
    part(g, rect(W, H, 6, 37, 28, 41), ("f", "f", "f", "h", "i"))   # the cover's front fall
    for x in range(7, 28, 3):
        g[40, x] = "i"
    ri = part(g, tube(W, H, [(4, 42), (16, 43.5), (29, 42)], 1.4), WOOD)
    grain(g, ri, 5, 3, along="h")
    # the footboard: a low grown post at the foot end
    part(g, tube(W, H, [(29, 44), (29, 14), (28, 10)], 1.5), WOOD)
    put(g, LEAF_R, 28, 6)
    # the headboard: the arch seen edge on, a thick living trunk with a rounded top
    hi = part(g, tube(W, H, [(3, 47), (3, 22), (3.5, 8), (4, 5)], 2.5), WOOD)
    grain(g, hi, 31, 8)
    put(g, SPROUT, 0, 0)
    put(g, LEAF_R, 6, 12)
    put(g, LEAF_L, 0, 20)
    return g


# ---------------------------------------------------------------- elf wall lamp, 16x32
def wall_lamp(lit):
    """A grown sconce: a leaf shaped ash plate on the wall, an arm curling down from it, and a
    moonpetal bud standing in a leaf cup in front of the plate."""
    W, H = 16, 32
    g = blank(W, H)
    plate = profile(W, H, 0, [1, 2, 3, 3.5, 4, 4.5, 5, 5, 5, 5, 5, 4.5, 4.5, 4, 3.5, 3, 2],
                    7.5)
    pi = part(g, plate, ("1", "2", "2", "3", "4"))   # heartwood a step deeper than the wall
    for y in range(2, 12):                       # the plate is a leaf: midrib and veins
        if pi[y, 7]:
            g[y, 7] = "0"
    for (x, y) in ((6, 5), (5, 6), (8, 5), (9, 6), (6, 8), (5, 9), (4, 10), (8, 8), (9, 9),
                   (10, 10)):
        if pi[y, x]:
            g[y, x] = "1"
    part(g, tube(W, H, [(7.5, 19), (7.5, 23), (6.5, 26), (4.5, 26.5), (3.5, 25)], 1.1), WOOD)
    bud(g, 3, 9)
    put(g, [".ObOcO.", "OObbbOO", ".OOOOO."], 4, 18)    # the leaf cup
    put(g, LEAF_S, 8, 22)
    if lit:
        subst(g, (3, 9, 11, 17), BUD_LIT)
        dots(g, [(1, 11, "Q"), (13, 10, "G"), (2, 16, "Y"), (13, 15, "Y"), (12, 19, "Q")])
    return g


# ---------------------------------------------------------------- grown hearth, 32x48
def hearth(lit):
    """A beehive dome of grown stone in curved courses, cradled by two ash ribs, with a round
    arched fire mouth framed in ash and a sprout at the keystone."""
    W, H = 32, 48
    g = blank(W, H)
    cx = 15.5
    body = ell(W, H, cx, 20, 14.5, 19) | rect(W, H, 1, 20, 30, 43)
    inner = part(g, body, STONE)
    yy, xx = fe.grid_xy(W, H)
    u = np.clip((xx - cx) / 14.5, -1, 1)
    yc = yy - 3.5 * (1 - u * u)                       # courses sag a little at the front
    course = np.floor(np.where(yc < 14, yc / 4.0, 3.5 + (yc - 14) / 5.0)).astype(int)
    width = np.where(course < 2, 5, np.where(course < 4, 6, 7))
    off = np.array([0, 3, 1, 4, 2, 5, 1, 3, 0, 4])[np.clip(course, 0, 9)]
    xs = xx + off + 1.2 * np.sin(yy * 0.7 + course)     # joints wander: stones, not bricks
    col = np.floor(xs / width).astype(int)
    sid = course * 100 + col
    joint = (sid != sh(sid, 1, 0)) | (sid != sh(sid, 0, 1))
    up = (sid != sh(sid, 0, -1)) | (sid != sh(sid, -1, 0))
    glob = (xx - cx) / 14.5 + (yy - 22) / 21.0       # whole dome turns from the top left
    for y, x in zip(*np.nonzero(inner)):
        if joint[y, x]:
            g[y, x] = "q"
        elif up[y, x]:
            g[y, x] = "J" if glob[y, x] < -0.5 else ("x" if glob[y, x] < 0.6 else "w")
        else:
            g[y, x] = "x" if glob[y, x] < -0.6 else ("w" if glob[y, x] < 0.45 else "r")
    for x, y in ((11, 2), (12, 1), (13, 1), (18, 1), (19, 1), (20, 2), (21, 2), (10, 3)):
        g[y, x] = "c" if (x + y) % 2 else "b"
    # the mouth: a round arch
    mouth = ell(W, H, cx, 31, 6.5, 6.2) | rect(W, H, 9, 31, 22, 42)
    oi = part(g, mouth, ("#", "#", "#", "#", "#"))
    for y, x in zip(*np.nonzero(oi)):
        if y < 32 and (x * 3 + y * 5) % 11 == 0:
            g[y, x] = "q"
    for pts_ in ([(10, 41), (15, 39)], [(21, 41), (16, 39)]):
        part(g, tube(W, H, pts_, 1.2), WOOD)
    # ash frame round the mouth
    arc = [(cx + 8 * math.cos(a), 31.5 - 8 * math.sin(a))
           for a in np.linspace(math.pi, 0, 13)]
    ai = part(g, tube(W, H, [(cx - 8, 43)] + arc + [(cx + 8, 43)], 1.4), WOOD)
    grain(g, ai, 41, 4)
    # two ash ribs cradling the dome, sprouting at their tips
    for pts_ in ([(1.5, 43), (1.5, 22), (3, 13), (6.5, 6.5), (10, 3)],
                 [(29.5, 43), (29.5, 22), (28, 13), (24.5, 6.5), (21, 3)]):
        part(g, taper(W, H, pts_, 1.6, 1.1), WOOD)
    put(g, LEAF_L, 7, 0)
    put(g, LEAF_R, 21, 0)
    put(g, SPROUT, 11, 19)
    # the hearth stone
    hs = part(g, rect(W, H, 0, 43, 31, 47), STONE)
    for x in (7, 16, 24):
        for y in (45, 46):
            if hs[y, x]:
                g[y, x] = "q"
    if lit:
        put(g, [
            "....*.....",
            "...*~...*.",
            "..*~^.*~..",
            "..~^&.~^*.",
            ".*^&^~^&~.",
            ".~&^*~&^~*",
            "*^&~**~&^~",
            "~^~*XX*~^&",
            "&^**..*~^.",
        ], 11, 30)
        for y, x in zip(*np.nonzero(oi)):
            if g[y, x] == "#" and y > 31 and (x + y) % 2 == 0:
                g[y, x] = "&"
    else:
        dots(g, [(13, 40, "r"), (14, 40, "q"), (17, 40, "r"), (18, 40, "q"), (15, 38, "&")])
    return g


GROUPS = {
    "fern": {"potted-fern-0": fern},
    "bench": {"window-bench-1": bench_side, "grown-chair-1": chair_side},
    "bed": {"grown-bed-1": bed_side},
    "lamp": {"elf-wall-lamp-0": lambda: wall_lamp(False),
             "elf-wall-lamp-0-lit": lambda: wall_lamp(True)},
    "hearth": {"grown-hearth-0": lambda: hearth(False),
               "grown-hearth-0-lit": lambda: hearth(True)},
}


def view(names, arrs):
    d = os.environ.get("FEB_VIEW", os.path.join(fe.ROOT, "art-source", "build", "review",
                                                "feb-crops"))
    os.makedirs(d, exist_ok=True)
    pal = px.variant_palette("home")
    ims = [Image.fromarray(px.to_rgba(arrs[n], pal), "RGBA") for n in names]
    z = 8
    W = sum(i.width * z + 8 for i in ims) + 8
    H = max(i.height * z for i in ims) + 16
    out = Image.new("RGBA", (W, H), (214, 200, 172, 255))
    x = 8
    for i in ims:
        out.alpha_composite(i.resize((i.width * z, i.height * z), Image.NEAREST),
                            (x, H - 8 - i.height * z))
        x += i.width * z + 8
    p = os.path.join(d, "-".join(n.split("-")[0] for n in names)[:60] + ".png")
    out.save(p)
    print("view", p)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        if grp == "colour":
            built = fe.pieces()
        else:
            built = {n: fe.to_idx(f()) for n, f in GROUPS[grp].items()}
        for n, a in built.items():
            assert n in fe.NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a, os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(list(built), built)


if __name__ == "__main__":
    main()
