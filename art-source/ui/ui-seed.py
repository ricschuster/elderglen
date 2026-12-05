#!/usr/bin/env python3
"""ui-seed: the UI pieces of note 124 (package U2), structure pass.

Ruling 1 as changed by the owner on 2026-12-05: an old book bound in wood. Oak frames with a
thin carved knotwork band running round them, gold leaf corner bosses, around an aged vellum
fill (warm cream, darker in a band at the frame, so the middle is flat and tiles). Slots,
buttons, tabs and the inset follow the vellum look; the dialogue box has gilded knotwork,
red centred bosses and an illuminated initial (`ui-initial`, the letter left blank for code).

Writes art-source/ui/<key>.png, one picture per sheet key (`ui-panel.png` is `ui-panel`),
indexed on the shared palette (transparent index 0). Light from the top left. The nine
slice border widths live with the export table (UI in scripts/art/export_glimpse.py).
Every nine slice keeps its edges either even along their length or a repeat whose period
divides the middle (the knotwork band: period 6, middle 12), so the middle can be tiled;
ornament sits only in the corners.

FROZEN since the shape pass (package U2b, 2026-12-05): the PNGs are the source and this seed
refuses to write any piece, even with --force. It stays as the record of the structure pass
(the U2b edits changed the knotwork band, bosses, tabs, buttons, initial and dial).

    python3 art-source/ui/ui-seed.py [--force] [--only ui-panel,ui-slot]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


# Short names: oak (bark), vellum (cream, limewash, wool), gold leaf (gold), danger (roof),
# greyed (limewash), on (sage), life (meadow), rust (amber), hearts (fruit), blue (azure).
def b(k): return ("bark", k)
def c(k): return ("cream", k)
def lw(k): return ("limewash", k)
def wo(k): return ("wool", k)
def g(k): return ("gold", k)
def rf(k): return ("roof", k)


FROZEN = True  # U2b shape pass, 2026-12-05: never write, not even with --force

VELLUM = c(3)          # the fill
VELLUM_EDGE = [wo(4), lw(4)]  # the aged band inside a frame, outer then inner
WELL = lw(4)           # sunken vellum


class Pic:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.idx = np.zeros((h, w), np.uint8)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.idx[y, x] = 0 if col is None else I(*col)

    def frame(self, top, left, bottom, right, fill, y0=0, h=None, open_bottom=False):
        """Profiles by depth from each edge (an entry None means the fill). A pixel takes
        the profile of its nearest edge (ties: top, left, bottom, right), so corners mitre."""
        h = self.h - y0 if h is None else h
        for y in range(y0, y0 + h):
            for x in range(self.w):
                dt, dl, dr = y - y0, x, self.w - 1 - x
                db = 10 ** 6 if open_bottom else y0 + h - 1 - y
                d, prof = min((dt, top), (dl, left), (db, bottom), (dr, right),
                              key=lambda e: e[0])
                col = prof[d] if d < len(prof) and prof[d] is not None else fill
                self.set(x, y, col)

    def round_corners(self, y0=0, h=None, bottom=True):
        h = self.h - y0 if h is None else h
        for x in (0, self.w - 1):
            self.set(x, y0, None)
            if bottom:
                self.set(x, y0 + h - 1, None)

    def disc(self, cx, cy, r, body, hi, lo, edge):
        for y in range(self.h):
            for x in range(self.w):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                q = dx * dx + dy * dy
                if q <= r * r:
                    t = dx + dy
                    col = hi if t < -r * 0.5 else (lo if t > r * 0.5 else body)
                    if q > (r - 1) ** 2:
                        col = edge
                    self.set(x, y, col)


# ---- the knotwork band ------------------------------------------------------------------
# Two strands braided, 3 pixels high, period 6 (rows across the band):
#   X X . X X .
#   . . + . . +      + the crossings
#   X X . X X .
KNOT = ["XX.XX.", "..+..+", "XX.XX."]


def knot_band(p, depth, strand, cross, ground, border):
    """Lay the braid along all four edges at `depth` (3 deep), phase 0 where the edge's
    middle starts (x = border), so the middle repeats with period 6."""
    pal = {"X": strand, "+": cross, ".": ground}
    w, h = p.w, p.h
    for i in range(3):
        for x in range(depth, w - depth):
            ch = KNOT[i][(x - border) % 6]
            p.set(x, depth + i, pal[ch])
            p.set(x, h - 1 - depth - i, pal[KNOT[2 - i][(x - border) % 6]])
        for y in range(depth, h - depth):
            ch = KNOT[i][(y - border) % 6]
            p.set(depth + i, y, pal[ch])
            p.set(w - 1 - depth - i, y, pal[KNOT[2 - i][(y - border) % 6]])


def boss(p, cx, cy, centre=None):
    """A gold leaf boss, 7 across, with a pierced knot cross and an optional coloured
    centre."""
    p.disc(cx, cy, 3.6, g(2), g(4), g(1), g(0))
    ix, iy = int(cx), int(cy)
    for dx, dy in ((0, -2), (-2, 0), (2, 0), (0, 2)):
        p.set(ix + dx - (dx > 0), iy + dy - (dy > 0), g(3))
    p.set(ix - 1, iy - 1, g(4))
    if centre:
        p.set(ix - 1, iy - 1, centre[0])
        p.set(ix, iy - 1, centre[1])
        p.set(ix - 1, iy, centre[1])
        p.set(ix, iy, centre[2])
    else:
        p.set(ix, iy, g(1))


# ---- the pieces --------------------------------------------------------------------------
BORDER = 10  # panel and dialogue


def book_frame(w, h, strand, cross, ground, centre=None):
    p = Pic(w, h)
    lit = [b(0), b(5), b(4), None, None, None, b(3), b(0)] + VELLUM_EDGE
    shd = [b(0), b(2), b(3), None, None, None, b(4), b(0)] + VELLUM_EDGE
    p.frame(lit, lit, shd, shd, VELLUM)
    knot_band(p, 3, strand, cross, ground, BORDER)
    for cx in (4.5, w - 4.5):
        for cy in (4.5, h - 4.5):
            boss(p, cx, cy, centre)
    p.round_corners()
    return p.idx


def panel():
    return book_frame(32, 32, b(4), b(6), b(1))


def dialogue():
    return book_frame(32, 32, g(3), g(4), b(1),
                      centre=[("cloth", 4), ("cloth", 3), ("cloth", 2)])


def inset():
    p = Pic(12, 12)
    p.frame([c(1), wo(4)], [c(1), wo(4)], [c(4)], [c(4)], WELL)
    return p.idx


def slot(kind):
    p = Pic(16, 16)
    if kind == "selected":
        p.frame([g(0), g(4), c(2)], [g(0), g(4), c(2)], [g(0), g(3)], [g(0), g(3)], WELL)
        for x, y in ((1, 1), (14, 1), (1, 14), (14, 14)):
            p.set(x, y, g(4))
    elif kind == "hover":
        p.frame([b(1), c(4)], [b(1), c(4)], [b(1), c(4)], [b(1), c(4)], lw(5))
    else:
        p.frame([b(1), c(2)], [b(1), c(2)], [b(1), c(4)], [b(1), c(4)], WELL)
    p.round_corners()
    return p.idx


def button(kind):
    """16 by 16, slice left 3, right 3, top 3, bottom 4. Raised: an oak rim, a vellum face
    and a dark side row; pressed is one pixel lower with no side, a darker face."""
    p = Pic(16, 16)
    ramp = {"normal": (b, c), "disabled": (lw, lw), "danger": (rf, rf)}
    if kind.endswith("pressed"):
        base = kind.replace("-pressed", "") or "normal"
        rim, face = ramp["danger" if base == "danger" else "normal"]
        f = face(3) if base == "normal" else rf(4)
        p.frame([rim(0), rim(3)], [rim(0), rim(3)], [rim(0), rim(3)], [rim(0), rim(3)],
                f, y0=1)
        p.round_corners(y0=1)
        return p.idx
    if kind == "normal":
        top, side, low, f = b(5), b(1), b(3), c(4)
        o = b(0)
    elif kind == "disabled":
        top, side, low, f = lw(4), lw(2), lw(3), lw(5)
        o = lw(1)
    else:  # danger
        top, side, low, f = rf(4), rf(1), rf(2), rf(5)
        o = rf(0)
    p.frame([o, top], [o, top], [o, side, low], [o, low], f)
    p.round_corners()
    return p.idx


def tab(on):
    """16 by 16, slice 4 each side but the bottom 2. On: the panel's oak round a vellum
    face, open at the bottom so it joins the panel fill. Off: darker oak, a pixel lower."""
    p = Pic(16, 16)
    if on:
        p.frame([b(0), b(5), b(4), b(0)], [b(0), b(5), b(4), b(0)], [], [b(0), b(2), b(3), b(0)],
                VELLUM, open_bottom=True)
        p.set(1, 1, g(4))
        p.set(14, 1, g(3))
    else:
        p.frame([b(0), b(4)], [b(0), b(4)], [], [b(0), b(2)], b(3), y0=1, open_bottom=True)
        p.set(1, 2, g(2))
        p.set(14, 2, g(1))
    p.round_corners(y0=0 if on else 1, bottom=False)
    return p.idx


def close(pressed):
    p = Pic(12, 12)
    y0 = 1 if pressed else 0
    if pressed:
        p.frame([rf(0), rf(2)], [rf(0), rf(2)], [rf(0)], [rf(0)], rf(2), y0=1)
    else:
        p.frame([rf(0), rf(4)], [rf(0), rf(4)], [rf(0), rf(1)], [rf(0), rf(2)], rf(3))
    p.round_corners(y0=y0)
    for k in range(6):
        for x in (3 + k, 8 - k):
            p.set(x, y0 + 3 + k, rf(1))  # the shadow
            p.set(x, y0 + 2 + k, c(4))
    return p.idx


def tooltip():
    p = Pic(12, 12)
    p.frame([b(0), b(4), lw(4)], [b(0), b(4), lw(4)], [b(0), b(3), lw(4)],
            [b(0), b(3), lw(4)], VELLUM)
    p.round_corners()
    return p.idx


def nameplate():
    p = Pic(16, 14)
    p.frame([b(0), b(5), b(3), b(0)], [b(0), b(5), b(3), b(0)], [b(0), b(2), b(3), b(0)],
            [b(0), b(2), b(3), b(0)], c(4))
    for x, y in ((2, 2), (13, 2), (2, 11), (13, 11)):
        p.set(x, y, g(3))
    p.round_corners()
    return p.idx


def portrait_well():
    p = Pic(16, 16)
    p.frame([b(0), g(4), g(2), wo(4)], [b(0), g(4), g(2), wo(4)], [b(0), g(1), g(2)],
            [b(0), g(1), g(2)], WELL)
    p.round_corners()
    return p.idx


def clock():
    p = Pic(16, 16)
    lit = [b(0), b(5), b(4), b(0)] + VELLUM_EDGE
    shd = [b(0), b(2), b(3), b(0)] + VELLUM_EDGE
    p.frame(lit, lit, shd, shd, VELLUM)
    for x, y in ((1, 1), (13, 1), (1, 13), (13, 13)):
        p.set(x, y, g(4))
        p.set(x + 1, y, g(2))
        p.set(x, y + 1, g(2))
        p.set(x + 1, y + 1, g(1))
    p.round_corners()
    return p.idx


def dial():
    """16 by 12: a dome, day on the left with the sun, night on the right with the moon,
    a gold rim and a bronze foot."""
    p = Pic(16, 12)
    for y in range(12):
        for x in range(16):
            dx, dy = (x + 0.5 - 8) / 8, (y + 0.5 - 11) / 11
            q = dx * dx + dy * dy
            if q > 1 or y > 10:
                continue
            if q > 0.80:
                col = g(0)
            elif q > 0.62:
                col = g(3) if dx < 0.2 else g(1)
            else:
                col = ("azure", 3) if x < 8 else ("azure", 1)
                if x < 8 and q < 0.2:
                    col = ("azure", 4)
            p.set(x, y, col)
    for x in range(1, 15):
        p.set(x, 11, b(0))
        p.set(x, 10, g(1) if x % 3 else g(2))
    p.set(0, 11, None)
    for x, y in ((4, 6), (5, 6), (4, 7), (5, 7), (4, 5), (3, 6), (6, 7), (5, 8)):
        p.set(x, y, g(4) if (x, y) in ((4, 6), (5, 6), (4, 7), (5, 7)) else g(3))
    for x, y in ((11, 5), (10, 6), (10, 7), (11, 8), (12, 8)):
        p.set(x, y, c(4))
    p.set(13, 4, c(3))
    p.set(9, 3, c(3))
    return p.idx


def energy_frame():
    """10 by 24, slice left 3, right 3, top 4, bottom 4; the dark well inside is 4 wide."""
    p = Pic(10, 24)
    p.frame([b(0), b(5), b(4), b(0)], [b(0), b(5), b(0)], [b(0), b(2), b(3), b(0)],
            [b(0), b(3), b(0)], b(1))
    p.set(4, 1, g(4))
    p.set(5, 1, g(2))
    p.set(4, 22, g(2))
    p.set(5, 22, g(1))
    p.round_corners()
    return p.idx


def energy_fill(ramp, steps):
    p = Pic(4, 4)
    for x, s in enumerate(steps):
        for y in range(4):
            p.set(x, y, (ramp, s))
    return p.idx


HEART = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]


def heart(kind):
    p = Pic(7, 6)
    o, fill, hi, lo = {
        "full": (("fruit", 0), ("fruit", 3), ("fruit", 4), ("fruit", 2)),
        "empty": (("fruit", 1), lw(4), lw(4), lw(4)),
        "grey": (lw(1), lw(3), lw(4), lw(2)),
    }[kind]
    m = np.array([[ch == "X" for ch in row] for row in HEART])
    for y in range(6):
        for x in range(7):
            if not m[y, x]:
                continue
            inner = all(0 <= x + dx < 7 and 0 <= y + dy < 6 and m[y + dy, x + dx]
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            col = fill if inner else o
            if inner and (x, y) in ((1, 1), (2, 1)):
                col = hi
            if inner and (x, y) in ((5, 2), (4, 3)):
                col = lo
            p.set(x, y, col)
    return p.idx


def box(ticked):
    p = Pic(7, 7)
    p.frame([b(1), c(2)], [b(1), c(2)], [b(1)], [b(1)], c(4))
    if ticked:
        for x, y in ((1, 3), (2, 4), (3, 5), (4, 4), (5, 3), (5, 2), (6, 1)):
            p.set(x, y, ("sage", 1))
        for x, y in ((2, 3), (3, 4), (4, 3)):
            p.set(x, y, ("sage", 3))
    return p.idx


def initial():
    """14 by 14: a gold leaf square, a blue ground with four small gold knots in its
    corners and a red dot at each side's middle; the middle left plain for the letter."""
    p = Pic(14, 14)
    p.frame([g(0), g(4), g(1), ("azure", 1)], [g(0), g(4), g(1), ("azure", 1)],
            [g(0), g(2), g(1)], [g(0), g(2), g(1)], ("azure", 2))
    for cx, cy in ((4, 4), (9, 4), (4, 9), (9, 9)):
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            p.set(cx + dx, cy + dy, g(3))
        p.set(cx, cy, ("azure", 1))
    for x, y in ((6, 1), (7, 1), (1, 6), (1, 7), (6, 12), (7, 12), (12, 6), (12, 7)):
        p.set(x, y, ("cloth", 3))
    p.round_corners()
    return p.idx


PIECES = {
    "ui-panel": panel,
    "ui-inset": inset,
    "ui-slot": lambda: slot("empty"),
    "ui-slot-selected": lambda: slot("selected"),
    "ui-slot-hover": lambda: slot("hover"),
    "ui-button": lambda: button("normal"),
    "ui-button-pressed": lambda: button("-pressed"),
    "ui-button-disabled": lambda: button("disabled"),
    "ui-button-danger": lambda: button("danger"),
    "ui-button-danger-pressed": lambda: button("danger-pressed"),
    "ui-tab-on": lambda: tab(True),
    "ui-tab-off": lambda: tab(False),
    "ui-close": lambda: close(False),
    "ui-close-pressed": lambda: close(True),
    "ui-tooltip": tooltip,
    "ui-nameplate": nameplate,
    "ui-dialogue": dialogue,
    "ui-portrait-well": portrait_well,
    "ui-initial": initial,
    "ui-clock": clock,
    "ui-dial": dial,
    "ui-energy-frame": energy_frame,
    "ui-energy-fill": lambda: energy_fill("meadow", (5, 4, 4, 3)),
    "ui-energy-low": lambda: energy_fill("amber", (3, 2, 2, 1)),
    "ui-heart-full": lambda: heart("full"),
    "ui-heart-empty": lambda: heart("empty"),
    "ui-heart-grey": lambda: heart("grey"),
    "ui-box-ticked": lambda: box(True),
    "ui-box-open": lambda: box(False),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="overwrite existing PNGs")
    ap.add_argument("--only", help="comma separated keys")
    a = ap.parse_args()
    keys = a.only.split(",") if a.only else list(PIECES)
    if FROZEN:
        sys.exit("refused: the UI pieces are frozen since their shape pass (U2b); "
                 "the PNGs in art-source/ui/ are the source")
    clash = [k for k in keys if os.path.exists(os.path.join(HERE, k + ".png"))]
    if clash and not a.force:
        sys.exit(f"refused: {len(clash)} PNGs exist ({clash[0]}, ...); --force to overwrite")
    for k in keys:
        px.write_indexed(PIECES[k](), os.path.join(HERE, k + ".png"))
    print(f"wrote {len(keys)} PNGs in art-source/ui/")


if __name__ == "__main__":
    main()
