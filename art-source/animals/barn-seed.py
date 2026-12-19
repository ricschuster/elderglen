#!/usr/bin/env python3
"""barn-seed: the barn animal sheets of note 140 (A3a), a first seed for a shape pass.

Writes art-source/animals/<name>.png for cow, goat, sheep, pig, their young (calf, kid, lamb,
piglet, named <kind>-young) and sheep-shorn: indexed on the shared palette, index 0
transparent, 4 columns by 5 rows of 32 by 32 cells (128 by 160), the layout of the coop sheets
(animal-seed.py) at twice the cell:
  row 0 walk down 0 to 3, row 1 walk right 0 to 3 (left is the game's mirror), row 2 walk up,
  row 3 graze down 0, graze down 1, graze right 0, graze right 1 (head down),
  row 4 sleep 0, sleep 1 (lying, the top edge swells 1 px, the belly stays), two spare cells.
Walk frames 0 and 2 stand, 1 and 3 step: diagonal leg pairs swing 3 px apart, the forward legs
lift 1 row. Hooves and feet touch row 31 in every standing frame.

Colour: the main coat is the `wool` ramp (steps 0 to 5, recoloured to the coat in
src/content/animal-coats.json). Fixed, never recoloured, each with a dark edge: hooves, eyes,
muzzles and snouts, horns, the udder, inner ears, the sheep's cream face and dark legs.

Seed rule (art-source/README.md): run once; the shape pass follows and then the PNGs are the
source and this seed is frozen. Set FROZEN True when that is done.
"""
import argparse
import os
import sys

import numpy as np

FROZEN = False

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

N = 32
CH = {str(i): px.INDEX_OF[("wool", i)] for i in range(6)}
CH.update({
    "k": px.INDEX_OF[("hair", 0)],
    "H": px.INDEX_OF[("hair", 1)], "h": px.INDEX_OF[("hair", 2)],     # hooves, ears
    "D": px.INDEX_OF[("hair", 2)], "d": px.INDEX_OF[("hair", 1)],     # the sheep's dark legs
    "W": px.INDEX_OF[("linen", 4)], "w": px.INDEX_OF[("linen", 3)], "v": px.INDEX_OF[("linen", 2)],
    "P": px.INDEX_OF[("blossom", 1)], "p": px.INDEX_OF[("blossom", 0)], "q": px.INDEX_OF[("blossom", 2)],
})


class Cell:
    def __init__(self):
        self.a = np.zeros((N, N), np.uint8)

    def px(self, r, c, ch):
        r, c = int(r), int(c)
        if 0 <= r < N and 0 <= c < N and ch not in ". ":
            self.a[r, c] = CH[ch]

    def inner(self, r, c, ch):
        """Write only on a filled pixel that is not the outline (features on a body)."""
        r, c = int(r), int(c)
        if 0 <= r < N and 0 <= c < N and self.a[r, c] not in (0, CH["0"], CH["k"]):
            self.a[r, c] = CH[ch]

    def put(self, r, c, s):
        for i, ch in enumerate(s):
            self.px(r, c + i, ch)

    def blob(self, ells, base="3", light="4", shade="2", out="0", lt=-0.4, st=0.45, hi=None):
        """Union of ellipses (cx, cy, rx, ry), one outline, shaded top light and bottom dark."""
        ys, xs = np.mgrid[0:N, 0:N]
        best = np.full((N, N), 9.0)
        dyv = np.zeros((N, N))
        for cx, cy, rx, ry in ells:
            d = ((xs + 0.5 - cx) / rx) ** 2 + ((ys + 0.5 - cy) / ry) ** 2
            m = d < best
            best = np.where(m, d, best)
            dyv = np.where(m, (ys + 0.5 - cy) / ry, dyv)
        inside = best <= 1.0
        pad = np.pad(inside, 1)
        edge = inside & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
        for y in range(N):
            for x in range(N):
                if inside[y, x]:
                    d = dyv[y, x]
                    self.px(y, x, out if edge[y, x] else light if d < lt else shade if d > st else base)

    def leg(self, xt, yt, xb, w=3, col="3", yb=31, hoof=True, out="0", lift=0):
        yb -= lift
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            x0 = int(round(xt + (xb - xt) * (y - yt) / span)) - w // 2
            for i in range(w):
                edge = i in (0, w - 1)
                self.px(y, x0 + i, out if edge else col)
            if hoof and y >= yb - 1:
                for i in range(1, w - 1):
                    self.px(y, x0 + i, "H")
            if hoof and y == yb:
                for i in range(w):
                    self.px(y, x0 + i, "k")

    def shifted(self, dy):
        c = Cell()
        for y in range(N):
            if 0 <= y + dy < N:
                c.a[y + dy] = self.a[y]
        return c


# ================================================================ species data
# body ellipse (cx, cy, rx, ry), side legs: hip columns (front, hind), width, leg top row;
# head ellipse and neck; front view: chest and head; per species feature codes.
S = {}
S["cow"] = dict(
    kind="cow", leg_w=4, leg_col="3", far_col="2", hip=(21, 7), body=(14, 15, 11, 6.2), tail="long",
    head=(26.5, 14.5, 4.4, 3.9), neck=(22, 13.5, 4.6, 4.4), shoulder=(21, 14),
    front=dict(chest=(16, 16, 7.6, 6.8), head=(16, 19.5, 4.4, 4.6), lx=5, lw=4, top=19),
    horns=True, udder=True, muzzle="P",
)
S["goat"] = dict(
    kind="goat", leg_w=3, leg_col="3", far_col="2", hip=(19, 9), body=(14, 16.5, 9, 4.3), tail="up",
    head=(25, 11, 3.3, 2.7), neck=(21.5, 13, 3, 4.3), shoulder=(20, 15),
    front=dict(chest=(16, 16.5, 5.4, 5.2), head=(16, 17.5, 3.4, 4.2), lx=3.5, lw=3, top=19),
    horns=True, beard=True, muzzle="v",
)
S["pig"] = dict(
    kind="pig", leg_w=4, leg_col="3", far_col="2", hip=(21, 7), body=(14, 20.5, 11, 5.4), tail="curl",
    head=(26, 20, 4.2, 4.1), neck=(22, 20, 4.5, 4.5), shoulder=(21, 22),
    front=dict(chest=(16, 21, 7.4, 5.6), head=(16, 23, 4.4, 4.2), lx=5, lw=4, top=24),
    snout=True,
)
S["sheep"] = dict(
    kind="sheep", leg_w=3, leg_col="D", far_col="d", hip=(20, 8), body=(14, 15.5, 10, 7), tail=None,
    wool=[(9, 15.5, 5.4, 5.2), (14, 13, 6, 5.5), (19.5, 15, 5.4, 5.2), (11.5, 18, 6, 4.5), (17.5, 18, 6, 4.5)],
    head=(25.5, 15.5, 3.6, 3.3), neck=None, shoulder=(21, 16),
    front=dict(chest=(16, 15.5, 7.8, 7.2), head=(16, 19.5, 3.2, 3.8), lx=3.5, lw=3, top=20),
    cream=True,
)
S["sheep-shorn"] = dict(
    kind="sheep", leg_w=3, leg_col="D", far_col="d", hip=(20, 8), body=(14, 18, 8.4, 4.4), tail="stub",
    head=(25.5, 15.5, 3.6, 3.3), neck=(22, 16.5, 3.4, 3.6), shoulder=(21, 17),
    front=dict(chest=(16, 18, 5.4, 5.2), head=(16, 19.5, 3.2, 3.8), lx=3, lw=3, top=21),
    cream=True, shorn=True,
)
S["cow-young"] = dict(
    kind="cow", leg_w=3, leg_col="3", far_col="2", hip=(20, 9), body=(15, 20, 7, 4.3), tail="short",
    head=(23.5, 18.5, 4, 3.6), neck=(20.5, 19, 3.2, 3.4), shoulder=(20, 20),
    front=dict(chest=(16, 20, 5.2, 4.6), head=(16, 23, 4, 4), lx=3.2, lw=3, top=23),
    horns=False, muzzle="P", young=True,
)
S["goat-young"] = dict(
    kind="goat", leg_w=3, leg_col="3", far_col="2", hip=(19, 10), body=(15, 20.5, 5.8, 3.3), tail="short",
    head=(22.5, 17, 3.3, 3), neck=(20, 18.5, 2.6, 3.2), shoulder=(19.5, 19.5),
    front=dict(chest=(16, 20.5, 4.4, 3.8), head=(16, 22, 3.3, 3.5), lx=2.6, lw=3, top=23),
    horns=False, muzzle="v", young=True,
)
S["sheep-young"] = dict(
    kind="sheep", leg_w=3, leg_col="D", far_col="d", hip=(20, 10), body=(15, 21, 6.2, 4.6), tail=None,
    wool=[(12, 21, 3.6, 3.8), (15.5, 19.5, 4, 4.2), (18.5, 21, 3.6, 3.8), (15, 22.5, 4.5, 3)],
    head=(22.5, 21, 3, 3), neck=None, shoulder=(20, 21),
    front=dict(chest=(16, 21, 5, 4.8), head=(16, 24, 2.8, 3.2), lx=2.6, lw=3, top=24),
    cream=True, young=True,
)
S["pig-young"] = dict(
    kind="pig", leg_w=3, leg_col="3", far_col="2", hip=(20, 9), body=(15, 24.5, 6.4, 3.8), tail="curl",
    head=(22.5, 24, 3.6, 3.5), neck=(20, 24.5, 3.2, 3.4), shoulder=(20, 25),
    front=dict(chest=(16, 24.5, 5, 4), head=(16, 26, 3.8, 3.4), lx=2.6, lw=3, top=26),
    snout=True, young=True,
)

SHEETS = {  # file name -> species key
    "cow": "cow", "cow-young": "cow-young", "goat": "goat", "goat-young": "goat-young",
    "sheep": "sheep", "sheep-young": "sheep-young", "sheep-shorn": "sheep-shorn",
    "pig": "pig", "pig-young": "pig-young",
}


def coat_chars(s):
    if s.get("cream"):
        return dict(base="w", light="W", shade="v", out="k")
    return dict()


def body_ells(s, dy=0.0, grow=0.0):
    if s.get("wool"):
        return [(x, y + dy - grow / 2, rx, ry + grow / 2) for x, y, rx, ry in s["wool"]]
    cx, cy, rx, ry = s["body"]
    return [(cx, cy + dy - grow / 2, rx, ry + grow / 2)]


# ---------------------------------------------------------------- features on the head (side)
def head_side(c, s, hx, hy, graze=False):
    k = s["kind"]
    hrx, hry = s["head"][2], s["head"][3]
    young = s.get("young")
    c.px(hy - 1, hx + 1, "k")                                   # eye
    if k == "cow":
        for r in range(int(hy), int(hy + hry) - 0):
            for col in (int(hx + hrx - 2), int(hx + hrx - 1)):
                c.inner(r, col, "P")
        c.inner(hy + 1, hx + hrx - 1, "p")                       # nostril
        c.put(hy - hry + 1, hx - hrx + 1, "0P")                  # ear back
        c.put(hy - hry, hx - hrx + 1, "00")
        if s.get("horns"):
            c.put(hy - hry - 1, hx - 1, "kW")
            c.put(hy - hry - 2, hx - 1, "W")
    elif k == "goat":
        c.inner(hy + 1, hx + hrx - 1, "v")
        c.put(hy - hry + 1, hx - hrx, "00")                      # ear flap back
        c.put(hy - hry + 2, hx - hrx - 1, "003")
        if s.get("horns"):
            c.put(hy - hry - 1, hx - 2, "kW")
            c.put(hy - hry - 2, hx - 3, "kW")
        if s.get("beard") or young:
            c.put(hy + hry, hx + hrx - 2, "kw" if not young else "k")
            c.put(hy + hry + 1, hx + hrx - 2, "kw" if not young else "")
    elif k == "pig":
        # snout disc at the front, ear on top
        sx = int(hx + hrx)
        for r in range(int(hy) - 1, int(hy) + 2):
            c.px(r, sx - 1, "P")
            c.px(r, sx, "P")
            c.px(r, sx + 1, "k")
        c.px(hy - 2, sx, "k")
        c.px(hy + 2, sx, "k")
        c.px(hy, sx - 1, "p")
        c.put(hy - hry - 1, hx - 2, "00")
        c.put(hy - hry, hx - 3, "0P3")
        c.put(hy - hry + 1, hx - 2, "00")
    elif k == "sheep":
        c.put(hy - hry + 1, hx - hrx, "kh")                      # dark ear
        c.put(hy - hry + 2, hx - hrx - 1, "khh")
        c.px(hy + 1, hx + hrx - 1, "P")
        c.px(hy + 1, hx + hrx, "k")
        if not s.get("shorn"):
            c.put(hy - hry - 1, hx - 2, "k444")                  # wool topknot
            c.put(hy - hry, hx - 2, "4444")


def tail_side(c, s):
    cx, cy, rx, ry = s["body"]
    x = int(cx - rx)
    t = s.get("tail")
    if t == "long":
        for r in range(int(cy - 3), int(cy + 5)):
            c.put(r, x - 1, "03")
        c.put(int(cy + 5), x - 1, "kH")
        c.put(int(cy + 6), x - 1, "kk")
    elif t == "short":
        for r in range(int(cy - 2), int(cy + 3)):
            c.put(r, x - 1, "03")
        c.put(int(cy + 3), x - 1, "kk")
    elif t == "up":
        c.put(int(cy - ry), x + 1, "003")
        c.put(int(cy - ry - 1), x, "03")
        c.put(int(cy - ry - 2), x, "00")
    elif t == "curl":
        c.put(int(cy - ry + 1), x, "00")
        c.put(int(cy - ry), x - 1, "030")
        c.put(int(cy - ry - 1), x, "00")
    elif t == "stub":
        c.put(int(cy - ry + 1), x, "03")
        c.put(int(cy - ry + 2), x, "03")


def udder_side(c, s):
    cx, cy, rx, ry = s["body"]
    x = int(cx - rx + 8)
    for i, ch in enumerate(("kPPk", "kPPk", ".kk.")):
        c.put(int(cy + ry - 1) + i, x, ch)


# ---------------------------------------------------------------- side view poses
def legs_cols(s, f):
    hf, hh = s["hip"]
    sw = 3 if not s.get("young") else 2
    if f in (0, 2):
        return dict(nf=(hf, hf, 0), nh=(hh, hh, 0), ff=(hf - 3, hf - 3, 0), fh=(hh + 3, hh + 3, 0))
    a, b = (sw, -sw) if f == 1 else (-sw, sw)                    # near front and far hind swing a
    return dict(nf=(hf, hf + a, 1 if a > 0 else 0), fh=(hh + 3, hh + 3 + a, 1 if a > 0 else 0),
                nh=(hh, hh + b, 1 if b > 0 else 0), ff=(hf - 3, hf - 3 + b, 1 if b > 0 else 0))


def side(s, f=0, graze=0, sleep=None, bob=0):
    """Facing right. graze 0 none, 1 or 2 head down; sleep None, 0 or 1 lying."""
    c = Cell()
    k = s["kind"]
    cx, cy, rx, ry = s["body"]
    hx, hy, hrx, hry = s["head"]
    lw = s["leg_w"]
    if sleep is not None:
        return side_sleep(s, sleep)
    top = int(cy + ry) - 1
    L = legs_cols(s, f)
    legcol = s["leg_col"]
    # far legs, then tail, then the body, then near legs
    for name in ("fh", "ff"):
        xt, xb, lift = L[name]
        c.leg(xt, top, xb, lw, s["far_col"], lift=lift)
    if s.get("tail"):
        tail_side(c, s)
    ells = body_ells(s)
    nk = s.get("neck")
    if graze:
        hy2 = 31 - hry - 0.3 - (graze - 1) * 0.0
        hx2 = hx + 1.0
        if s.get("young"):
            hy2 = min(hy2, 30 - hry + 1)
        sx, sy = s["shoulder"]
        mid = ((sx + hx2) / 2, (sy + hy2) / 2 + 0.5, 4.0, max(3.2, (hy2 - sy) / 2 + 1.6))
        parts = ells + [mid, (hx2, hy2 + (0.6 if graze == 2 else 0), hrx, hry)]
        hy_use, hx_use = hy2 + (0.6 if graze == 2 else 0), hx2
    else:
        parts = ells + ([nk] if nk else []) + [(hx, hy + bob, hrx, hry)]
        hy_use, hx_use = hy + bob, hx
    if k == "sheep":
        c.blob(ells, "3", "4", "2", "0", lt=-0.3, st=0.55)
        # bumpy wool highlights
        for (x, y, r1, r2) in s.get("wool", [])[:3]:
            c.inner(y - r2 + 1.5, x - 1, "5")
            c.inner(y - r2 + 1.5, x, "5")
        # head, own blob (cream)
        hh = [(hx_use, hy_use, hrx, hry)]
        if graze:
            sx, sy = s["shoulder"]
            hh.append(((sx + hx_use) / 2 + 1.5, (sy + hy_use) / 2 + 1, 2.6, 2.6))
        c.blob(hh, "w", "W", "v", "k", lt=-0.55, st=0.6)
    else:
        c.blob(parts)
    if s.get("shorn"):
        pass
    for name in ("nh", "nf"):
        xt, xb, lift = L[name]
        c.leg(xt, top, xb, lw, legcol, lift=lift, out="0" if legcol == "3" else "k")
    if k == "sheep":
        pass
    if s.get("udder"):
        udder_side(c, s)
    head_side(c, s, hx_use, hy_use, graze)
    return c


def side_sleep(s, breathe):
    c = Cell()
    k = s["kind"]
    cx, cy, rx, ry = s["body"]
    hx, hy, hrx, hry = s["head"]
    young = s.get("young")
    lyr = ry * 0.95 + (0.9 if k != "sheep" else 0.6)
    bcy = 30.2 - lyr
    if breathe:
        lyr += 0.5
        bcy -= 0.25
    if k == "sheep" and s.get("wool"):
        ells = [(x, 30.5 - (31 - y) * 0.62 + (-0.5 if breathe else 0) - 0.0, rx_ * 1.0, ry_ * 0.82 + (0.5 if breathe else 0))
                for x, y, rx_, ry_ in s["wool"]]
        # lower the cloud so its belly lies on row 30
        low = max(y + r for _, y, _, r in ells)
        ells = [(x, y - (low - 30.5), a, b) for x, y, a, b in ells]
        c.blob(ells, "3", "4", "2", "0", lt=-0.3, st=0.55)
    else:
        ells = [(cx, bcy, rx * 0.98, lyr)]
        c.blob(ells)
    hh_y = 30 - hry + 0.4
    hh_x = hx + 0.5
    if k == "goat":
        hh_y = 29.5 - hry
    head = [(hh_x, hh_y, hrx, hry)]
    sx, sy = s["shoulder"]
    nk = ((sx + hh_x) / 2, (bcy + hh_y) / 2, 3.2, 3)
    if k == "sheep":
        c.blob([(hh_x, hh_y, hrx, hry), nk], "w", "W", "v", "k", lt=-0.55, st=0.6)
    else:
        c.blob(ells + [nk] + head)
    # folded front leg and hoof on the ground
    lx = int(sx - 4)
    for i, ch in enumerate(("0330", "0HH0", "kkkk")):
        c.put(28 + i - (1 if k == "pig" else 0) if False else 28 + i, lx, ch if k != "sheep" else ch.replace("3", "D"))
    head_side(c, s, hh_x, hh_y)
    if s.get("udder"):
        pass
    return c


# ---------------------------------------------------------------- front and back views
def front_legs(c, s, f, back=False):
    fr = s["front"]
    cxx = 16
    lx, lw, top = fr["lx"], fr["lw"], fr["top"]
    col = s["leg_col"]
    out = "0" if col == "3" else "k"
    lift = (f == 1, f == 3)
    for i, sgn in enumerate((-1, 1)):
        x = int(round(cxx + sgn * lx))
        c.leg(x, top, x, lw, col, lift=2 if lift[i] else 0, out=out) if False else \
            c.leg(x, top, x, lw, col, lift=1 if lift[i] else 0, out=out)


def head_front(c, s, hy, graze=False):
    k = s["kind"]
    fr = s["front"]
    hrx, hry = fr["head"][2], fr["head"][3]
    hx = 16
    young = s.get("young")
    if k in ("cow", "goat", "pig"):
        c.px(hy - 1, hx - 2, "k")
        c.px(hy - 1, hx + 1, "k")
    else:
        c.px(hy - 1, hx - 2, "k")
        c.px(hy - 1, hx + 1, "k")
    if k == "cow":
        for r in range(int(hy + 1), int(hy + hry)):
            for col in range(hx - 2, hx + 2):
                c.inner(r, col, "P")
        c.px(hy + 1, hx - 1, "p")
        c.px(hy + 1, hx, "p")
        for side_ in (-1, 1):                                    # ears out sideways
            ex = hx + side_ * (hrx + 1)
            c.put(hy - 2, ex - (1 if side_ < 0 else 0), "0P" if side_ < 0 else "P0")
            c.put(hy - 3, ex - (1 if side_ < 0 else 0), "00")
        if s.get("horns"):
            for side_ in (-1, 1):
                c.put(hy - hry - 1, hx + side_ * 3, "kW" if side_ < 0 else "Wk")
                c.put(hy - hry - 2, hx + side_ * 4 + (0 if side_ > 0 else 0), "W")
    elif k == "goat":
        for r in range(int(hy + 2), int(hy + hry)):
            c.inner(r, hx - 1, "v")
            c.inner(r, hx, "v")
        c.put(hy + hry, hx - 1, "kw")
        c.put(hy + hry + 1, hx - 1, "kw" if not young else "")
        for side_ in (-1, 1):
            c.put(hy - 2, hx + side_ * (hrx + 1), "003" if side_ < 0 else "300")
        if s.get("horns"):
            for side_ in (-1, 1):
                c.put(hy - hry - 1, hx + side_ * 2, "kW" if side_ < 0 else "Wk")
                c.put(hy - hry - 2, hx + side_ * 3, "W")
                c.put(hy - hry - 3, hx + side_ * 3, "W")
    elif k == "pig":
        for r in range(int(hy + 1), int(hy + 4)):
            for col in range(hx - 2, hx + 2):
                c.px(r, col, "P")
        for col in range(hx - 3, hx + 3):
            c.px(hy + 4, col, "k")
            c.px(hy, col, "k") if col in (hx - 3, hx + 2) else None
        c.px(hy + 2, hx - 1, "p")
        c.px(hy + 2, hx, "p")
        for side_ in (-1, 1):
            c.put(hy - hry, hx + side_ * 3 - (1 if side_ < 0 else 0), "0P0" if side_ > 0 else "0P0")
            c.put(hy - hry + 1, hx + side_ * 3 - (1 if side_ < 0 else 0), "000")
    elif k == "sheep":
        c.px(hy + 1, hx - 1, "P")
        c.px(hy + 1, hx, "P")
        for side_ in (-1, 1):
            c.put(hy - 1, hx + side_ * (hrx + 1), "khh" if side_ > 0 else "hhk")


def front(s, f=0, graze=0, back=False):
    c = Cell()
    k = s["kind"]
    fr = s["front"]
    ccx, ccy, crx, cry = fr["chest"]
    hcx, hcy, hrx, hry = fr["head"]
    front_legs(c, s, f)
    col = dict()
    if k == "sheep" and not s.get("shorn"):
        ells = [(ccx - crx * 0.45, ccy + 0.6, crx * 0.6, cry * 0.92), (ccx + crx * 0.45, ccy + 0.6, crx * 0.6, cry * 0.92),
                (ccx, ccy - 1.2, crx * 0.75, cry * 0.88)]
        c.blob(ells, "3", "4", "2", "0", lt=-0.3, st=0.55)
    else:
        c.blob([(ccx, ccy, crx, cry)])
    if graze:
        hcy2 = fr["top"] + 4 + (graze - 1) * 0.0 + (0.8 if graze == 2 else 0)
        hcy2 = min(hcy2, 31 - hry - 0.5)
    else:
        hcy2 = hcy
    if back:
        # rump: head only peeks above the body, tail hangs down the middle
        c.blob([(hcx, ccy - cry + 1.2, hrx * 0.75, hry * 0.55)]) if False else None
        c.blob([(ccx, ccy, crx, cry), (hcx, ccy - cry + 0.6, hrx * 0.7, hry * 0.5)])
        for sgn in (-1, 1):
            c.put(int(ccy - cry) - 0 + 1, int(hcx + sgn * (hrx * 0.7)) - (1 if sgn < 0 else 0), "00") if False else None
        tl = {"cow": "long", "goat": "up", "pig": "curl", "sheep": None}[k] if not s.get("shorn") else "stub"
        if k == "cow" or (k == "goat" and False):
            for r in range(int(ccy - 1), int(ccy + 6)):
                c.put(r, 15, "03" if r % 2 else "30")
            c.put(int(ccy + 6), 15, "kH")
        elif k == "goat":
            c.put(int(ccy - 2), 15, "030")
            c.put(int(ccy - 3), 15, "00")
        elif k == "pig":
            c.put(int(ccy - 1), 15, "00")
            c.put(int(ccy - 2), 14, "030")
            c.put(int(ccy - 3), 15, "00")
        elif s.get("shorn"):
            c.put(int(ccy), 15, "03")
        if k == "cow" and s.get("udder") is None:
            pass
        # ears and horns on top
        if k == "cow":
            for sgn in (-1, 1):
                c.put(int(ccy - cry), int(hcx + sgn * 4) - (1 if sgn < 0 else 0), "0P" if sgn < 0 else "P0")
        if s.get("horns"):
            for sgn in (-1, 1):
                c.put(int(ccy - cry) - 1, int(hcx + sgn * 2), "W")
        return c
    c.blob([(ccx, ccy, crx, cry), (hcx, hcy2, hrx, hry)]) if False else None
    c.blob([(hcx, hcy2, hrx, hry)], **coat_chars(s)) if k == "sheep" else c.blob([(hcx, hcy2, hrx, hry)])
    if k == "sheep" and not s.get("shorn"):
        # wool cap above the face
        c.blob([(hcx, hcy2 - hry + 0.3, hrx + 1.2, 2.2)], "3", "4", "2", "0", lt=-0.3, st=0.55)
    head_front(c, s, hcy2, graze)
    return c


# ================================================================ sheet
def sheet(key):
    s = S[key]
    out = np.zeros((5 * N, 4 * N), np.uint8)

    def place(cell, row, col):
        out[row * N:(row + 1) * N, col * N:(col + 1) * N] = cell.a

    for f in range(4):
        place(front(s, f), 0, f)
        place(side(s, f), 1, f)
        place(front(s, f, back=True), 2, f)
    for f in range(2):
        place(front(s, 0, graze=f + 1), 3, f)
        place(side(s, 0, graze=f + 1), 3, 2 + f)
        place(side(s, sleep=f), 4, f)
    return out


def main():
    if FROZEN:
        sys.exit("barn-seed is FROZEN: art-source/animals/*.png carry the shape pass and are the "
                 "source; it refuses to run")
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    for name, key in SHEETS.items():
        px.write_indexed(sheet(key), os.path.join(a.out, f"{name}.png"))
    print(f"barn-seed: wrote {len(SHEETS)} sheets (128 by 160) to {a.out}")


if __name__ == "__main__":
    main()
