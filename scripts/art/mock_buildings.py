#!/usr/bin/env python3
"""Brimmer building mock-ups (note 126, MB1). Rough mock-ups to judge a direction: no seeds,
no shape pass, no sheet export, no game change.

Draws, from the game's own ramps on the `home` palette, into art-source/build/mock/buildings/:
  burrow kit parts (kit.png), three plain burrows (6 by 5 tiles) and five shopfronts before a
  burrow (store, smithy, hatter 10 by 8; inn, sawmill 14 by 10), then the review sheets in
  art-source/build/review/ (mb1-brimmer-set-1x, mb1-brimmer-set-3x, mb1-street-3x).
Every sprite is anchored at its bottom edge: the bottom row is the lot's south edge, so a
shopfront's door stands on the last tile row. Canvases are the footprint plus height.

    python3 scripts/art/mock_buildings.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

OUT = os.path.join(ROOT, "art-source", "build", "mock", "buildings")
REVIEW = os.path.join(ROOT, "art-source", "build", "review")
I = px.INDEX_OF
PAL = px.variant_palette("home")


class C:
    """An indexed canvas with a few drawing primitives."""

    def __init__(self, w, h, seed=1):
        self.w, self.h = w, h
        self.a = np.zeros((h, w), np.uint8)
        self.rng = np.random.default_rng(seed)

    def put(self, x, y, r, s):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[y, x] = I[(r, s)]

    def ramp_at(self, x, y):
        if not (0 <= x < self.w and 0 <= y < self.h) or self.a[y, x] == 0:
            return None
        return px.RAMP_OF[self.a[y, x]]

    def rect(self, x0, y0, x1, y1, r, s):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, r, s)

    def box(self, x0, y0, x1, y1, fill, edge=None, hi=None):
        self.rect(x0, y0, x1, y1, *fill)
        if edge:
            for x in range(x0, x1 + 1):
                self.put(x, y0, *edge)
                self.put(x, y1, *edge)
            for y in range(y0, y1 + 1):
                self.put(x0, y, *edge)
                self.put(x1, y, *edge)
        if hi:
            for x in range(x0 + 1, x1):
                self.put(x, y0 + 1, *hi)

    def disc(self, cx, cy, rad, r, s):
        for y in range(int(cy - rad) - 1, int(cy + rad) + 2):
            for x in range(int(cx - rad) - 1, int(cx + rad) + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad + rad * 0.6:
                    self.put(x, y, r, s)

    def ring(self, cx, cy, rad, r, s):
        for y in range(int(cy - rad) - 1, int(cy + rad) + 2):
            for x in range(int(cx - rad) - 1, int(cx + rad) + 2):
                d = (x - cx) ** 2 + (y - cy) ** 2
                if rad * rad - rad * 1.4 <= d <= rad * rad + rad * 0.6:
                    self.put(x, y, r, s)

    def line(self, x0, y0, x1, y1, r, s):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            self.put(round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n), r, s)

    def tex(self, x0, y0, x1, y1, r, steps):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, r, int(self.rng.choice(steps)))

    def planks(self, x0, y0, x1, y1, r, body, hi, lo, pitch=4, vertical=False):
        """Boards: a lit edge, a body, a dark joint; a few knots."""
        n = (x1 - x0 + 1) if vertical else (y1 - y0 + 1)
        for k in range(n):
            m = k % pitch
            s = lo if m == pitch - 1 else hi if m == 0 else body
            for j in range((y1 - y0 + 1) if vertical else (x1 - x0 + 1)):
                x, y = (x0 + k, y0 + j) if vertical else (x0 + j, y0 + k)
                self.put(x, y, r, s)
        for _ in range(max(1, (x1 - x0) * (y1 - y0) // 500)):
            self.put(int(self.rng.integers(x0, x1 + 1)), int(self.rng.integers(y0, y1 + 1)), r, lo)

    def masonry(self, x0, y0, x1, y1, ch=5, r="stone"):
        y = y0
        row = 0
        while y <= y1:
            x = x0 - (4 if row % 2 else 0)
            while x <= x1:
                bw = int(self.rng.integers(7, 12))
                base = int(self.rng.choice([2, 3, 3, 2]))
                for yy in range(y, min(y + ch, y1 + 1)):
                    for xx in range(max(x, x0), min(x + bw, x1 + 1)):
                        s = base
                        if xx == x or yy == y + ch - 1:
                            s = 1
                        elif yy == y:
                            s = min(base + 1, 4)
                        self.put(xx, yy, r, s)
                x += bw
            y += ch
            row += 1

    def outline(self):
        """One pixel round the silhouette in the darkest step of the neighbouring ramp."""
        a = self.a
        add = []
        for y in range(self.h):
            for x in range(self.w):
                if a[y, x]:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < self.w and 0 <= yy < self.h and a[yy, xx]:
                        add.append((x, y, px.RAMP_OF[a[yy, xx]]))
                        break
        for x, y, r in add:
            self.put(x, y, r, 0)


# ---- kit parts ------------------------------------------------------------------------
def door_round(c, cx, base, body, hi, lo, frame=("timber", 2)):
    """A round topped plank door 21 wide and 25 tall: plank, iron hinge bands, a ring."""
    R = 10
    cy = base - 14
    top = cy - R

    def inside(x, y, rr):
        return abs(x - cx) <= rr and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr + rr * 0.6)

    for y in range(top - 3, base + 1):
        for x in range(cx - R - 3, cx + R + 4):
            if inside(x, y, R + 2):
                c.put(x, y, "timber", 0)
            if inside(x, y, R + 1):
                c.put(x, y, "timber", frame[1] if x > cx - R else 3)
    for y in range(top, base + 1):
        for x in range(cx - R, cx + R + 1):
            if inside(x, y, R):
                k = (x - (cx - R)) % 5
                s = lo if k == 4 else hi if k == 0 else body
                c.put(x, y, body[0] if False else "paint" if False else s[0], s[1]) if isinstance(s, tuple) else None
    # hinge bands (iron) and rivets
    for yy in (cy - 4, cy + 7):
        for x in range(cx - R, cx - 2):
            if inside(x, yy, R):
                c.put(x, yy, "stone", 1)
                c.put(x, yy + 1, "stone", 0)
        c.put(cx - R + 1, yy, "stone", 3)
        c.put(cx - 4, yy, "stone", 3)
    # the ring pull
    c.ring(cx + 5, cy + 3, 2.4, "stone", 4)
    c.put(cx + 5, cy + 1, "stone", 0)
    # the step
    c.rect(cx - R - 2, base + 1, cx + R + 2, base + 2, "stone", 3)
    c.rect(cx - R - 2, base + 3, cx + R + 2, base + 3, "stone", 1)


def hat(c, cx, by, w, body, hi, kind="round", band=None):
    """A hat standing on (cx, by): body and hi are (ramp, step). Kinds: round, wide, toque,
    cap, top."""
    h = max(3, int(w * 0.5))
    cw = max(3, int(w * 0.55))
    if kind == "wide":
        h = max(3, int(w * 0.32))
        cw = max(3, int(w * 0.5))
    if kind == "toque":
        h = int(w * 0.7)
        cw = int(w * 0.75)
    if kind == "top":
        h = int(w * 0.85)
        cw = int(w * 0.5)
    if kind == "cap":
        h = max(3, int(w * 0.38))
        cw = int(w * 0.7)
    brim_w = w if kind != "toque" else cw
    br, bs = body
    for x in range(cx - brim_w // 2, cx + brim_w // 2 + 1):
        c.put(x, by, br, 0)
        c.put(x, by - 1, br, bs)
    if kind == "cap":  # the peak
        for x in range(cx + cw // 2, cx + cw // 2 + w // 3):
            c.put(x, by - 1, br, bs)
            c.put(x, by, br, 0)
    for y in range(by - 1 - h, by - 1):
        rr = 1 if (kind in ("round", "cap") and y == by - 2 - h) else 0
        for x in range(cx - cw // 2 + rr, cx + cw // 2 + 1 - rr):
            c.put(x, y, br, bs)
        c.put(cx - cw // 2 + 1, y, *hi)
        c.put(cx - cw // 2 + rr - 1 + (0 if rr else 0), y, br, 0)
        c.put(cx + cw // 2 + 1 - rr, y, br, 0)
    for x in range(cx - cw // 2 + 1, cx + cw // 2 + 1):
        c.put(x, by - 2 - h, br, 0)
    if kind == "toque":
        for x in range(cx - cw // 2 + 1, cx + cw // 2 + 1):
            c.put(x, by - 2 - h, *hi)
    if band:
        for x in range(cx - cw // 2, cx + cw // 2 + 1):
            c.put(x, by - 2, *band)


def hat_peg(c, x, y, col):
    """A peg stuck in the wall with a small round hat hung on it."""
    c.rect(x, y, x + 2, y, "post", 1)
    c.put(x + 2, y + 1, "post", 3)
    hat(c, x + 2, y + 6, 7, ("cloth", col), ("cloth", min(col + 1, 5)), "round", ("linen", 3))


def window_round(c, cx, cy, r=5, flower_box=None):
    c.disc(cx, cy, r + 1.4, "stone", 0)
    c.disc(cx, cy, r + 0.6, "stone", 3)
    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r + 0.6) ** 2 and (x - cx) + (y - cy) < -r:
                c.put(x, y, "stone", 4)
    c.disc(cx, cy, r - 1.2, "glass", 1)
    for k in range(-1, 2):
        c.put(cx - 2 + k, cy - 2, "glass", 3)
    c.rect(cx - r + 2, cy, cx + r - 2, cy, "timber", 1)
    c.rect(cx, cy - r + 2, cx, cy + r - 2, "timber", 1)
    c.rect(cx - r - 1, cy + r + 1, cx + r + 1, cy + r + 1, "stone", 2)
    if flower_box:
        flower_boxes(c, cx - r - 1, cy + r + 2, 2 * r + 3, flower_box)


def flower_boxes(c, x, y, w, cols):
    c.box(x, y + 2, x + w - 1, y + 4, ("post", 3), ("post", 1))
    for k in range(w):
        col = cols[k % len(cols)]
        c.put(x + k, y + 1, "leaf", 4)
        if k % 2 == 0:
            c.put(x + k, y, *col)


def chimney(c, x, top, bot, w=9, smoke=True, cap_extra=1):
    c.masonry(x, top + 3, x + w - 1, bot, ch=4)
    for y in range(top + 3, bot + 1):
        c.put(x + w - 1, y, "stone", 1)
        c.put(x + w - 2, y, "stone", 2)
    c.rect(x - cap_extra, top, x + w - 1 + cap_extra, top + 2, "stone", 4)
    c.rect(x - cap_extra, top + 2, x + w - 1 + cap_extra, top + 2, "stone", 2)
    c.rect(x + 2, top, x + w - 3, top, "stone", 0)
    if smoke:
        for k in range(5):
            c.put(x + w // 2 + int(math.sin(k) * 2), top - 2 - k * 2, "linen", 3 if k < 3 else 2)
            c.put(x + w // 2 + int(math.sin(k) * 2) + 1, top - 2 - k * 2, "linen", 2)


def crate(c, x, y, w, h):
    c.box(x, y, x + w - 1, y + h - 1, ("post", 3), ("post", 1), ("post", 4))
    c.line(x + 1, y + 1, x + w - 2, y + h - 2, "post", 2)
    c.line(x + 1, y + h - 2, x + w - 2, y + 1, "post", 2)


def sack(c, x, y, w, h, r="cream", s=3):
    for yy in range(h):
        t = yy / max(h - 1, 1)
        half = (w / 2) * (0.45 + 0.55 * math.sin(min(1, t * 1.15) * math.pi / 2 + 0.2))
        for xx in range(w):
            if abs(xx - (w - 1) / 2) <= half:
                c.put(x + xx, y + yy, r, s)
    for yy in range(h):
        for xx in range(w):
            if c.ramp_at(x + xx, y + yy) == r:
                edge = (xx == 0 or c.ramp_at(x + xx - 1, y + yy) != r or yy == h - 1)
                if edge:
                    c.put(x + xx, y + yy, r, 1)
                elif xx > w * 0.62:
                    c.put(x + xx, y + yy, r, s - 1)
    c.put(x + w // 2, y + 1, r, 1)


def barrel(c, x, y, w, h):
    for yy in range(h):
        bulge = 1 if 0 < yy < h - 1 and (yy % 3 != 2) else 0
        for xx in range(-bulge, w + bulge):
            s = 4 if xx < w * 0.3 else 3 if xx < w * 0.7 else 2
            c.put(x + xx, y + yy, "post", s)
        c.put(x - bulge, y + yy, "post", 1)
        c.put(x + w - 1 + bulge, y + yy, "post", 1)
    for yy in (y + 2, y + h - 3):
        c.rect(x - 1, yy, x + w, yy, "stone", 2)
    c.rect(x, y, x + w - 1, y, "post", 1)


def bench(c, x, y, w, seat=("post", 4)):
    c.rect(x, y, x + w - 1, y + 2, *seat)
    c.rect(x, y + 3, x + w - 1, y + 3, "post", 1)
    for lx in (x + 2, x + w - 4):
        c.rect(lx, y + 4, lx + 1, y + 8, "post", 2)
        c.rect(lx, y + 9, lx + 1, y + 9, "post", 0)
    for xx in range(x, x + w):
        c.put(xx, y + 10, "grass", 1)


def anvil(c, x, y):
    c.rect(x + 1, y + 7, x + 11, y + 8, "stone", 1)  # foot
    c.rect(x + 4, y + 4, x + 8, y + 6, "stone", 2)  # waist
    c.rect(x, y, x + 13, y + 3, "stone", 3)  # face and horn
    c.rect(x, y, x + 12, y, "stone", 4)
    c.rect(x + 12, y + 1, x + 14, y + 2, "stone", 2)
    c.rect(x - 1, y + 9, x + 12, y + 9, "post", 1)
    c.rect(x + 1, y + 9, x + 10, y + 14, "post", 2)  # stump
    c.rect(x + 1, y + 9, x + 3, y + 14, "post", 3)


def logs_end(c, cx, cy, r=4, step=3):
    c.disc(cx, cy, r, "bark", 3)
    c.disc(cx, cy, r - 1.2, "dirt", 3)
    c.ring(cx, cy, max(1, r - 2.4), "dirt", 2)
    c.put(cx, cy, "dirt", 1)


def shingles(c, x0, x1, y0, y1, ramp, light, mid, dark, scallop=6):
    """A roof slope seen from the front: courses of shingles, lit toward the top."""
    rows = y1 - y0 + 1
    for k in range(rows):
        y = y0 + k
        off = (k // 3 % 2) * (scallop // 2)
        for x in range(x0, x1 + 1):
            s = mid if (k % 3) else light
            if k % 3 == 2:
                s = dark if (x + off) % scallop in (0, 1) else mid
            elif (x + off) % scallop == 0:
                s = dark
            c.put(x, y, ramp, s)
    for x in range(x0, x1 + 1):
        c.put(x, y1, ramp, 0)


def grass_ground(w, h, seed=3):
    r = np.random.default_rng(seed)
    a = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            s = 2 if r.random() < 0.85 else 3
            a[y, x] = I[("grass", s)]
    for _ in range(w * h // 60):
        x, y = int(r.integers(0, w)), int(r.integers(0, h))
        a[y, x] = I[("grass", 3)]
        if x + 1 < w:
            a[y, x + 1] = I[("grass", 3)]
    for _ in range(w * h // 700):
        x, y = int(r.integers(0, w)), int(r.integers(0, h))
        a[y, x] = I[("bloom", int(r.choice([1, 2])))]
    return a


def mound(c, cx, half, top, shoulder, face_top, base, footing=True, windows=()):
    """A turf mound: a loaf with a rounded top, a soil face under a scalloped lip, a stone
    footing. Lit from the upper left; a darker rim."""
    h, w = c.h, c.w
    mask = np.zeros((h, w), bool)
    for y in range(top, base + 1):
        hw = half * math.sqrt(max(0, 1 - ((shoulder - y) / (shoulder - top)) ** 2)) if y < shoulder else half
        for x in range(int(cx - hw), int(cx + hw) + 1):
            if 0 <= x < w:
                mask[y, x] = True
    dist = np.zeros((h, w), int)
    cur = mask.copy()
    for k in range(1, 6):
        er = cur.copy()
        er[1:, :] &= cur[:-1, :]
        er[:-1, :] &= cur[1:, :]
        er[:, 1:] &= cur[:, :-1]
        er[:, :-1] &= cur[:, 1:]
        dist[cur & ~er] = k
        cur = er
    dist[cur] = 6
    rng = c.rng
    lip = {}
    for x in range(w):
        lip[x] = face_top + int(round(2 * math.sin(x * 0.37) + rng.integers(-1, 2)))
    for y in range(top, base + 1):
        for x in range(w):
            if not mask[y, x]:
                continue
            if y < lip[x]:
                d = 0.6 * (x - cx) / half + 0.7 * (y - top) / max(1, face_top - top)
                s = 5 if d < -0.15 else 4 if d < 0.25 else 3
                if rng.random() < 0.12:
                    s = max(2, min(5, s + int(rng.choice([-1, 1]))))
                if dist[y, x] <= 2:
                    s = 2 if dist[y, x] == 2 or (x + y) % 2 else 1
                if lip[x] - y <= 2:
                    s = min(s, 2)
                c.put(x, y, "turf", s)
                if rng.random() < 0.05:
                    c.put(x, y, "turf", 6)
                if rng.random() < 0.012:
                    c.put(x, y, "bloom", int(rng.choice([1, 2])))
            else:
                k = y - lip[x]
                s = 1 if k < 2 else 3 if (x < cx and rng.random() < 0.7) else 2
                if rng.random() < 0.18:
                    s = int(rng.choice([2, 3]))
                c.put(x, y, "dirt", s)
    if footing:
        c.masonry(int(cx - half) + 1, base - 5, int(cx + half) - 1, base, ch=3)
    for (wx, wy) in windows:
        window_round(c, wx, wy)
    return mask


# ---- plain burrows (6 by 5 tiles: canvas 112 by 104, footprint bottom 96 by 80) -----------
BW, BH = 112, 104


def burrow_base(seed, door_col, chim_x, win=True):
    c = C(BW, BH, seed)
    c.rect(0, 0, 0, 0, "grass", 3)
    c.a[:] = 0
    mound(c, 56, 49, 14, 50, 60, 85, windows=[])
    if win:
        window_round(c, 24, 70)
        window_round(c, 88, 70)
    chimney(c, chim_x, 3, 36)
    door_round(c, 56, 85, *door_col)
    return c


def door_cols(ramp, body, hi, lo):
    return (((ramp, body)), ((ramp, hi)), ((ramp, lo)))


def fix_door():
    pass


def gardener():
    c = C(BW, BH, 11)
    mound(c, 56, 49, 14, 50, 60, 84, windows=[])
    window_round(c, 24, 70, flower_box=[("cloth", 4), ("gold", 3), ("linen", 4)])
    window_round(c, 88, 70, flower_box=[("azure", 3), ("cloth", 4), ("gold", 3)])
    chimney(c, 76, 4, 36)
    door_round(c, 56, 84, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    hat_peg(c, 70, 66, 2)
    # vegetable patch in front of the left window: three tilled rows with crops
    for k in range(3):
        y = 90 + k * 4
        c.rect(6, y, 34, y + 2, "soil", 3)
        c.rect(6, y + 2, 34, y + 2, "soil", 1)
        for x in range(8, 34, 5):
            c.put(x, y - 1, "crop", 4)
            c.put(x + 1, y - 1, "crop", 3)
            c.put(x, y, "crop", 2)
    # bench by the door on the right, a watering can
    bench(c, 72, 86, 24)
    c.rect(100, 92, 104, 96, "stone", 3)
    c.rect(100, 92, 104, 92, "stone", 4)
    c.line(105, 93, 108, 90, "stone", 2)
    # a stepping path
    for k in range(4):
        c.rect(52 + (k % 2) * 4, 90 + k * 3, 60 + (k % 2) * 4, 91 + k * 3, "stone", 3)
    c.outline()
    return c


def retired():
    c = C(BW, BH, 12)
    mound(c, 56, 49, 14, 50, 60, 84, windows=[])
    window_round(c, 20, 70)
    window_round(c, 92, 70)
    chimney(c, 30, 4, 36)
    door_round(c, 56, 84, ("azure", 2), ("azure", 3), ("azure", 1))
    hat_peg(c, 74, 70, 1)
    # the porch: two posts, a shingle canopy
    for px_ in (37, 75):
        c.rect(px_, 62, px_ + 2, 88, "post", 3)
        c.rect(px_, 62, px_, 88, "post", 4)
        c.rect(px_ + 2, 62, px_ + 2, 88, "post", 1)
    shingles(c, 32, 82, 52, 62, "roof", 4, 3, 2)
    c.rect(32, 63, 82, 64, "post", 2)
    c.rect(32, 63, 82, 63, "post", 4)
    c.rect(36, 88, 80, 92, "post", 3)  # the deck
    c.rect(36, 88, 80, 88, "post", 4)
    c.rect(36, 92, 80, 92, "post", 1)
    # two rocking chairs
    for x in (40, 68):
        c.rect(x + 1, 74, x + 2, 86, "post", 2)
        c.rect(x + 1, 74, x + 1, 86, "post", 3)
        c.rect(x + 2, 83, x + 10, 84, "post", 3)
        c.rect(x + 10, 74, x + 10, 84, "post", 2)
        c.line(x - 1, 90, x + 4, 92, "post", 1)
        c.line(x + 4, 92, x + 10, 92, "post", 1)
        c.line(x + 10, 92, x + 13, 89, "post", 1)
        c.rect(x + 2, 80, x + 8, 82, "cloth", 3)
    # a washing line to the right with hung linen
    c.rect(90, 80, 91, 102, "post", 2)
    c.rect(108, 80, 109, 102, "post", 2)
    c.line(91, 81, 108, 83, "stone", 3)
    for x, col in ((94, ("linen", 4)), (99, ("cloth", 3)), (104, ("linen", 3))):
        c.rect(x, 83, x + 3, 91, *col)
        c.rect(x, 83, x + 3, 83, "linen", 2)
        c.rect(x + 3, 84, x + 3, 91, col[0], max(1, col[1] - 2))
    c.outline()
    return c


def young():
    c = C(BW, BH, 13)
    mound(c, 48, 42, 14, 50, 60, 84, windows=[])
    window_round(c, 20, 70)
    window_round(c, 74, 70)
    chimney(c, 58, 4, 36)
    door_round(c, 46, 84, ("gold", 3), ("gold", 4), ("gold", 1))
    hat_peg(c, 60, 66, 3)
    # lean-to shed on the right: back wall, sloped shingle roof, open front
    c.rect(86, 56, 108, 90, "post", 1)
    c.planks(88, 62, 108, 90, "siding", 4, 5, 3)
    shingles(c, 84, 110, 50, 62, "shingle", 5, 4, 2)
    c.rect(86, 62, 109, 63, "post", 1)
    c.rect(88, 70, 104, 88, "wall", 0)  # a dark open bay
    c.rect(88, 70, 104, 71, "post", 1)
    c.line(92, 88, 92, 74, "stone", 3)  # a tool leaning inside: spade
    c.rect(91, 72, 93, 74, "stone", 4)
    c.line(98, 88, 100, 74, "post", 3)
    c.rect(98, 72, 102, 73, "stone", 3)
    # hand cart in front: bed, two spoked wheels, handles
    c.box(60, 86, 82, 92, ("post", 3), ("post", 1), ("post", 4))
    c.line(60, 90, 50, 94, "post", 2)
    c.line(60, 91, 50, 95, "post", 2)
    for wx in (66, 78):
        c.disc(wx, 96, 4, "post", 1)
        c.disc(wx, 96, 2.5, "post", 3)
        c.put(wx, 96, "stone", 3)
    for x in (62, 69):
        c.rect(x, 84, x + 5, 86, "crop", 3)
    # crates stacked at the shed
    crate(c, 86, 90, 10, 9)
    crate(c, 97, 90, 10, 9)
    crate(c, 91, 82, 10, 8)
    c.outline()
    return c


# ---- shopfronts ------------------------------------------------------------------------
def shop_canvas(tw, th, extra, seed):
    w, h = tw * 16 + 16, th * 16 + extra
    return C(w, h, seed)


def front_door(c, x, base, w, hgt, body, hi, lo, glass_top=True):
    c.rect(x - 2, base - hgt - 2, x + w + 1, base, "post", 0)
    c.rect(x - 1, base - hgt - 1, x + w, base, "post", 2)
    c.planks(x, base - hgt, x + w - 1, base, body[0], body[1], hi[1], lo[1], pitch=4, vertical=True)
    if glass_top:
        c.rect(x + 2, base - hgt + 3, x + w - 3, base - hgt + 9, "glass", 1)
        c.rect(x + 2, base - hgt + 3, x + w - 3, base - hgt + 3, "glass", 3)
        c.rect(x + w // 2, base - hgt + 3, x + w // 2, base - hgt + 9, "post", 1)
    c.rect(x + w - 5, base - hgt // 2, x + w - 4, base - hgt // 2 + 1, "gold", 3)
    c.rect(x - 2, base + 0, x + w + 1, base, "stone", 2)


def awning(c, x0, x1, y0, depth, cols, scallop=True):
    """A striped awning slope: stripes 6 wide, a scalloped valance."""
    for y in range(y0, y0 + depth):
        sh = 0 if y < y0 + depth - 1 else 0
        for x in range(x0, x1 + 1):
            stripe = ((x - x0) // 6) % len(cols)
            r, s = cols[stripe]
            if y == y0:
                s = min(s + 1, 5 if r == "cloth" else 4)
            elif y >= y0 + depth - 2:
                s = max(1, s - 1)
            c.put(x, y, r, s)
    for x in range(x0, x1 + 1):
        stripe = ((x - x0) // 6) % len(cols)
        r, s = cols[stripe]
        o = (x - x0) % 6
        drop = 2 if 1 <= o <= 4 else 1
        for k in range(drop):
            c.put(x, y0 + depth + k, r, s if k < drop - 1 else max(1, s - 2))
        c.put(x, y0 + depth + drop, r, 0)


def bracket_sign(c, x, y, hat_kind, body, hi, w=16, band=None):
    """A hat shaped trade sign hung from an iron bracket on the wall."""
    c.rect(x - 14, y, x + 1, y, "stone", 1)
    c.rect(x - 14, y - 1, x - 14, y + 3, "stone", 1)
    c.line(x - 14, y + 3, x - 2, y, "stone", 2)
    c.put(x - 6, y + 1, "stone", 1)
    c.put(x - 6, y + 2, "stone", 1)
    hat(c, x - 6, y + 3 + int(w * 0.9), w, body, hi, hat_kind, band)


def bay_goods(c, x0, y0, x1, y1):
    """A shop window with two shelves of goods."""
    c.rect(x0, y0, x1, y1, "glass", 1)
    for y in range(y0, y1 + 1, 3):
        for x in range(x0, x1 + 1):
            if (x + y) % 5 == 0:
                c.put(x, y, "glass", 2)
    mid = (y0 + y1) // 2
    for sy in (mid - 1, y1 - 1):
        c.rect(x0, sy + 1, x1, sy + 1, "post", 3)
        c.rect(x0, sy + 2, x1, sy + 2, "post", 1)
        cols = [("fruit", 3), ("gold", 3), ("sage", 3), ("cream", 3), ("amber", 3), ("azure", 3), ("crop", 4)]
        x = x0 + 2
        k = 0
        while x < x1 - 3:
            r, s = cols[(k * 3 + sy) % len(cols)]
            h = 4 + (k % 3)
            c.rect(x, sy - h + 1, x + 3, sy, r, s)
            c.rect(x, sy - h + 1, x + 3, sy - h + 1, r, min(s + 1, 4))
            c.rect(x + 3, sy - h + 2, x + 3, sy, r, max(1, s - 2))
            x += 5 + (k % 2)
            k += 1


def store():
    W, H = 176, 168
    c = C(W, H, 21)
    mound(c, 88, 76, 12, 50, 76, 118, footing=False)
    window_round(c, 44, 89)
    window_round(c, 132, 89)
    chimney(c, 112, 3, 40)
    x0, x1 = 8, 167
    shingles(c, x0 - 3, x1 + 3, 100, 114, "shingle", 5, 4, 3)
    c.rect(x0 - 3, 115, x1 + 3, 116, "post", 2)
    c.rect(x0 - 3, 115, x1 + 3, 115, "post", 4)
    # facade
    c.planks(x0, 117, x1, 167, "siding", 4, 5, 3, pitch=4)
    c.rect(x0, 117, x1, 120, "siding", 1)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "post", 3)
        c.rect(px_, 117, px_, 167, "post", 4)
        c.rect(px_ + 5, 117, px_ + 5, 167, "post", 1)
    # fascia sign board with a flat cap sign
    c.box(30, 123, 150, 133, ("paint", 3), ("post", 1), ("paint", 4))
    for x in range(36, 146, 8):
        c.put(x, 128, "gold", 3)
        c.put(x + 1, 128, "gold", 2)
    hat(c, 90, 134, 14, ("wool", 3), ("wool", 4), "cap", ("cloth", 3))
    # bay window on the left: sill panel, mullions, goods
    c.box(24, 136, 84, 167, ("post", 3), ("post", 1))
    c.rect(26, 138, 82, 156, "post", 1)
    bay_goods(c, 28, 140, 80, 154)
    for mx in (45, 63):
        c.rect(mx, 138, mx + 1, 156, "post", 3)
    c.rect(24, 156, 84, 157, "post", 4)
    c.planks(26, 158, 82, 166, "post", 3, 4, 1, pitch=3)
    # door
    front_door(c, 98, 166, 20, 30, ("azure", 3), ("azure", 4), ("azure", 1))
    hat_peg(c, 124, 146, 3)
    # notice board
    c.box(130, 134, 152, 156, ("post", 3), ("post", 1), ("post", 4))
    c.rect(132, 136, 150, 154, "cream", 2)
    for k, (nx, ny, nw, nh) in enumerate(((133, 137, 7, 8), (142, 138, 7, 6), (134, 147, 6, 6), (143, 146, 7, 7))):
        c.rect(nx, ny, nx + nw - 1, ny + nh - 1, "cream", 4 if k % 2 else 3)
        c.put(nx + nw // 2, ny, "fruit", 3)
        for ly in range(ny + 2, ny + nh - 1, 2):
            c.rect(nx + 1, ly, nx + nw - 2, ly, "cream", 1)
    # crates and sacks
    crate(c, 156, 152, 12, 12)
    crate(c, 150, 160, 10, 8)
    sack(c, 6, 150, 12, 17, "cream", 3)
    sack(c, 17, 154, 11, 13, "gold", 2)
    sack(c, 9, 140, 11, 11, "cream", 4)
    barrel(c, 86, 156, 9, 11)
    c.outline()
    return c


def smithy():
    W, H = 176, 168
    c = C(W, H, 22)
    mound(c, 88, 76, 12, 50, 76, 118, footing=False)
    window_round(c, 38, 89)
    window_round(c, 138, 89)
    # squat stone chimney through the turf, wide, with a glow in the throat
    chimney(c, 64, 14, 44, w=16, smoke=False, cap_extra=2)
    for k in range(7):
        c.put(72 + int(math.sin(k * 1.3) * 3), 10 - k * 2, "wool", 3 if k < 4 else 2)
        c.put(73 + int(math.sin(k * 1.3) * 3), 10 - k * 2, "wool", 2)
    x0, x1 = 8, 167
    # slab roof
    for y in range(102, 116):
        for x in range(x0 - 3, x1 + 4):
            k = (y - 102) // 4
            s = 3 if (x + k * 5) % 12 else 1
            if (y - 102) % 4 == 0:
                s = 4
            elif (y - 102) % 4 == 3:
                s = 2
            c.put(x, y, "stone", s)
    c.rect(x0 - 3, 116, x1 + 3, 116, "stone", 0)
    # stone facade
    c.masonry(x0, 117, x1, 167, ch=5)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "stone", 2)
        c.rect(px_, 117, px_, 167, "stone", 4)
    c.rect(x0, 117, x1, 119, "stone", 1)
    # the open bay: heavy lintel, dark interior, forge glow
    c.rect(34, 126, 118, 131, "post", 2)
    c.rect(34, 126, 118, 126, "post", 4)
    c.rect(34, 131, 118, 131, "post", 0)
    c.rect(37, 132, 115, 167, "wall", 0)
    for y in range(132, 168):
        for x in range(37, 116):
            if (x + y) % 4 == 0:
                c.put(x, y, "soil", 0)
    # the forge hearth at the back: a stone hood and fire
    c.rect(78, 140, 112, 167, "stone", 1)
    c.rect(80, 142, 110, 167, "stone", 2)
    c.rect(84, 152, 106, 163, "wall", 1)
    for y in range(152, 164):
        for x in range(84, 107):
            d = abs(x - 95) / 11 + (163 - y) / 14
            s = 5 if d < 0.35 else 4 if d < 0.65 else 3 if d < 0.9 else 2
            if (x + y) % 5 == 0 and s > 2:
                s -= 1
            c.put(x, y, "wall", s)
    # glow spilled on the floor
    for y in range(160, 168):
        for x in range(60, 118):
            if (x + y) % 2 == 0:
                c.put(x, y, "amber", 1)
    anvil(c, 52, 148)
    # quench tub on the right of the bay
    c.box(122, 148, 140, 166, ("post", 3), ("post", 1), ("post", 4))
    c.rect(124, 150, 138, 154, "water", 3)
    c.rect(124, 150, 138, 150, "water", 5)
    for yy in (158, 163):
        c.rect(122, yy, 140, yy, "stone", 1)
    # side door
    front_door(c, 144, 166, 14, 26, ("post", 2), ("post", 3), ("post", 1), glass_top=False)
    # ore pile and coal at the left
    for (ox, oy, k) in ((12, 160, 5), (20, 163, 4), (16, 154, 4), (26, 160, 3)):
        c.disc(ox, oy, k, "stone", 2)
        c.disc(ox - 1, oy - 1, k - 2, "stone", 3)
        c.put(ox - 2, oy - 2, "stone", 4)
    for (ox, oy) in ((14, 162), (23, 161), (19, 156)):
        c.rect(ox, oy, ox + 1, oy + 1, "amber", 3)
    for (ox, oy) in ((29, 164), (32, 166), (35, 163)):
        c.disc(ox, oy, 2, "stone", 0)
        c.put(ox - 1, oy - 1, "stone", 1)
    # sign: a leather smith's cap
    bracket_sign(c, 164, 128, "cap", ("post", 3), ("post", 4), 14, ("stone", 1))
    hat_peg(c, 124, 128, 2)
    c.outline()
    return c


def hatter():
    W, H = 176, 168
    c = C(W, H, 23)
    mound(c, 88, 76, 12, 50, 76, 118, footing=False)
    window_round(c, 44, 89)
    window_round(c, 132, 89)
    chimney(c, 108, 3, 40)
    x0, x1 = 8, 167
    shingles(c, x0 - 3, x1 + 3, 100, 114, "roof", 5, 4, 3)
    c.rect(x0 - 3, 115, x1 + 3, 116, "root", 2)
    c.rect(x0 - 3, 115, x1 + 3, 115, "root", 4)
    # bright facade: ochre plaster, plum trim
    for y in range(117, 168):
        for x in range(x0, x1 + 1):
            s = 4 if (x * 7 + y * 3) % 11 else 3
            if y < 121:
                s = 3
            c.put(x, y, "wall", s)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "root", 3)
        c.rect(px_, 117, px_, 167, "root", 4)
        c.rect(px_ + 5, 117, px_ + 5, 167, "root", 1)
    # striped awning
    awning(c, x0 + 6, x1 - 6, 120, 9, [("cloth", 3), ("linen", 3)])
    # large display window with hats on stands
    c.box(24, 138, 100, 164, ("root", 3), ("root", 1), ("root", 4))
    c.rect(27, 141, 97, 160, "glass", 1)
    for y in range(141, 161, 3):
        for x in range(27, 98):
            if (x + y) % 6 == 0:
                c.put(x, y, "glass", 2)
    c.rect(27, 160, 97, 161, "post", 3)
    stands = [(38, "round", ("cloth", 3), ("cloth", 4)), (54, "top", ("hair", 2), ("hair", 3)),
              (70, "wide", ("azure", 3), ("azure", 4)), (86, "toque", ("linen", 3), ("linen", 4))]
    for sx, kind, body, hi in stands:
        c.rect(sx, 152, sx, 159, "stone", 2)
        c.rect(sx - 3, 159, sx + 3, 159, "stone", 1)
        hat(c, sx, 152, 12, body, hi, kind, ("gold", 3))
    c.rect(26, 162, 98, 166, "root", 2)
    c.rect(98, 141, 98, 160, "root", 3)
    # door and sign
    front_door(c, 110, 166, 20, 30, ("root", 3), ("root", 4), ("root", 1))
    bracket_sign(c, 166, 133, "top", ("hair", 2), ("hair", 3), 20, ("gold", 3))
    hat_peg(c, 136, 148, 3)
    hat_peg(c, 146, 148, 4)
    # a stand of hats outside right
    c.rect(150, 156, 150, 166, "post", 2)
    hat(c, 150, 156, 11, ("gold", 3), ("gold", 4), "wide", ("cloth", 3))
    c.rect(156, 160, 156, 166, "post", 2)
    hat(c, 156, 160, 9, ("sage", 3), ("sage", 4), "round")
    # flower boxes
    flower_boxes(c, 26, 162, 36, [("cloth", 4), ("gold", 3), ("linen", 4), ("azure", 3)])
    c.outline()
    return c


def inn():
    W, H = 240, 232
    c = C(W, H, 24)
    mound(c, 120, 108, 14, 64, 102, 180, footing=False)
    for wx, wy in ((50, 118), (120, 116), (190, 118)):
        window_round(c, wx, wy, r=6)
    # the kitchen chimney: big, on the mound
    chimney(c, 156, 4, 52, w=18, cap_extra=2)
    x0, x1 = 8, 231
    # roof slope across the front with a central gable
    shingles(c, x0 - 3, x1 + 3, 130, 150, "shingle", 5, 4, 3, scallop=7)
    c.rect(x0 - 3, 151, x1 + 3, 152, "post", 2)
    c.rect(x0 - 3, 151, x1 + 3, 151, "post", 4)
    # upper storey: limewash with timber framing
    for y in range(153, 191):
        for x in range(x0, x1 + 1):
            s = 5 if (x * 5 + y * 3) % 13 else 4
            if x > x1 - 30:
                s = 4
            c.put(x, y, "limewash", s)
    for fx in range(x0, x1 + 1, 28):
        c.rect(fx, 153, fx + 3, 191, "post", 2)
        c.rect(fx, 153, fx, 191, "post", 3)
    c.rect(x0, 153, x1, 155, "post", 2)
    c.rect(x0, 190, x1, 192, "post", 1)
    c.rect(x0, 190, x1, 190, "post", 3)
    for wx in (30, 86, 142, 198):
        c.box(wx, 160, wx + 17, 182, ("post", 2), ("post", 0))
        c.rect(wx + 2, 162, wx + 15, 180, "glass", 1)
        c.rect(wx + 2, 162, wx + 15, 163, "glass", 3)
        c.rect(wx + 8, 162, wx + 9, 180, "post", 1)
        c.rect(wx + 2, 170, wx + 15, 171, "post", 1)
        flower_boxes(c, wx, 181, 18, [("cloth", 4), ("linen", 4), ("gold", 3)])
    # ground floor: siding, tall doors, windows
    c.planks(x0, 193, x1, 231, "siding", 4, 5, 3, pitch=4)
    c.rect(x0, 193, x1, 195, "siding", 1)
    for px_ in (x0, x1 - 5, 70, 160):
        c.rect(px_, 193, px_ + 5, 231, "post", 3)
        c.rect(px_, 193, px_, 231, "post", 4)
        c.rect(px_ + 5, 193, px_ + 5, 231, "post", 1)
    for wx in (20, 176):
        c.box(wx, 200, wx + 28, 222, ("post", 2), ("post", 0))
        c.rect(wx + 2, 202, wx + 26, 220, "glass", 1)
        for lx in range(wx + 2, wx + 27, 8):
            c.rect(lx, 202, lx, 220, "post", 1)
        c.rect(wx + 2, 202, wx + 26, 203, "glass", 3)
        c.rect(wx + 5, 216, wx + 9, 220, "gold", 3)  # candle glow
    # the tall door, road folk size (50 tall against 25 for a Brimmer door)
    front_door(c, 105, 230, 26, 50, ("azure", 2), ("azure", 3), ("azure", 1))
    c.rect(100, 176, 136, 178, "post", 0)
    # hanging sign: a toque for the kitchen
    bracket_sign(c, 62, 198, "toque", ("linen", 4), ("linen", 3), 18, ("cloth", 3))
    hat_peg(c, 140, 214, 3)
    # benches and a barrel table outside
    bench(c, 12, 222, 30)
    barrel(c, 190, 218, 12, 13)
    c.rect(185, 215, 207, 217, "post", 4)
    c.rect(185, 217, 207, 217, "post", 1)
    sack(c, 208, 216, 10, 14, "cream", 3)
    for mx in (181, 211):
        pass
    barrel(c, 222, 218, 10, 13)
    c.rect(219, 214, 231, 216, "post", 4)
    c.rect(219, 216, 231, 216, "post", 1)
    c.rect(197, 210, 199, 214, "linen", 3)  # a cup
    c.outline()
    return c


def sawmill():
    W, H = 240, 208
    c = C(W, H, 25)
    mound(c, 100, 92, 12, 54, 98, 150, footing=False)
    window_round(c, 40, 112)
    window_round(c, 160, 112)
    chimney(c, 112, 3, 46)
    # long open workshop: roof on posts
    x0, x1 = 8, 192
    shingles(c, x0 - 3, x1 + 3, 124, 138, "shingle", 4, 3, 2, scallop=8)
    c.rect(x0 - 3, 139, x1 + 3, 140, "post", 2)
    c.rect(x0 - 3, 139, x1 + 3, 139, "post", 4)
    # dark interior
    c.rect(x0, 141, x1, 207, "wall", 0)
    for y in range(141, 208):
        for x in range(x0, x1 + 1):
            if (x * 3 + y) % 5 == 0:
                c.put(x, y, "soil", 0)
    c.planks(x0, 141, x1, 150, "siding", 3, 4, 2, pitch=5)
    # back: a saw bench with a log and a big blade, shelves of planks
    c.rect(70, 178, 150, 184, "post", 2)
    c.rect(70, 178, 150, 178, "post", 4)
    c.rect(70, 185, 150, 190, "post", 1)
    c.rect(64, 168, 160, 177, "bark", 3)
    c.rect(64, 168, 160, 168, "bark", 5)
    c.rect(156, 168, 160, 177, "dirt", 3)
    c.disc(108, 168, 11, "stone", 3)
    c.ring(108, 168, 10, "stone", 4)
    c.disc(108, 168, 2, "stone", 1)
    for k in range(12):
        a = k * math.pi / 6
        c.put(round(108 + 11.5 * math.cos(a)), round(168 + 11.5 * math.sin(a)), "stone", 4)
    for sy in (156, 164):
        c.rect(14, sy, 52, sy, "post", 2)
        for x in range(16, 50, 7):
            c.rect(x, sy - 6, x + 5, sy - 1, "siding", 5)
            c.rect(x, sy - 6, x + 5, sy - 6, "siding", 7)
    # posts along the front
    for px_ in (x0, 50, 100, 150, x1 - 5):
        c.rect(px_, 141, px_ + 5, 207, "post", 3)
        c.rect(px_, 141, px_, 207, "post", 4)
        c.rect(px_ + 5, 141, px_ + 5, 207, "post", 1)
    # the front beam and a low rail
    c.rect(x0, 141, x1, 146, "post", 2)
    c.rect(x0, 141, x1, 141, "post", 4)
    c.rect(x0, 146, x1, 146, "post", 0)
    for y in (192, 198):
        c.rect(x0 + 6, y, x1 - 6, y + 1, "post", 3)
    # log stacks and planks in the yard
    for row, n in enumerate((6, 5, 4)):
        for k in range(n):
            logs_end(c, 18 + k * 8 + row * 4, 202 - row * 7, 4)
    c.rect(124, 190, 188, 205, "siding", 5)
    for y in range(190, 206, 3):
        c.rect(124, y, 188, y, "siding", 3)
    c.rect(124, 190, 188, 190, "siding", 7)
    c.rect(124, 205, 188, 205, "siding", 1)
    c.rect(124, 190, 124, 205, "siding", 1)
    c.rect(188, 190, 188, 205, "siding", 1)
    # the river and the mill wheel on the east side
    for y in range(120, 208):
        for x in range(196, 240):
            s = 3 if (x + y // 2) % 5 else 4
            if (x * 7 + y * 3) % 17 == 0:
                s = 6
            c.put(x, y, "water", s)
    c.rect(196, 120, 196, 207, "stone", 1)
    c.rect(197, 120, 198, 207, "stone", 2)
    wcx, wcy, wr = 216, 172, 28
    c.disc(wcx, wcy + 6, wr - 4, "water", 2)  # shade the wheel casts on the stream
    c.ring(wcx, wcy, wr, "post", 1)
    c.ring(wcx, wcy, wr - 1, "post", 3)
    c.ring(wcx, wcy, wr - 12, "post", 2)
    for k in range(12):
        a = k * math.pi / 6
        c.line(wcx, wcy, round(wcx + (wr - 1) * math.cos(a)), round(wcy + (wr - 1) * math.sin(a)), "post", 2)
        pxx, pyy = round(wcx + wr * math.cos(a)), round(wcy + wr * math.sin(a))
        c.rect(pxx - 2, pyy - 2, pxx + 2, pyy + 2, "post", 4 if k % 2 else 3)
    c.disc(wcx, wcy, 4, "post", 1)
    c.disc(wcx, wcy, 2, "stone", 3)
    for k in range(9):  # foam where the paddles meet the water
        c.put(wcx - 9 + k * 2, wcy + wr + 1 + (k % 2), "water", 7)
    # the family burrow's round door? a smaller one on the mound's right face, and its peg
    door_round(c, 176, 150, ("cloth", 2), ("cloth", 3), ("cloth", 1)) if False else None
    hat_peg(c, 14, 126 - 4, 2)
    bracket_sign(c, 40, 100 + 28, "wide", ("post", 3), ("post", 4), 14, ("cloth", 3))
    c.outline()
    return c


# ---- the door helper takes (ramp, step) colours; wrap to fix the signature ------------------
_door_round = door_round


def door_round(c, cx, base, body, hi, lo, frame=("timber", 2)):  # noqa: F811
    R = 10
    cy = base - 14
    top = cy - R

    def inside(x, y, rr):
        return abs(x - cx) <= rr and (y >= cy or (x - cx) ** 2 + (y - cy) ** 2 <= rr * rr + rr * 0.6)

    for y in range(top - 3, base + 1):
        for x in range(cx - R - 3, cx + R + 4):
            if inside(x, y, R + 2):
                c.put(x, y, "timber", 0)
            if inside(x, y, R + 1):
                c.put(x, y, "timber", frame[1] if x > cx - R else 3)
    for y in range(top, base + 1):
        for x in range(cx - R, cx + R + 1):
            if inside(x, y, R):
                k = (x - (cx - R)) % 5
                col = lo if k == 4 else hi if k == 0 else body
                c.put(x, y, *col)
    for yy in (cy - 4, cy + 7):
        for x in range(cx - R, cx - 1):
            if inside(x, yy, R):
                c.put(x, yy, "stone", 1)
                c.put(x, yy + 1, "stone", 0)
        c.put(cx - R + 1, yy, "stone", 3)
        c.put(cx - 4, yy, "stone", 3)
    c.ring(cx + 5, cy + 3, 2.4, "stone", 4)
    c.put(cx + 5, cy + 1, "stone", 0)
    c.rect(cx - R - 2, base + 1, cx + R + 2, base + 2, "stone", 3)
    c.rect(cx - R - 2, base + 3, cx + R + 2, base + 3, "stone", 1)


# ---- kit sheet ---------------------------------------------------------------------------
def kit():
    c = C(150, 64, 5)
    mound(c, 30, 28, 4, 22, 34, 56, windows=[])
    door_round(c, 100, 44, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    hat_peg(c, 118, 28, 2)
    window_round(c, 134, 20)
    chimney(c, 62, 8, 40)
    return c


# ---- output ------------------------------------------------------------------------------
def rgba(a):
    return Image.fromarray(px.to_rgba(a, PAL), "RGBA")


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def shadowed(img):
    """Paste a soft contact shadow under a sprite: its alpha shifted down 3 px, in grass dark."""
    return img


def place(sheet, img, x, y, shadow_col=None):
    alpha = np.array(img.split()[3]) > 0
    sh = np.zeros_like(alpha)
    sh[3:, :] = alpha[:-3, :]
    sh &= ~alpha
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = np.array(layer)
    col = PAL[I[("grass", 1)]]
    ld[sh] = (col[0], col[1], col[2], 255)
    sheet.alpha_composite(Image.fromarray(ld, "RGBA"), (x, y))
    sheet.alpha_composite(img, (x, y))


def sheet_set(sprites, cottage, scale, name, cols_layout):
    """cols_layout: rows of lists of (label, image)."""
    gap, pad, lab = 24, 20, 22
    rows = []
    for row in cols_layout:
        w = sum(i.width for _, i in row) + gap * (len(row) - 1)
        h = max(i.height for _, i in row)
        rows.append((w, h))
    W = max(w for w, _ in rows) + pad * 2
    H = sum(h + lab + gap for _, h in rows) + pad
    ground = rgba(grass_ground(W, H, 4))
    sheet = ground.copy()
    d = ImageDraw.Draw(sheet)
    f = font(10 * (1 if scale == 1 else 2))
    y = pad
    for (w, h), row in zip(rows, cols_layout):
        x = pad + (W - pad * 2 - w) // 2
        for label, img in row:
            place(sheet, img, x, y + h - img.height)
            tw = d.textlength(label, font=f)
            tx = x + (img.width - tw) / 2
            d.rectangle([tx - 3, y + h + 4, tx + tw + 3, y + h + 6 + f.size], fill=(20, 30, 20, 220))
            d.text((tx, y + h + 5), label, font=f, fill=(240, 235, 210, 255))
            x += img.width + gap
        y += h + lab + gap
    if scale != 1:
        sheet = sheet.resize((W * scale, H * scale), Image.NEAREST)
    sheet.save(os.path.join(REVIEW, name))


def street(items, scale):
    gap = 14
    W = sum(i.width for i in items) + gap * (len(items) + 1)
    top = max(i.height for i in items)
    road = 36
    H = top + road + 12
    sheet = rgba(grass_ground(W, H, 6))
    rd = np.zeros((road, W), np.uint8)
    r = np.random.default_rng(8)
    for y in range(road):
        for x in range(W):
            s = 4 if r.random() < 0.55 else 3 if r.random() < 0.85 else 2
            if abs(y - road / 2) < 7 and r.random() < 0.3:
                s = 4
            if y < 2:
                s = 2
            rd[y, x] = I[("dirt", s)]
    for _ in range(W // 3):
        x, y = int(r.integers(0, W)), int(r.integers(3, road))
        rd[y, x] = I[("stone", int(r.choice([2, 3])))]
    sheet.alpha_composite(rgba(rd), (0, top))
    x = gap
    for img in items:
        place(sheet, img, x, top - img.height)
        x += img.width + gap
    sheet = sheet.resize((W * scale, H * scale), Image.NEAREST)
    sheet.save(os.path.join(REVIEW, "mb1-street-3x.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(REVIEW, exist_ok=True)
    made = {
        "kit": kit(), "burrow-gardener": gardener(), "burrow-retired": retired(),
        "burrow-young": young(), "shop-store": store(), "shop-smithy": smithy(),
        "shop-hatter": hatter(), "shop-inn": inn(), "shop-sawmill": sawmill(),
    }
    imgs = {}
    for name, c in made.items():
        imgs[name] = rgba(c.a)
        imgs[name].save(os.path.join(OUT, name + ".png"))
    cot = rgba(px.read_indexed(os.path.join(ROOT, "art-source", "objects", "cottage.png")))
    layout = [
        [("farm cottage (approved)", cot), ("gardener burrow 6x5", imgs["burrow-gardener"]),
         ("retired couple 6x5", imgs["burrow-retired"]), ("young adults 6x5", imgs["burrow-young"])],
        [("general store 10x8", imgs["shop-store"]), ("smithy 10x8", imgs["shop-smithy"]),
         ("hatter 10x8", imgs["shop-hatter"])],
        [("inn 14x10", imgs["shop-inn"]), ("sawmill and carpenter 14x10", imgs["shop-sawmill"])],
    ]
    sheet_set(None, None, 1, "mb1-brimmer-set-1x.png", layout)
    sheet_set(None, None, 3, "mb1-brimmer-set-3x.png", layout)
    street([imgs["shop-store"], imgs["shop-hatter"], imgs["shop-smithy"], imgs["burrow-gardener"]], 3)
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
