"""Mineral icon kit (note 115, IR9a; reused by IR9b): faceted pieces on the IR5 shape kit.

A piece is a list of facets drawn as one part with one outline colour. A facet is
`(shape, colour)`: `shape` is any IR5 kit shape (`ell`, `poly`, `tube`, see
`art-source/icons-fish-goods/redraw/draw_goods.py`), `colour` is a flat `(ramp, step)` or a
lit ramp `("lit", name, shadow, mid, light, shine)` banded by the surface normal from the top
left. Later facets lie over earlier ones; each pixel takes the facet covering most of it.
Pieces are drawn back to front: each is outlined on its silhouette and where it meets a piece
behind it (`seam=False` to skip the seam).

Helpers build the common forms: `prism` (a crystal point along any axis with three lit faces
and a bevelled tip), `box` (an ingot or rhomb from three faces), `nugget`, `sparkle`.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
import draw_goods as dg  # noqa: E402
from draw_goods import I, px  # noqa: E402

N, SS = dg.N, dg.SS


def poly(*pts):
    return ("poly", [tuple(p) for p in pts])


def ell(cx, cy, rx, ry, ang=0.0):
    return ("ell", cx, cy, rx, ry, ang)


def lit(name, sh, mid, li, shine):
    return ("lit", name, sh, mid, li, shine)


def piece(facets, outline, seam=True, thr=0.45):
    return dict(facets=list(facets), outline=outline, seam=seam, thr=thr)


def render(pieces, a=None):
    """Draw pieces back to front on a (or a clear icon); returns the index array."""
    a = np.zeros((N, N), np.uint8) if a is None else a.copy()
    owner = np.where(a > 0, -2, -1)
    for k, pc in enumerate(pieces):
        col = np.full(dg.XX.shape, -1, int)
        for shape, c in pc["facets"]:
            m, nx, ny = dg._shape(shape)
            if c[0] == "lit":
                _, name, sh, mid, li, shine = c
                nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
                L = nx * dg.LIGHT[0] + ny * dg.LIGHT[1] + nz * dg.LIGHT[2]
                b = dg.BANDS
                step = np.where(L > b[0], shine, np.where(L > b[1], li, np.where(L > b[2], mid, sh)))
                lut = {s: I(name, s) for s in {sh, mid, li, shine}}
                cc = np.vectorize(lut.get)(step)
            else:
                cc = np.full(dg.XX.shape, I(*c))
            col = np.where(m, cc, col)
        cov = dg._down((col >= 0).astype(float))
        blocks = col.reshape(N, SS, N, SS).transpose(0, 2, 1, 3).reshape(N, N, SS * SS)
        for y, x in zip(*np.nonzero(cov >= pc["thr"])):
            v = blocks[y, x]
            v = v[v >= 0]
            a[y, x] = np.bincount(v).argmax()
            owner[y, x] = k
    out = a.copy()
    for y in range(N):
        for x in range(N):
            k = owner[y, x]
            if k < 0 or pieces[k]["outline"] is None:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                edge = not (0 <= xx < N and 0 <= yy < N) or owner[yy, xx] == -1
                seam = not edge and -2 < owner[yy, xx] < k and pieces[k]["seam"]
                if edge or seam:
                    out[y, x] = I(*pieces[k]["outline"])
                    break
    return out


def dots(a, pts, c=None):
    """Pixel touches: (x, y, colour) triples, or (x, y) pairs all in colour c (None clears)."""
    for p in pts:
        x, y, cc = (p[0], p[1], p[2]) if len(p) == 3 else (p[0], p[1], c)
        if 0 <= x < N and 0 <= y < N:
            a[y, x] = 0 if cc is None else I(*cc)
    return a


def nugget(a, x, y, ramp, form=0):
    """A lit metal nugget of 4 or 5 pixels with its top left at x, y: shine, light, mid, dark."""
    name, dk, mid, li, sh = ramp
    forms = [
        ["sl.", "lmd"],
        ["sl", "md"],
        [".s", "lm", ".d"],
        ["sl", "lm", ".d"],
    ]
    pick = {"s": sh, "l": li, "m": mid, "d": dk}
    for j, row in enumerate(forms[form]):
        for i, ch in enumerate(row):
            if ch != ".":
                dots(a, [(x + i, y + j, (name, pick[ch]))])
    return a


def sparkle(a, x, y, arm=("limewash", 6), core=("cream", 4), size=1):
    """A four point glint centred on x, y, drawn over anything."""
    for d in range(1, size + 1):
        dots(a, [(x + d, y), (x - d, y), (x, y + d), (x, y - d)], arm)
    return dots(a, [(x, y)], core)


def _frame(base, tip):
    bx, by = base
    tx, ty = tip
    L = math.hypot(tx - bx, ty - by)
    ux, uy = (tx - bx) / L, (ty - by) / L
    vx, vy = uy, -ux  # the side toward the top left light
    if vx + vy > 0:
        vx, vy = -vx, -vy

    def P(u, v):
        return (bx + u * ux + v * vx, by + u * uy + v * vy)

    return L, P


def prism(base, tip, w, tipl, cols, split=(0.2, -0.5), apex=0.15, flat=False, back=0.0):
    """Facets of a crystal point from base to tip, half width w, tip length tipl.

    cols: (lit face, mid face, shade face, lit tip, mid tip, shade tip) colours. The lit face
    is on the side toward the top left. `flat` ends it in a flat cap (cols[3]) instead of a
    point; `back` > 0 also points the base end (a double terminated crystal)."""
    L, P = _frame(base, tip)
    a, b = split[0] * w, split[1] * w
    s = L - tipl
    t = P(L, apex * w)
    lo = back
    f = [
        (poly(P(lo, w), P(s, w), P(s, a), P(lo, a)), cols[0]),
        (poly(P(lo, a), P(s, a), P(s, b), P(lo, b)), cols[1]),
        (poly(P(lo, b), P(s, b), P(s, -w), P(lo, -w)), cols[2]),
    ]
    if flat:
        f += [(poly(P(s, w), P(L, w * 0.7), P(L + 0.2, -w * 0.6), P(s, -w), P(s - 0.6, 0)), cols[3])]
    else:
        f += [
            (poly(P(s, w), t, P(s, a)), cols[3]),
            (poly(P(s, a), t, P(s, b)), cols[4]),
            (poly(P(s, b), t, P(s, -w)), cols[5]),
        ]
    if back:
        t0 = P(0, apex * w)
        f += [
            (poly(P(lo, w), t0, P(lo, a)), cols[0]),
            (poly(P(lo, a), t0, P(lo, b)), cols[1]),
            (poly(P(lo, b), t0, P(lo, -w)), cols[2]),
        ]
    return f


def cols6(name, o, sh, mid, li, shine, tipshine=None):
    """Prism face colours from one ramp: faces light, mid, shadow; tips shine, light, mid."""
    return ((name, li), (name, mid), (name, sh), tipshine or (name, shine), (name, li), (name, mid))


def box(top, left, right, cols):
    """An ingot or a rhomb: three faces (polygons) coloured top, left, right."""
    return [(poly(*top), cols[0]), (poly(*left), cols[1]), (poly(*right), cols[2])]


def diag_prism(cols, pc=15, hw=4, q0=-10, q1=10, tl=5, apex=-1, tip_low=False, back=0, flat=False):
    """A crystal point on the 45 degree diagonal, drawn pixel by pixel so its faces stay crisp.

    p = x + y runs across the crystal (small p is the lit top left side), q = x - y along it.
    It spans p in pc - hw .. pc + hw and q in q0 .. q1, pointed over the last tl steps of q at
    pc + apex (at the q0 end with tip_low; `back` also points the other end; `flat` ends it in
    a flat cap instead). cols: dict of colours for o (outline), l, m, d (lit, mid, shade
    faces), S, L, M (lit, mid, shade tip facets) and c (a flat cap)."""
    a = np.zeros((N, N), np.uint8)
    role = {}
    for y in range(N):
        for x in range(N):
            p, q = x + y, x - y
            if not q0 <= q <= q1:
                continue
            along = q1 - q if not tip_low else q - q0
            other = q - q0 if not tip_low else q1 - q
            f = 1.0
            tipz = False
            if along < tl:
                f, tipz = (along + 0.5) / tl, True
            if back and other < back:
                f, tipz = min(f, (other + 0.5) / back), True
            if flat and along < tl:
                f, tipz = 1.0, False
            ctr = pc + apex * (1 - f)
            if abs(p - ctr) > hw * f + 0.5:
                continue
            rel = p - ctr
            if flat and along < tl:
                r = "c"
            elif tipz:
                r = "S" if rel < -0.5 else "L" if rel < 1.0 else "M"
            else:
                r = "l" if rel < -hw / 3 else "m" if rel < hw / 3 + 0.5 else "d"
            role[(x, y)] = r
    for (x, y), r in role.items():
        edge = any((x + dx, y + dy) not in role for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        a[y, x] = I(*cols["o" if edge else r])
    return a


def write(built, out):
    for n, a in built.items():
        px.write_indexed(a, os.path.join(out, f"icon-{n}.png"))
