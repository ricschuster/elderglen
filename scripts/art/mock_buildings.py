#!/usr/bin/env python3
"""Brimmer building mock-ups (note 126, MB1). Rough mock-ups to judge a direction: no seeds,
no shape pass, no sheet export, no game change.

MB3 (mb3()) adds eight households varied by trade and wealth, with their own mounds.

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
    hat_peg(c, 14, 126 - 4, 2)
    bracket_sign(c, 40, 100 + 28, "wide", ("post", 3), ("post", 4), 14, ("cloth", 3))
    c.outline()
    return c


# ---- MB2: other peoples' buildings ----------------------------------------------------------
def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ashlar(c, x0, y0, x1, y1, ch=4, bw=10, tone=0):
    """Exact dressed masonry: even courses, even blocks, running bond, a lit top edge."""
    for row, y in enumerate(range(y0, y1 + 1, ch)):
        off = (bw // 2) if row % 2 else 0
        for yy in range(y, min(y + ch, y1 + 1)):
            v = yy - y
            for x in range(x0, x1 + 1):
                u = (x + off - x0) % bw
                blk = ((x + off - x0) // bw + row * 2 + tone) % 4
                if v == ch - 1 or u == 0:
                    s = 1
                elif v == 0:
                    s = 4
                else:
                    s = 2 if blk == 0 else 3
                c.put(x, yy, "stone", s)


def hip_roof(c, ridge_y, eave_y, xr0, xr1, xe0, xe1, ramp="roof", hole=None, seed=0):
    """A hipped roof seen from the front: slate courses, left hip lit, right hip in shade."""
    rng = np.random.default_rng(seed)
    for y in range(ridge_y, eave_y + 1):
        t = (y - ridge_y) / max(1, eave_y - ridge_y)
        l = xr0 + (xe0 - xr0) * t
        r = xr1 + (xe1 - xr1) * t
        row = (y - ridge_y) // 6
        v = (y - ridge_y) % 6
        for x in range(int(l), int(r) + 1):
            if hole and hole(x, y):
                continue
            off = 5 if row % 2 else 0
            u = (x + off) % 10
            s = 3
            if v == 5 or u == 0:
                s = 2
            elif v == 0:
                s = 4
            if x < l + (r - l) * 0.12 + t * 8:
                s = min(5, s + 1)
            elif x > r - (r - l) * 0.12 - t * 8:
                s = max(1, s - 1)
            if rng.random() < 0.03:
                s = max(1, s - 1)
            c.put(x, y, ramp, s)
    for x in range(int(xr0), int(xr1) + 1):
        c.put(x, ridge_y, ramp, 5)
        c.put(x, ridge_y + 1, ramp, 4)
    c.rect(int(xe0) - 1, eave_y + 1, int(xe1) + 1, eave_y + 2, "stone", 2)
    c.rect(int(xe0) - 1, eave_y + 1, int(xe1) + 1, eave_y + 1, "stone", 4)


def buttress(c, x, top, base, w=12):
    """A stepped buttress: three set-backs, a sloped cap, lit on the left."""
    steps = [(top, top + (base - top) * 0.34, w - 4), (top + (base - top) * 0.34, top + (base - top) * 0.67, w - 2),
             (top + (base - top) * 0.67, base, w)]
    cx = x + w // 2
    for y0, y1, ww in steps:
        for y in range(int(y0), int(y1) + 1):
            for xx in range(cx - ww // 2, cx + ww // 2 + 1):
                s = 4 if xx == cx - ww // 2 else 1 if xx >= cx + ww // 2 - 1 else 3
                if xx == cx + ww // 2 - 2:
                    s = 2
                if y == int(y0):
                    s = 4
                c.put(xx, y, "stone", s)
        c.rect(cx - ww // 2, int(y1), cx + ww // 2, int(y1), "stone", 1)
    for k in range(4):
        c.rect(cx - (w - 4) // 2, int(top) - k, cx + (w - 4) // 2, int(top) - k, "stone", 4 - min(k, 2) if k < 3 else 1)


def kingdom_arch(c, cx, base, hw, h, gate_lit=False, open_dark=False, strap=("stone", 1), strap_lo=("stone", 0),
                 pull=("stone", 4)):
    """A round arched kingdom door: a voussoir ring, planks with iron straps, a ring pull."""
    cy = base - h + hw
    for y in range(cy - hw - 4, base + 1):
        for x in range(cx - hw - 4, cx + hw + 5):
            d = (x - cx) ** 2 + (y - cy) ** 2
            inside = lambda rr: abs(x - cx) <= rr and (y >= cy or d <= rr * rr)
            if inside(hw + 4):
                ang = math.atan2(y - cy, x - cx)
                c.put(x, y, "stone", 4 if int(ang * 8) % 2 == 0 else 3)
            if inside(hw + 4) and not inside(hw + 3):
                c.put(x, y, "stone", 1)
            if inside(hw + 1) and not inside(hw + 0.5):
                c.put(x, y, "stone", 1)
            if inside(hw):
                if open_dark:
                    c.put(x, y, "wall", 0 if (x + y) % 5 else 1)
                else:
                    k = (x - (cx - hw)) % 6
                    c.put(x, y, "post", 1 if k == 5 else 3 if k == 0 else 2)
    if not open_dark:
        for yy in (cy - hw // 2, cy + hw // 2 + 6, base - 6):
            for x in range(cx - hw, cx + hw + 1):
                if (x - cx) ** 2 + (yy - cy) ** 2 <= hw * hw or yy >= cy:
                    c.put(x, yy, *strap)
                    c.put(x, yy + 1, *strap_lo)
        c.rect(cx, cy - hw, cx, base, "post", 0)
        c.ring(cx - 5, cy + hw // 2 + 2, 2.4, *pull)
        c.ring(cx + 5, cy + hw // 2 + 2, 2.4, *pull)
    c.rect(cx - hw - 6, base + 1, cx + hw + 6, base + 1, "stone", 3)


def arched_window(c, cx, sill, hw, h, state="lit"):
    """A tall arched window: stone ring, mullion and transom; state lit, dark or boarded."""
    cy = sill - h + hw
    for y in range(cy - hw - 3, sill + 3):
        for x in range(cx - hw - 3, cx + hw + 4):
            d = (x - cx) ** 2 + (y - cy) ** 2
            inside = lambda rr: abs(x - cx) <= rr and (y >= cy or d <= rr * rr)
            if inside(hw + 3):
                ang = math.atan2(y - cy, x - cx)
                c.put(x, y, "stone", 4 if int(ang * 6) % 2 == 0 else 3)
            if inside(hw + 3) and not inside(hw + 2):
                c.put(x, y, "stone", 1)
            if inside(hw):
                if state == "lit":
                    s = 3 if y < cy + h // 3 else 2
                    c.put(x, y, "glass", s)
                    if (x * 3 + y) % 9 == 0:
                        c.put(x, y, "amber", 2)
                else:
                    c.put(x, y, "wall", 0 if (x + y) % 4 else 1)
    if state == "lit":
        c.rect(cx, cy - hw, cx, sill, "stone", 2)
        c.rect(cx - hw, cy + 4, cx + hw, cy + 5, "stone", 2)
    if state == "boarded":
        for k, off in enumerate((-8, 4, 14)):
            y0 = cy + off
            c.rect(cx - hw - 3, y0, cx + hw + 3, y0 + 5, "post", 3)
            c.rect(cx - hw - 3, y0, cx + hw + 3, y0, "post", 4)
            c.rect(cx - hw - 3, y0 + 5, cx + hw + 3, y0 + 5, "post", 1)
            c.put(cx - hw - 2, y0 + 2, "stone", 3)
            c.put(cx + hw + 2, y0 + 2, "stone", 3)
    c.rect(cx - hw - 5, sill + 1, cx + hw + 5, sill + 3, "stone", 3)
    c.rect(cx - hw - 5, sill + 1, cx + hw + 5, sill + 1, "stone", 4)
    c.rect(cx - hw - 5, sill + 3, cx + hw + 5, sill + 3, "stone", 1)


def ivy(c, x, y0, y1, seed, width=3, sway=6):
    """A climbing ivy: a wandering stem with leaf clusters."""
    r = np.random.default_rng(seed)
    px_ = float(x)
    for y in range(y1, y0 - 1, -1):
        px_ += r.normal(0, 0.7) + math.sin(y * 0.2) * 0.25
        px_ = min(max(px_, x - sway), x + sway)
        for dx in range(-(width // 2), width // 2 + 1):
            c.put(int(px_) + dx, y, "leaf", 2 + int(r.integers(0, 3)))
        if r.random() < 0.35:
            lx = int(px_ + r.integers(-5, 6))
            c.rect(lx, y, lx + 2, y + 1, "leaf", int(r.choice([3, 4, 5])))
            c.put(lx, y, "leaf", 6)


def lantern(c, x, y, glow=True):
    """A hanging lantern on a short iron bracket, glow dithered round it."""
    if glow:
        for yy in range(y - 4, y + 18):
            for xx in range(x - 11, x + 12):
                if (xx - x) ** 2 + (yy - y - 6) ** 2 <= 100 and (xx + yy) % 2 == 0 and c.ramp_at(xx, yy) in ("stone", "post"):
                    c.put(xx, yy, "amber", 1)
    c.rect(x - 5, y - 3, x, y - 3, "stone", 1)
    c.rect(x, y - 3, x, y, "stone", 1)
    c.rect(x - 2, y + 1, x + 2, y + 1, "stone", 1)
    c.rect(x - 2, y + 2, x + 2, y + 8, "amber", 3)
    c.rect(x - 1, y + 4, x + 1, y + 6, "gold", 3)
    c.rect(x - 2, y + 9, x + 2, y + 9, "stone", 1)
    c.line(x - 3, y + 2, x - 3, y + 9, "stone", 1)
    c.line(x + 3, y + 2, x + 3, y + 9, "stone", 1)


# ---- the elf healer (10 by 8: canvas 176 by 200) ----------------------------------------------
def healer():
    W, H = 176, 200
    c = C(W, H, 51)
    rng = c.rng
    cx = 88
    # a slim second roof behind, to the right: two leaves overlapping
    def leaf_roof(rcx, top, eave, hw_e, lit, dome=0.5):
        for y in range(top, eave + 1):
            t = (y - top) / (eave - top)
            hw = max(2, hw_e * (t ** dome) * (0.88 + 0.12 * smooth(t)) + 7 * max(0, (t - 0.88) / 0.12))
            for x in range(int(rcx - hw), int(rcx + hw) + 1):
                row = (y - top) // 5
                u = (x + (row % 2) * 4) % 8
                v = (y - top) % 5
                rim = 4 - int(((u - 3.5) ** 2) / 5)
                d = 0.5 * (x - rcx) / hw + 0.4 * t
                base = 5 if d < -0.2 else 4 if d < 0.1 else 3 if d < 0.4 else 2
                base = max(2, min(5, base + lit))
                s = base
                if v >= rim:
                    s = max(1, base - 2)
                elif v == 0:
                    s = min(6, base + 1)
                c.put(x, y, "leaf", s)
                r = rng.random()
                if r < 0.012:
                    col = [("bloom", 1), ("bloom", 2), ("cloth", 4), ("gold", 3)][int(rng.integers(0, 4))]
                    c.rect(x, y, x + 1, y + 1, *col)
        c.rect(int(rcx) - 1, top - 5, int(rcx), top, "silver", 3)
        c.put(int(rcx), top - 6, "silver", 4)
    leaf_roof(140, 30, 108, 24, 0, 0.6)
    # the walls: pale silver timber, curved boards, belly bulge
    for y in range(110, 177):
        hw = 54 + 4 * math.sin((y - 110) / 66 * math.pi)
        for x in range(int(cx - hw), int(cx + hw) + 1):
            k = (x + int(2.5 * math.sin(y * 0.09 + x * 0.04))) % 7
            s = 3 if k not in (0, 1, 6) else 5 if k == 1 else 2
            if x < cx - hw + 3:
                s = min(5, s + 1)
            if x > cx + hw - 4:
                s = max(1, s - 1)
            if y < 114:
                s = max(1, s - 2)
            c.put(x, y, "silver", s)
    c.rect(int(cx - 58), 176, int(cx + 58), 177, "silver", 1)
    # main leaf roof over the walls
    leaf_roof(cx, 28, 118, 78, 0, 0.42)
    # leaf shaped windows with woven screens
    for wx in (50, 126):
        for y in range(128, 166):
            t = (y - 128) / 37
            hw = 8 * math.sin(math.pi * t) ** 0.8
            for x in range(int(wx - hw - 2), int(wx + hw + 3)):
                dx = abs(x - wx)
                if dx <= hw + 2:
                    c.put(x, y, "silver", 1 if dx > hw + 1 else 5 if x < wx else 4)
                if dx <= hw:
                    wv = ((x + y) // 2 + (x - y) // 2) % 2
                    c.put(x, y, "thatch", 3 if wv else 4)
        c.put(wx, 126, "silver", 5)
        c.rect(wx - 1, 166, wx + 1, 167, "silver", 4)
    # the arched door: tall, slim, curved, with a carved vine
    dcx, dbase, R, Ht, cyd = 88, 176, 11, 20, 152
    for y in range(cyd - Ht - 3, dbase + 1):
        t = max(0.0, (cyd - y) / Ht)
        hw = R * (1 - t ** 1.5) if y < cyd else R
        for x in range(int(dcx - hw - 3), int(dcx + hw + 4)):
            dx = abs(x - dcx)
            if dx <= hw + 3:
                c.put(x, y, "silver", 1 if dx > hw + 2 else 4 if x < dcx else 5)
            if dx <= hw and t < 1:
                k = (x - dcx + R) % 5
                c.put(x, y, "timber", 1 if k == 4 else 3 if k == 0 else 2)
    for k in range(26):  # a carved vine climbing the door
        yy = dbase - 4 - k
        xx = dcx - 4 + int(4 * math.sin(k * 0.45))
        c.put(xx, yy, "leaf", 4)
        if k % 5 == 2:
            c.put(xx + 2, yy, "leaf", 5)
            c.put(xx - 2, yy, "leaf", 3)
    c.rect(dcx + 5, 164, dcx + 6, 165, "gold", 3)
    c.rect(dcx - 14, dbase + 1, dcx + 14, dbase + 2, "silver", 3)
    c.rect(dcx - 17, dbase + 3, dcx + 17, dbase + 3, "silver", 1)
    # trained plants on the walls: vines on a lattice, flowers
    for sx, seed in ((36, 7), (140, 9), (70, 11)):
        for k in range(0, 44, 5):
            c.line(sx - 8 + k // 2, 172, sx + 8 - k // 2, 130 + k // 3, "silver", 2)
        ivy(c, sx, 124, 176, seed, width=2, sway=7)
        for _ in range(7):
            fx, fy = sx + int(rng.integers(-9, 10)), int(rng.integers(128, 172))
            col = [("bloom", 1), ("bloom", 2), ("cloth", 4)][int(rng.integers(0, 3))]
            c.rect(fx, fy, fx + 1, fy + 1, *col)
    # herb garden: low curved wall, beds with herbs, a stepping path
    for bx0, bx1 in ((30, 76), (100, 146)):
        for k in range(3):
            y = 181 + k * 4
            c.rect(bx0, y, bx1, y + 2, "soil", 3)
            c.rect(bx0, y + 2, bx1, y + 2, "soil", 1)
            for x in range(bx0 + 2, bx1, 4):
                col = [("leaf", 4), ("sage", 3), ("crop", 4), ("bloom", 2)][((x // 4) + k) % 4]
                c.rect(x, y - 1, x + 1, y + 1, *col)
    for k in range(4):
        c.rect(84 + (k % 2) * 3, 179 + k * 4, 91 + (k % 2) * 3, 181 + k * 4, "stone", 3)
    for i in range(0, 181):
        a = math.pi * i / 180
        x = cx + 82 * math.cos(a)
        y = 170 + 24 * math.sin(a)
        if abs(x - cx) < 10:
            continue
        for dy in range(-2, 3):
            c.put(int(x), int(y) + dy, "limewash", 5 if dy < 0 else 3 if dy == 0 else 2)
        c.put(int(x), int(y) + 3, "limewash", 1)
    # drying racks outside the wall
    for rx in (2, 148):
        c.rect(rx, 148, rx + 1, 182, "silver", 2)
        c.rect(rx + 22, 148, rx + 23, 182, "silver", 2)
        c.rect(rx - 1, 150, rx + 24, 151, "silver", 4)
        c.rect(rx - 1, 152, rx + 24, 152, "silver", 1)
        for k, col in enumerate((("sage", 3), ("crop", 4), ("cloth", 4), ("leaf", 4), ("gold", 3))):
            bxx = rx + 3 + k * 4
            c.rect(bxx, 153, bxx + 1, 155, "post", 2)
            c.rect(bxx - 1, 156, bxx + 2, 163, *col)
            c.put(bxx, 164, *col)
    # a chime and a lantern fruit hung from the eave
    c.line(cx - 40, 118, cx - 40, 123, "silver", 3)
    c.disc(cx - 40, 126, 3, "gold", 3)
    c.outline()
    return c


# ---- the dwarf library (10 by 8: canvas 176 by 176) -------------------------------------------
def library():
    W, H = 176, 176
    c = C(W, H, 61)
    x0, x1 = 8, 167
    # back roof tier, seen from above: slabs; its front face
    ashlar(c, 30, 8, 145, 30, ch=6, bw=14, tone=1)
    c.rect(30, 8, 145, 8, "stone", 4)
    ashlar(c, 30, 31, 145, 48, ch=6, bw=12)
    c.rect(26, 49, 149, 51, "stone", 4)
    c.rect(26, 52, 149, 52, "stone", 1)
    # front roof tier: slabs and a flat edge with a stepped parapet
    ashlar(c, x0 - 2, 53, x1 + 2, 74, ch=7, bw=16, tone=2)
    for x in range(x0 - 2, x1 + 3, 8):
        c.rect(x, 53, x + 3, 53, "stone", 1)
    c.rect(x0 - 4, 75, x1 + 4, 78, "stone", 4)
    c.rect(x0 - 4, 79, x1 + 4, 79, "stone", 1)
    for x in range(x0 - 3, x1 + 3, 6):  # dentils
        c.rect(x, 80, x + 2, 83, "stone", 3)
        c.rect(x + 3, 80, x + 5, 83, "stone", 1)
    c.rect(x0 - 4, 84, x1 + 4, 84, "stone", 1)
    # the wall: fine courses, a frieze of squares under the cornice
    ashlar(c, x0, 85, x1, 175, ch=4, bw=10)
    for x in range(x0 + 2, x1 - 4, 8):
        c.rect(x, 86, x + 4, 91, "stone", 4)
        c.rect(x + 1, 87, x + 3, 90, "stone", 1)
    c.rect(x0, 92, x1, 92, "stone", 1)
    # corner pilasters and the plinth
    for px_ in (x0, x1 - 13):
        ashlar(c, px_, 93, px_ + 13, 175, ch=8, bw=14, tone=3)
        c.rect(px_ - 1, 93, px_ + 14, 95, "stone", 4)
        c.rect(px_ - 1, 96, px_ + 14, 96, "stone", 1)
    ashlar(c, x0, 164, x1, 175, ch=6, bw=20, tone=1)
    c.rect(x0, 163, x1, 163, "stone", 4)
    # tall narrow windows with stone mullions
    for wx in (36, 60, 116, 140):
        c.rect(wx - 8, 100, wx + 8, 104, "stone", 4)
        c.rect(wx - 8, 105, wx + 8, 105, "stone", 1)
        c.rect(wx - 6, 106, wx + 6, 138, "stone", 1)
        c.rect(wx - 5, 107, wx + 5, 137, "glass", 2)
        c.rect(wx - 5, 107, wx + 5, 109, "glass", 1)
        c.rect(wx - 1, 106, wx + 1, 138, "stone", 3)
        c.rect(wx - 5, 120, wx + 5, 121, "stone", 3)
        c.rect(wx - 5, 128, wx - 3, 131, "amber", 1)
        c.rect(wx - 9, 139, wx + 9, 141, "stone", 4)
        c.rect(wx - 9, 142, wx + 9, 142, "stone", 1)
    # the heavy square door under a deep carved lintel
    dcx = 88
    c.rect(dcx - 22, 118, dcx + 22, 134, "stone", 3)
    c.rect(dcx - 22, 118, dcx + 22, 119, "stone", 4)
    c.rect(dcx - 22, 134, dcx + 22, 134, "stone", 1)
    for k in range(0, 40, 6):  # a stepped meander carved in the lintel
        c.rect(dcx - 19 + k, 124, dcx - 16 + k, 124, "stone", 1)
        c.rect(dcx - 19 + k, 124, dcx - 19 + k, 130, "stone", 1)
        c.rect(dcx - 19 + k, 130, dcx - 16 + k, 130, "stone", 1)
        c.rect(dcx - 16 + k, 127, dcx - 16 + k, 130, "stone", 1)
    c.rect(dcx - 18, 135, dcx + 18, 137, "stone", 1)
    c.rect(dcx - 18, 138, dcx - 15, 166, "stone", 1)
    c.rect(dcx + 15, 138, dcx + 18, 166, "stone", 1)
    for y in range(138, 167):
        for x in range(dcx - 14, dcx + 15):
            k = (x - dcx + 14) % 7
            c.put(x, y, "post", 1 if k == 6 else 3 if k == 0 else 2)
    for yy in (146, 160):
        c.rect(dcx - 14, yy, dcx + 14, yy + 1, "stone", 1)
    for yy in (146, 160):
        for x in range(dcx - 12, dcx + 14, 6):
            c.put(x, yy - 1, "stone", 4)
    c.rect(dcx, 138, dcx, 166, "post", 0)
    c.rect(dcx + 4, 152, dcx + 7, 155, "gold", 3)
    # three steps
    for k, (w, y) in enumerate(((17, 167), (21, 169), (25, 172))):
        c.rect(dcx - w, y, dcx + w, y + 1, "stone", 4)
        c.rect(dcx - w, y + 2, dcx + w, y + (2 if k < 2 else 3), "stone", 2)
    # the lamp by the door: a square stone post and a lit iron lantern
    lx = 118
    for yy in range(150, 190):
        for xx in range(lx - 17, lx + 18):
            if (xx - lx) ** 2 + (yy - 150) ** 2 <= 289 and (xx + yy) % 2 == 0 and c.ramp_at(xx, yy) == "stone":
                c.put(xx, yy, "amber", 1)
    c.rect(lx - 3, 152, lx + 3, 169, "stone", 3)
    c.rect(lx - 3, 152, lx - 3, 169, "stone", 4)
    c.rect(lx + 3, 152, lx + 3, 169, "stone", 1)
    c.rect(lx - 5, 168, lx + 5, 170, "stone", 4)
    c.rect(lx - 5, 171, lx + 5, 171, "stone", 1)
    c.rect(lx - 5, 140, lx + 5, 151, "stone", 1)
    c.rect(lx - 4, 142, lx + 4, 150, "amber", 3)
    c.rect(lx - 2, 144, lx + 2, 148, "gold", 3)
    c.put(lx, 146, "gold", 4)
    c.rect(lx - 6, 138, lx + 6, 139, "stone", 4)
    c.rect(lx - 3, 136, lx + 3, 137, "stone", 3)
    c.rect(lx - 1, 134, lx + 1, 135, "stone", 2)
    c.rect(lx - 5, 140, lx - 5, 151, "stone", 2)
    c.outline()
    return c


# ---- the Long Table (14 by 10: canvas 256 by 272), ruined or restored -------------------------
def long_table(ruined):
    W, H = 256, 272
    c = C(W, H, 71 if ruined else 72)
    rng = c.rng
    base = 271
    ridge, eave = 28, 170
    xr0, xr1, xe0, xe1 = 62, 194, 4, 251

    def hole(x, y):
        if not ruined:
            return False
        # a jagged fall of slates across the middle and the left hip
        edge_r = 150 + 14 * math.sin(y * 0.31) + (y % 7)
        edge_l = 52 + 10 * math.sin(y * 0.23) + (y % 5)
        return y > 56 and edge_l < x < edge_r + (y - 56) * 0.25 and y < eave + 1 and not (y > 160 and x < 70)
    if ruined:  # the dark loft, then rafters and a tie beam
        for y in range(ridge, eave + 1):
            for x in range(xr0 - 30, xe1 + 1):
                if hole(x, y):
                    c.put(x, y, "wall", 0 if (x + y) % 5 else 1)
    hip_roof(c, ridge, eave, xr0, xr1, xe0, xe1, "roof", hole if ruined else None, seed=3)
    if ruined:
        for xe in range(36, 190, 11):
            xr = 128 + (xe - 128) * 0.5
            for y in range(eave, ridge, -1):
                t = (eave - y) / (eave - ridge)
                x = int(xe + (xr - xe) * t)
                if hole(x, y) and hole(x, y - 1) and (y > 62 + (xe * 7) % 23):
                    c.put(x, y, "post", 3)
                    c.put(x + 1, y, "post", 1)
        c.rect(40, 150, 200, 152, "post", 2)
        c.rect(40, 150, 200, 150, "post", 4)
        for y in range(ridge, eave + 1):  # rim light on the broken slates
            for x in range(xe0, xe1):
                if c.ramp_at(x, y) == "roof" and c.a[y, x + 1] != 0 and c.ramp_at(x + 1, y) == "wall":
                    c.put(x, y, "roof", 1)
        # loose slates and a sagging purlin stub
        c.rect(150, 100, 175, 102, "post", 2)
        c.line(175, 102, 190, 118, "post", 2)
        # moss on the slates
        for _ in range(60):
            x, y = int(rng.integers(xe0 + 4, xe1 - 4)), int(rng.integers(60, eave))
            if c.ramp_at(x, y) == "roof":
                c.rect(x, y, x + 2, y + 1, "leaf", 2)
    # the wall: big rough kingdom blocks, a corbel course, a plinth
    c.masonry(16, 172, 239, base, ch=7)
    c.rect(10, 171, 245, 172, "stone", 4)
    c.rect(10, 173, 245, 175, "stone", 3)
    for x in range(12, 245, 8):
        c.rect(x, 176, x + 3, 178, "stone", 2)
    c.rect(10, 179, 245, 179, "stone", 1)
    c.rect(16, 258, 239, base, "stone", 2)
    c.rect(16, 258, 239, 258, "stone", 4)
    c.masonry(16, 259, 239, base, ch=6)
    # buttresses
    for bx in (6, 56, 188, 238):
        buttress(c, bx, 176, base, 14 if bx in (6, 238) else 12)
    # big arched windows
    states = ["lit"] * 4
    if ruined:
        states = ["dark", "boarded", "dark", "lit"]
        states[3] = "dark"
    for wx, st in zip((40, 84, 172, 216), states):
        arched_window(c, wx, 240, 12, 50, st)
    # the great door, road folk size
    kingdom_arch(c, 128, base - 1, 20, 58, open_dark=ruined)
    if ruined:
        # the door hangs off one hinge; a plank across it
        for y in range(238, base - 1):
            for x in range(110, 118):
                c.put(x, y, "post", 3 if (x + y) % 6 else 1)
        c.line(112, 240, 126, 268, "post", 1)
        c.rect(122, 262, 150, 265, "post", 2)
        # steps broken, rubble and slates at the foot
        for (rx, ry, k) in ((80, 266, 6), (92, 268, 5), (160, 267, 7), (172, 269, 4), (176, 262, 5), (140, 270, 4), (70, 269, 4)):
            c.disc(rx, ry, k, "stone", 2)
            c.disc(rx - 1, ry - 1, k - 2, "stone", 3)
            c.put(rx - 2, ry - 2, "stone", 4)
        for (rx, ry) in ((100, 268), (150, 269), (190, 268), (60, 266)):
            c.rect(rx, ry, rx + 6, ry + 2, "roof", 2)
            c.rect(rx, ry, rx + 6, ry, "roof", 3)
        # holes in the wall and cracks
        for (hx, hy) in ((30, 196), (108, 192), (196, 205), (68, 232)):
            c.rect(hx, hy, hx + 7, hy + 4, "wall", 0)
            c.rect(hx - 1, hy - 1, hx + 8, hy - 1, "stone", 1)
        for (sx, sy) in ((100, 182), (150, 186), (226, 190)):
            c.line(sx, sy, sx + 6, sy + 22, "stone", 1)
        # ivy up the walls and over the wall head
        for ix, a0, a1, sd in ((20, 180, 270, 5), (60, 184, 265, 6), (100, 230, 262, 7), (140, 190, 262, 8),
                               (184, 196, 262, 9), (230, 176, 268, 10), (248, 190, 268, 11)):
            ivy(c, ix, a0, a1, sd, width=4, sway=8)
        for x in range(12, 100, 3):
            c.put(x, 172 + int(rng.integers(0, 4)), "leaf", int(rng.choice([3, 4, 5])))
        # tufts of weed on the sill ledge
        for x in (120, 160, 204):
            c.rect(x, 168, x + 2, 171, "meadow", 4)
    else:
        # lanterns beside the door, banners in the gaps, a flag on the ridge
        lantern(c, 100, 208)
        lantern(c, 156, 208)
        for bx in (104, 150):
            pass
        for bx, col in ((60, ("cloth", 3)), (192, ("cloth", 3))):
            c.rect(bx - 4, 184, bx + 5, 186, "post", 3)
            c.rect(bx - 4, 184, bx + 5, 184, "post", 4)
            for y in range(187, 227):
                tail = 6 if y > 218 else 0
                hw = 4 - (max(0, y - 218) // 2)
                for x in range(bx - hw, bx + hw + 1):
                    c.put(x, y, *(col if abs(x - bx) < hw else ("cloth", 1)))
                    if y > 218 and abs(x - bx) <= max(0, 1 - (y - 218) // 3):
                        pass
            c.rect(bx - 1, 195, bx + 1, 200, "gold", 3)
            c.rect(bx, 193, bx, 202, "gold", 4)
            c.rect(bx - 3, 207, bx + 3, 207, "gold", 3)
        c.rect(127, 6, 128, ridge + 2, "post", 2)
        for y in range(8, 20):
            for x in range(129, 129 + 22 - (y - 8) // 3):
                c.put(x, y, "cloth", 3 if (x - 129) % 8 < 6 else 4)
        c.rect(129, 12, 148, 14, "gold", 3)
        c.put(127, 5, "gold", 4)
        # steps up to the door
        for k, (w, y) in enumerate(((26, 268), (30, 270))):
            pass
        # window boxes under two windows
        for wx in (40, 216):
            flower_boxes(c, wx - 13, 244, 26, [("cloth", 4), ("gold", 3), ("linen", 4)])
    c.outline()
    return c


# ---- the Outpost (12 by 8: canvas 208 by 200) -------------------------------------------------
def outpost():
    W, H = 208, 200
    c = C(W, H, 81)
    rng = c.rng
    base = 163
    # the packed yard under the wall
    for y in range(base + 2, H):
        for x in range(4, W - 2):
            if rng.random() < 0.97:
                c.put(x, y, "dirt", int(rng.choice([3, 3, 4, 2])))
    # main block: low hipped roof and a heavy wall
    hip_roof(c, 76, 112, 36, 130, 2, 164, "roof", None, seed=5)
    c.masonry(8, 114, 160, base, ch=7)
    c.rect(4, 113, 164, 114, "stone", 4)
    c.rect(8, 150, 160, base, "stone", 2)
    c.masonry(8, 151, 160, base, ch=6)
    c.rect(8, 150, 160, 150, "stone", 4)
    # the tower at the right corner: tall square, a parapet with merlons
    c.masonry(156, 38, 203, base, ch=7)
    for y in range(38, base + 1):
        c.put(156, y, "stone", 4)
        c.put(203, y, "stone", 1)
        c.put(202, y, "stone", 2)
    c.rect(152, 30, 207, 37, "stone", 4)
    c.rect(152, 37, 207, 38, "stone", 1)
    c.rect(152, 33, 207, 33, "stone", 3)
    for x in range(152, 208, 12):
        c.rect(x, 20, x + 7, 30, "stone", 3)
        c.rect(x, 20, x + 7, 21, "stone", 4)
        c.rect(x + 7, 22, x + 7, 30, "stone", 1)
        c.rect(x, 30, x + 7, 30, "stone", 2)
    c.rect(152, 31, 207, 31, "stone", 1)
    for sy in (58, 110):  # arrow slits
        c.rect(177, sy, 180, sy + 13, "wall", 0)
        c.rect(176, sy - 1, 181, sy - 1, "stone", 1)
    c.rect(168, 78, 190, 98, "stone", 1)  # the lookout window with a lit lantern
    c.rect(170, 80, 188, 96, "glass", 2)
    c.rect(174, 84, 184, 92, "amber", 3)
    c.rect(177, 86, 181, 90, "gold", 4)
    c.rect(168, 98, 190, 100, "stone", 4)
    c.rect(178, 80, 180, 96, "stone", 2)
    # the flag
    c.rect(176, 0, 177, 20, "post", 2)
    for y in range(2, 14):
        for x in range(178, 178 + 22 - (y - 2) // 2):
            c.put(x, y, "cloth", 3 if (x - 178) % 10 < 7 else 4)
    c.rect(178, 6, 198, 8, "gold", 3)
    c.put(176, 0, "gold", 4)
    # small windows with shutters
    for wx in (118,):
        c.rect(wx - 8, 126, wx + 8, 146, "stone", 1)
        c.rect(wx - 6, 128, wx + 6, 144, "glass", 2)
        c.rect(wx - 6, 128, wx + 6, 130, "glass", 1)
        c.rect(wx - 1, 128, wx, 144, "stone", 3)
        for sx in (wx - 12, wx + 7):
            c.rect(sx, 126, sx + 4, 146, "post", 3)
            c.rect(sx, 126, sx, 146, "post", 4)
            c.rect(sx + 4, 126, sx + 4, 146, "post", 1)
        c.rect(wx - 9, 147, wx + 9, 149, "stone", 4)
    # the heavy door and the stone step
    kingdom_arch(c, 86, base - 1, 14, 46)
    c.rect(66, base + 1, 106, base + 3, "stone", 4)
    c.rect(66, base + 4, 106, base + 4, "stone", 1)
    lantern(c, 62, 130)
    # the road news board on the wall: a roofed board with pinned notices
    c.rect(18, 118, 52, 120, "post", 2)
    c.rect(18, 118, 52, 118, "post", 4)
    c.rect(14, 114, 56, 117, "roof", 3)
    c.rect(14, 114, 56, 114, "roof", 5)
    c.rect(18, 121, 52, 152, "post", 1)
    c.rect(20, 123, 50, 150, "post", 3)
    for k, (nx, ny, nw, nh) in enumerate(((22, 125, 9, 11), (34, 126, 8, 8), (44, 125, 5, 12), (23, 139, 8, 8),
                                          (35, 137, 12, 10), (24, 148, 0, 0))):
        if nw:
            c.rect(nx, ny, nx + nw - 1, ny + nh - 1, "cream", 4 if k % 2 else 3)
            c.put(nx + nw // 2, ny, "fruit", 3)
            for ly in range(ny + 3, ny + nh - 1, 2):
                c.rect(nx + 1, ly, nx + nw - 2, ly, "cream", 1)
    c.rect(18, 152, 21, base, "post", 2)
    c.rect(49, 152, 52, base, "post", 2)
    # a horn sign over the board (the carrier post)
    c.rect(26, 106, 44, 109, "gold", 3)
    c.rect(26, 106, 44, 106, "gold", 4)
    # the stall yard: two empty stall frames and a hitching rail with a trough
    for sx in (10, 62):
        for px_ in (sx, sx + 36):
            c.rect(px_, 170, px_ + 2, 197, "post", 2)
            c.rect(px_, 170, px_, 197, "post", 4)
            c.rect(px_ + 2, 170, px_ + 2, 197, "post", 1)
        c.rect(sx - 2, 168, sx + 40, 171, "post", 3)
        c.rect(sx - 2, 168, sx + 40, 168, "post", 4)
        c.rect(sx, 182, sx + 38, 183, "post", 3)
        c.rect(sx + 3, 190, sx + 33, 191, "post", 2)
    c.rect(130, 186, 190, 188, "post", 3)
    for x in (134, 160, 186):
        c.rect(x, 186, x + 1, 197, "post", 2)
    c.box(140, 190, 170, 197, ("post", 3), ("post", 1), ("post", 4))
    c.rect(142, 192, 168, 194, "water", 3)
    c.outline()
    return c


# ---- farm home options (10 by 7 footprint) ----------------------------------------------------
def player_burrow():
    """A larger Brimmer burrow in a hillside bank: round door, porch, round windows, two chimneys."""
    W, H = 176, 168
    c = C(W, H, 91)
    mound(c, 88, 82, 14, 62, 76, 138, footing=True, windows=[])
    window_round(c, 24, 100, r=6, flower_box=[("cloth", 4), ("gold", 3), ("linen", 4)])
    window_round(c, 152, 100, r=6, flower_box=[("azure", 3), ("cloth", 4), ("gold", 3)])
    window_round(c, 52, 72, r=5)
    window_round(c, 124, 72, r=5)
    chimney(c, 28, 4, 40)
    chimney(c, 134, 8, 44)
    door_round(c, 88, 138, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    hat_peg(c, 104, 122, 2)
    # a porch: two posts, a shingle canopy, a deck and a bench
    for px_ in (56, 118):
        c.rect(px_, 100, px_ + 2, 142, "post", 3)
        c.rect(px_, 100, px_, 142, "post", 4)
        c.rect(px_ + 2, 100, px_ + 2, 142, "post", 1)
    shingles(c, 50, 126, 88, 100, "roof", 4, 3, 2)
    c.rect(50, 101, 126, 102, "post", 2)
    c.rect(50, 101, 126, 101, "post", 4)
    c.rect(54, 142, 122, 148, "post", 3)
    c.rect(54, 142, 122, 142, "post", 4)
    c.rect(54, 148, 122, 148, "post", 1)
    bench(c, 60, 130, 18)
    # garden bits: a plot at the left, a barrel and a cart-wheel flowerbed at the right
    for k in range(2):
        y = 152 + k * 5
        c.rect(6, y, 44, y + 2, "soil", 3)
        c.rect(6, y + 2, 44, y + 2, "soil", 1)
        for x in range(8, 44, 5):
            c.rect(x, y - 2, x + 1, y, "crop", 3 + k)
    barrel(c, 140, 148, 9, 12)
    sack(c, 154, 150, 11, 14, "cream", 3)
    for k in range(4):
        c.rect(78 + (k % 2) * 4, 152 + k * 3, 86 + (k % 2) * 4, 153 + k * 3, "stone", 3)
    c.outline()
    return c


def cottage_burrow(cot_idx):
    """The thatched cottage front set into a turf bank at the back."""
    W, H = 208, 176
    c = C(W, H, 92)
    mound(c, 104, 100, 4, 50, 70, 128, footing=True, windows=[])
    window_round(c, 12, 98, r=5)
    window_round(c, 196, 98, r=5)
    chimney(c, 150, 0, 22, w=9, smoke=False)
    chimney(c, 44, 2, 26, w=9, smoke=False)
    ox, oy = 24, H - cot_idx.shape[0]
    for y in range(cot_idx.shape[0]):
        for x in range(cot_idx.shape[1]):
            if cot_idx[y, x]:
                c.a[oy + y, ox + x] = cot_idx[y, x]
    c.outline()
    return c


# ---- MB2b: Long Table wider and lower, library L1 and L2, farm home blends D and E --------------
def long_table2(ruined):
    """16 tiles wide (canvas 288), roof about 60 percent of the MB2 height (86 against 142)."""
    W, H = 288, 212
    c = C(W, H, 81 if ruined else 82)
    rng = c.rng
    base = H - 1
    ridge, eave = 24, 110
    xr0, xr1, xe0, xe1 = 78, 210, 4, 283
    wt, wb = eave + 1, base  # wall top and bottom

    def hole(x, y):
        if not ruined:
            return False
        edge_r = 168 + 14 * math.sin(y * 0.31) + (y % 7)
        edge_l = 58 + 10 * math.sin(y * 0.23) + (y % 5)
        return y > ridge + 18 and edge_l < x < edge_r + (y - 42) * 0.25 and y < eave + 1 and not (y > eave - 10 and x < 74)
    if ruined:
        for y in range(ridge, eave + 1):
            for x in range(xr0 - 40, xe1 + 1):
                if hole(x, y):
                    c.put(x, y, "wall", 0 if (x + y) % 5 else 1)
    hip_roof(c, ridge, eave, xr0, xr1, xe0, xe1, "roof", hole if ruined else None, seed=3)
    if ruined:
        for xe in range(36, 206, 11):
            xr = 144 + (xe - 144) * 0.5
            for y in range(eave, ridge, -1):
                t = (eave - y) / (eave - ridge)
                x = int(xe + (xr - xe) * t)
                if hole(x, y) and hole(x, y - 1) and (y > ridge + 28 + (xe * 7) % 17):
                    c.put(x, y, "post", 3)
                    c.put(x + 1, y, "post", 1)
        c.rect(44, eave - 20, 214, eave - 18, "post", 2)
        c.rect(44, eave - 20, 214, eave - 20, "post", 4)
        for y in range(ridge, eave + 1):
            for x in range(xe0, xe1):
                if c.ramp_at(x, y) == "roof" and c.a[y, x + 1] != 0 and c.ramp_at(x + 1, y) == "wall":
                    c.put(x, y, "roof", 1)
        c.rect(166, 62, 191, 64, "post", 2)
        c.line(191, 64, 206, 78, "post", 2)
        for _ in range(50):
            x, y = int(rng.integers(xe0 + 4, xe1 - 4)), int(rng.integers(ridge + 14, eave))
            if c.ramp_at(x, y) == "roof":
                c.rect(x, y, x + 2, y + 1, "leaf", 2)
    # one stone chimney breaks the long roof; its smoke only when restored
    chimney(c, 228, 4, 60, w=13, smoke=not ruined, cap_extra=2)
    # the wall: big rough kingdom blocks, a corbel course, a plinth
    c.masonry(16, wt, 271, base, ch=7)
    c.rect(10, wt, 277, wt + 1, "stone", 4)
    c.rect(10, wt + 2, 277, wt + 4, "stone", 3)
    for x in range(12, 277, 8):
        c.rect(x, wt + 5, x + 3, wt + 7, "stone", 2)
    c.rect(10, wt + 8, 277, wt + 8, "stone", 1)
    c.rect(16, base - 13, 271, base, "stone", 2)
    c.rect(16, base - 13, 271, base - 13, "stone", 4)
    c.masonry(16, base - 12, 271, base, ch=6)
    for bx in (6, 64, 212, 268):
        buttress(c, bx, wt + 5, base, 14 if bx in (6, 268) else 12)
    states = ["lit"] * 4
    if ruined:
        states = ["dark", "boarded", "dark", "dark"]
    for wx, st in zip((40, 92, 196, 248), states):
        arched_window(c, wx, 180, 12, 50, st)
    kingdom_arch(c, 144, base - 1, 20, 58, open_dark=ruined)
    if ruined:
        for y in range(base - 33, base - 1):
            for x in range(126, 134):
                c.put(x, y, "post", 3 if (x + y) % 6 else 1)
        c.line(128, base - 31, 142, base - 3, "post", 1)
        c.rect(138, base - 9, 166, base - 6, "post", 2)
        for (rx, ry, k) in ((96, 206, 6), (108, 208, 5), (176, 207, 7), (188, 209, 4), (192, 202, 5), (156, 210, 4), (86, 209, 4)):
            c.disc(rx, ry, k, "stone", 2)
            c.disc(rx - 1, ry - 1, k - 2, "stone", 3)
            c.put(rx - 2, ry - 2, "stone", 4)
        for (rx, ry) in ((116, 208), (166, 209), (206, 208), (76, 206)):
            c.rect(rx, ry, rx + 6, ry + 2, "roof", 2)
            c.rect(rx, ry, rx + 6, ry, "roof", 3)
        for (hx, hy) in ((30, 136), (122, 132), (222, 145), (74, 172)):
            c.rect(hx, hy, hx + 7, hy + 4, "wall", 0)
            c.rect(hx - 1, hy - 1, hx + 8, hy - 1, "stone", 1)
        for (sx, sy) in ((116, 122), (166, 126), (262, 130)):
            c.line(sx, sy, sx + 6, sy + 22, "stone", 1)
        for ix, a0, a1, sd in ((20, 120, 210, 5), (76, 124, 205, 6), (116, 170, 202, 7), (156, 130, 202, 8),
                               (200, 136, 202, 9), (246, 116, 208, 10), (270, 130, 208, 11)):
            ivy(c, ix, a0, a1, sd, width=4, sway=8)
        for x in range(12, 120, 3):
            c.put(x, wt + int(rng.integers(0, 4)), "leaf", int(rng.choice([3, 4, 5])))
        for x in (136, 176, 220):
            c.rect(x, wt - 4, x + 2, wt - 1, "meadow", 4)
    else:
        lantern(c, 116, 148)
        lantern(c, 172, 148)
        for bx in (70, 218):
            c.rect(bx - 4, 124, bx + 5, 126, "post", 3)
            c.rect(bx - 4, 124, bx + 5, 124, "post", 4)
            for y in range(127, 167):
                hw = 4 - (max(0, y - 158) // 2)
                for x in range(bx - hw, bx + hw + 1):
                    c.put(x, y, *(("cloth", 3) if abs(x - bx) < hw else ("cloth", 1)))
            c.rect(bx - 1, 135, bx + 1, 140, "gold", 3)
            c.rect(bx, 133, bx, 142, "gold", 4)
            c.rect(bx - 3, 147, bx + 3, 147, "gold", 3)
        c.rect(143, 2, 144, ridge + 2, "post", 2)
        for y in range(4, 14):
            for x in range(145, 145 + 22 - (y - 4) // 3):
                c.put(x, y, "cloth", 3 if (x - 145) % 8 < 6 else 4)
        c.rect(145, 7, 164, 8, "gold", 3)
        c.put(143, 1, "gold", 4)
        for wx in (40, 248):
            flower_boxes(c, wx - 13, 184, 26, [("cloth", 4), ("gold", 3), ("linen", 4)])
    c.outline()
    return c


def lamp_post(c, lx, top=140):
    """The always lit dwarf lamp: a square stone post and an amber iron lantern."""
    for yy in range(top + 10, top + 52):
        for xx in range(lx - 17, lx + 18):
            if (xx - lx) ** 2 + (yy - top - 10) ** 2 <= 289 and (xx + yy) % 2 == 0 and c.ramp_at(xx, yy) in ("stone", "turf", "dirt"):
                c.put(xx, yy, "amber", 1)
    c.rect(lx - 3, top + 12, lx + 3, top + 29, "stone", 3)
    c.rect(lx - 3, top + 12, lx - 3, top + 29, "stone", 4)
    c.rect(lx + 3, top + 12, lx + 3, top + 29, "stone", 1)
    c.rect(lx - 5, top + 28, lx + 5, top + 30, "stone", 4)
    c.rect(lx - 5, top + 31, lx + 5, top + 31, "stone", 1)
    c.rect(lx - 5, top, lx + 5, top + 11, "stone", 1)
    c.rect(lx - 4, top + 2, lx + 4, top + 10, "amber", 3)
    c.rect(lx - 2, top + 4, lx + 2, top + 8, "gold", 3)
    c.put(lx, top + 6, "gold", 4)
    c.rect(lx - 6, top - 2, lx + 6, top - 1, "stone", 4)
    c.rect(lx - 3, top - 4, lx + 3, top - 3, "stone", 3)
    c.rect(lx - 1, top - 6, lx + 1, top - 5, "stone", 2)
    c.rect(lx - 5, top, lx - 5, top + 11, "stone", 2)


def meander(c, x0, x1, y0, y1):
    """A stepped meander carved in a lintel."""
    for x in range(x0, x1 - 3, 6):
        c.rect(x, y0, x + 3, y0, "stone", 1)
        c.rect(x, y0, x, y1, "stone", 1)
        c.rect(x, y1, x + 3, y1, "stone", 1)
        c.rect(x + 3, y0 + (y1 - y0) // 2, x + 3, y1, "stone", 1)


def deep_window(c, cx, y0, y1, hw=7):
    """A small deep window: a thick dressed frame, a dark reveal, a lit pane, a heavy sill."""
    c.rect(cx - hw - 3, y0 - 3, cx + hw + 3, y1 + 2, "stone", 1)
    c.rect(cx - hw - 2, y0 - 2, cx + hw + 2, y1 + 1, "stone", 3)
    c.rect(cx - hw - 2, y0 - 2, cx + hw + 2, y0 - 2, "stone", 4)
    c.rect(cx - hw, y0, cx + hw, y1, "stone", 1)
    c.rect(cx - hw + 3, y0 + 3, cx + hw, y1, "glass", 2)
    c.rect(cx - hw + 3, y0 + 3, cx + hw, y0 + 4, "glass", 1)
    c.rect(cx - hw + 3, y0 + 3 + (y1 - y0) // 2, cx + hw, y0 + 4 + (y1 - y0) // 2, "stone", 2)
    c.rect(cx + 1, y0 + 3, cx + 1, y1, "stone", 2)
    c.rect(cx - hw + 4, y1 - 3, cx - hw + 6, y1 - 1, "amber", 1)
    c.rect(cx - hw - 4, y1 + 3, cx + hw + 4, y1 + 5, "stone", 4)
    c.rect(cx - hw - 4, y1 + 6, cx + hw + 4, y1 + 6, "stone", 1)


def library_l1():
    """Steep stone flag pitched roof, a carved gable toward the street, round arched bronze door."""
    W, H = 176, 176
    c = C(W, H, 62)
    # chimney behind the right slope
    chimney(c, 114, 2, 56, w=13, smoke=False, cap_extra=2)
    peak, eave = 6, 80
    g = C(W, H, 63)
    ashlar(g, 4, peak, 171, eave, ch=5, bw=12, tone=1)
    inside = np.zeros((H, W), bool)
    for y in range(peak, eave + 1):
        half = 3 + (y - peak) / (eave - peak) * 80
        inside[y, int(88 - half):int(88 + half) + 1] = True
        # roof flag band along both slopes, lit on the left
        bw_ = 13
        for x in range(int(88 - half), int(88 - half) + bw_):
            row, v = (y - peak) // 6, (y - peak) % 6
            u = (x + (6 if row % 2 else 0)) % 12
            s = 2 if (v == 5 or u == 0) else 4 if v == 0 else 3
            if x < int(88 - half) + 2:
                s = 4 if v else 5
            g.put(x, y, "roof", min(s + 1, 5))
        for x in range(int(88 + half) - bw_ + 1, int(88 + half) + 1):
            row, v = (y - peak) // 6, (y - peak) % 6
            u = (x + (6 if row % 2 else 0)) % 12
            s = 2 if (v == 5 or u == 0) else 3 if v == 0 else 2
            if x > int(88 + half) - 2:
                s = 1
            g.put(x, y, "roof", s)
    # a carved ring window in the gable and a raised stone chevron under the slopes
    g.disc(88, 52, 11, "stone", 1)
    g.disc(88, 52, 9.6, "stone", 4)
    g.disc(88, 52, 7.4, "wall", 0)
    g.disc(90, 54, 5.4, "glass", 2)
    g.rect(88, 43, 88, 61, "stone", 3)
    g.rect(79, 52, 97, 52, "stone", 3)
    for k in range(0, 360, 45):  # carved studs round the ring
        a = math.radians(k)
        g.put(int(88 + 13.2 * math.cos(a)), int(52 + 13.2 * math.sin(a)), "stone", 1)
    for y in range(peak, eave + 1):
        for x in range(W):
            if inside[y, x] and g.a[y, x]:
                c.a[y, x] = g.a[y, x]
    # finial at the peak
    c.rect(86, peak - 4, 90, peak - 1, "stone", 3)
    c.rect(87, peak - 6, 89, peak - 5, "stone", 4)
    # string course and the wall
    c.rect(2, eave + 1, 173, eave + 3, "stone", 4)
    c.rect(2, eave + 4, 173, eave + 4, "stone", 1)
    ashlar(c, 8, eave + 5, 167, 175, ch=4, bw=10)
    for px_ in (8, 154):
        ashlar(c, px_, eave + 5, px_ + 13, 175, ch=8, bw=14, tone=3)
        c.rect(px_ - 1, eave + 5, px_ + 14, eave + 6, "stone", 4)
    ashlar(c, 8, 164, 167, 175, ch=6, bw=20, tone=1)
    c.rect(8, 163, 167, 163, "stone", 4)
    # small deep windows
    for wx in (40, 140):
        deep_window(c, wx, 108, 128)
    # heavy round arched door with bronze bands, a carved lintel above the arch
    kingdom_arch(c, 88, 166, 16, 44, strap=("gold", 2), strap_lo=("gold", 1), pull=("gold", 4))
    c.rect(54, 108, 122, 116, "stone", 3)
    c.rect(54, 108, 122, 108, "stone", 4)
    c.rect(54, 116, 122, 116, "stone", 1)
    c.rect(54, 108, 54, 116, "stone", 1)
    c.rect(122, 108, 122, 116, "stone", 1)
    meander(c, 58, 120, 111, 114)
    for k, (w, y) in enumerate(((20, 167), (24, 169), (28, 172))):
        c.rect(88 - w, y, 88 + w, y + 1, "stone", 4)
        c.rect(88 - w, y + 2, 88 + w, y + (2 if k < 2 else 3), "stone", 2)
    lamp_post(c, 122, 140)
    c.outline()
    return c


def library_l2():
    """Built into a rock outcrop: a dressed stone front set into the rock, turf above, a lamp."""
    W, H = 176, 176
    c = C(W, H, 64)
    rng = c.rng

    def top(x):
        t = smooth(abs(x - 70) / 110)
        return int(8 + 48 * t + 4 * math.sin(x * 0.21) + 3 * math.sin(x * 0.57))
    mask = np.zeros((H, W), bool)
    for x in range(W):
        mask[top(x):, x] = True
    dist = np.full((H, W), 9)
    for x in range(W):
        for y in range(top(x), min(H, top(x) + 4)):
            dist[y, x] = y - top(x)
    for y in range(top(0), H):
        for x in (0, W - 1):
            pass
    jit = [int(rng.integers(0, 5)) for _ in range(40)]
    for y in range(H):
        for x in range(W):
            if not mask[y, x]:
                continue
            yy = y + (x // 23) * 3 + jit[x // 23]
            blk = (yy // 9 + (x // 23) * 2) % 4
            s = 3 if blk else 2
            if x + y * 0.7 < 70:
                s = min(4, s + 1)
            if yy % 9 == 0:
                s = 1
            elif yy % 9 == 1 and s < 4:
                s = min(4, s + 1)
            if (x // 23) != ((x - 1) // 23) and rng.random() < 0.3:
                s = 1
            if rng.random() < 0.06:
                s = int(np.clip(s + rng.choice([-1, 1]), 1, 4))
            c.put(x, y, "stone", s)
    # moss and cracks in the rock
    for _ in range(90):
        x, y = int(rng.integers(0, W - 4)), int(rng.integers(50, 170))
        if mask[y, x]:
            c.rect(x, y, x + 2, y + 1, "leaf", int(rng.choice([2, 3])))
    for sx, sy, ln in ((12, 80, 30), (158, 70, 26), (60, 40, 26)):
        c.line(sx, sy, sx + 4, sy + ln, "stone", 1)
    # turf cap with a scalloped lip, a dirt edge under it
    for x in range(W):
        te = top(x) + 17 + int(round(1.5 * math.sin(x * 0.3) + rng.integers(-1, 2)))
        for y in range(top(x), te):
            d = y - top(x)
            s = 5 if x + y * 0.6 < 60 else 4 if rng.random() < 0.6 else 3
            if d <= 1:
                s = 2
            if te - y <= 2:
                s = min(s, 2)
            c.put(x, y, "turf", s)
            if rng.random() < 0.05:
                c.put(x, y, "turf", 6)
            if rng.random() < 0.012:
                c.put(x, y, "bloom", int(rng.choice([1, 2])))
        c.put(x, te, "dirt", 1)
        if rng.random() < 0.5:
            c.put(x, te + 1, "dirt", 2)
    # a shrub on top and tufts
    for (sx, sy, r) in ((128, top(128) + 2, 7), (138, top(138) + 3, 5), (28, top(28) + 3, 5)):
        c.disc(sx, sy - 2, r, "leaf", 3)
        c.disc(sx - 1, sy - 3, r - 2, "leaf", 4)
        c.put(sx - 2, sy - 4, "leaf", 5)
    # the dressed front, set into the rock
    fx0, fx1, fy0 = 28, 148, 98
    ashlar(c, fx0, fy0, fx1, 175, ch=4, bw=10)
    ashlar(c, fx0, 164, fx1, 175, ch=6, bw=20, tone=1)
    c.rect(fx0, 163, fx1, 163, "stone", 4)
    for x in (fx0, fx1 - 6):  # raised dressed edges
        ashlar(c, x, fy0 + 4, x + 6, 175, ch=8, bw=7, tone=2)
    # a carved lintel band across the front under the overhanging rock
    c.rect(fx0, 104, fx1, 112, "stone", 3)
    c.rect(fx0, 104, fx1, 104, "stone", 4)
    c.rect(fx0, 112, fx1, 112, "stone", 1)
    meander(c, fx0 + 4, fx1 - 2, 107, 110)
    # the rock overhang: a ragged lip of raw stone over the top of the front
    for x in range(fx0 - 8, fx1 + 9):
        lip = fy0 + int(round(3 * math.sin(x * 0.45) + 3 * math.sin(x * 0.13 + 1) + rng.integers(-1, 2)))
        for y in range(fy0 - 6, lip):
            s = 1 if lip - y <= 2 else (2 if (x // 9 + y // 7) % 2 else 3)
            c.put(x, y, "stone", s)
        c.put(x, lip, "stone", 1)
        c.put(x, lip + 1, "wall", 0) if rng.random() < 0.5 else None
    # door, windows, steps, lamp
    kingdom_arch(c, 88, 166, 15, 42, strap=("gold", 2), strap_lo=("gold", 1), pull=("gold", 4))
    for wx in (52, 124):
        deep_window(c, wx, 126, 142, hw=6)
    for k, (w, y) in enumerate(((19, 167), (23, 169), (27, 172))):
        c.rect(88 - w, y, 88 + w, y + 1, "stone", 4)
        c.rect(88 - w, y + 2, 88 + w, y + (2 if k < 2 else 3), "stone", 2)
    lamp_post(c, 114, 140)
    # boulders at the foot
    for (bx, by, r) in ((10, 170, 8), (22, 173, 5), (162, 171, 7), (150, 174, 4)):
        c.disc(bx, by, r, "stone", 2)
        c.disc(bx - 1, by - 1, r - 2, "stone", 3)
        c.put(bx - 2, by - 3, "stone", 4)
    c.outline()
    return c


def turf_roof(cot_idx):
    """D: the approved cottage with a turf roof (the Brimmer mound turf and sod edge) and round
    dormer windows. Same roof outline."""
    c = C(cot_idx.shape[1], cot_idx.shape[0], 93)
    c.a[:] = cot_idx
    h, w = c.h, c.w
    rng = c.rng
    lime = int(cot_idx[100, 25])
    # round windows in the dormers: clear the square ones
    for cx_ in (41, 120):
        c.a[80:94, cx_ - 11:cx_ + 11] = lime if px.RAMP_OF[lime] == "limewash" else lime
    mask = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            if c.a[y, x] and (px.RAMP_OF[c.a[y, x]] == "thatch"
                              or (y < 30 and px.RAMP_OF[c.a[y, x]] in ("siding", "bark", "dirt"))):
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
    bot = np.zeros((h, w), int)
    edge = mask.copy()
    edge[:-1, :] &= ~mask[1:, :]
    edge[-1, :] = mask[-1, :]
    bot[edge] = 1
    for k in (2, 3):
        nxt = np.zeros_like(mask)
        nxt[:-1, :] = mask[:-1, :] & (bot[1:, :] == k - 1)
        bot[nxt & (bot == 0)] = k
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                continue
            d = 0.6 * (x - 80) / 80 + 0.7 * (y - 13) / 80
            s = 5 if d < -0.15 else 4 if d < 0.25 else 3
            if rng.random() < 0.12:
                s = max(2, min(5, s + int(rng.choice([-1, 1]))))
            if dist[y, x] <= 2:
                s = 2 if dist[y, x] == 2 or (x + y) % 2 else 1
            if rng.random() < 0.05:
                c.put(x, y, "turf", 6)
            elif rng.random() < 0.012:
                c.put(x, y, "bloom", int(rng.choice([1, 2])))
            else:
                c.put(x, y, "turf", s)
            if bot[y, x] == 1:
                c.put(x, y, "dirt", 1)
            elif bot[y, x] == 2:
                c.put(x, y, "dirt", 2 if x % 3 else 3)
            elif bot[y, x] == 3:
                c.put(x, y, "turf", 2)
    for cx_ in (41, 120):
        window_round(c, cx_, 86, r=6)
        c.rect(cx_ - 8, 94, cx_ + 8, 94, "stone", 2)
    c.outline()
    return c


def cottage_bank(cot_idx):
    """E: the cottage's back half dug into a grassy bank that wraps the sides and back; thatch
    kept on the front; a round window into the bank; a chimney through the turf."""
    W, H = 224, 175
    oy, ox = H - cot_idx.shape[0], 32
    bank = C(W, H, 94)
    mound(bank, 112, 111, 2, 70, H, H - 1, footing=False, windows=[])
    cot = C(W, H, 95)
    cot.a[oy:, ox:ox + cot_idx.shape[1]] = cot_idx
    c = C(W, H, 96)
    cxc = ox + 80

    def visible(x, y):
        if not (ox + 14 <= x <= ox + 146):
            return False
        cut = oy + 34 + 24 * ((x - cxc) / 70.0) ** 2
        return y >= cut
    for y in range(H):
        for x in range(W):
            if visible(x, y) and cot.a[y, x]:
                c.a[y, x] = cot.a[y, x]
            elif bank.a[y, x]:
                c.a[y, x] = bank.a[y, x]
    # turf overhang along the seam: a dark turf edge with a dirt drip
    seam = []
    for y in range(H):
        for x in range(W):
            if not (visible(x, y) and cot.a[y, x]) and bank.a[y, x]:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if 0 <= xx < W and 0 <= yy < H and visible(xx, yy) and cot.a[yy, xx]:
                        seam.append((x, y))
                        break
    for x, y in seam:
        c.put(x, y, "dirt", 1)
        c.put(x + (1 if x > cxc else -1), y, "turf", 2) if y < oy + 70 else c.put(x + (1 if x > cxc else -1), y, "dirt", 2)
    # the thatch edge sits under a turf overhang: shade the thatch just below the cut
    for x in range(ox + 14, ox + 147):
        cut = int(oy + 34 + 24 * ((x - cxc) / 70.0) ** 2)
        for k in range(1, 4):
            if c.ramp_at(x, cut + k) == "thatch":
                c.put(x, cut + k, "thatch", max(1, 3 - k))
        c.put(x, cut - 1, "dirt", 1)
        c.put(x, cut - 2, "dirt", 2 if x % 3 else 3)
    # a round window into the bank at the left side and a chimney through the turf on the right
    window_round(c, 16, 120, r=6)
    chimney(c, 164, 4, 40, w=11, smoke=True, cap_extra=1)
    # a stone step and the same step as the cottage keeps (already in the cottage)
    c.outline()
    return c


# ---- kit sheet ---------------------------------------------------------------------------
# ---- MB3: Brimmer household variety (trade and wealth) -----------------------------------
def stone_patches(c, n, y0, y1, seed=5, big=1.0):
    """Stone showing through the turf: clumps of rock set on turf pixels only."""
    r = np.random.default_rng(seed)
    for _ in range(n * 6):
        if n <= 0:
            break
        x, y = int(r.integers(8, c.w - 8)), int(r.integers(y0, y1))
        if c.ramp_at(x, y) != "turf" or c.ramp_at(x - 3, y) != "turf" or c.ramp_at(x + 3, y) != "turf":
            continue
        k = float(r.choice([2, 3, 3, 4])) * big
        c.disc(x, y, k, "stone", 2)
        c.disc(x - 1, y - 1, k - 1.5, "stone", 3)
        c.put(x - 2, y - 2, "stone", 4)
        c.rect(x - int(k), y + int(k), x + int(k), y + int(k), "stone", 1)
        n -= 1


def paint_frame(c, cx, cy, r, ramp, delta=0):
    """Recolour the stone ring of a round window in a painted ramp."""
    for y in range(cy - r - 3, cy + r + 4):
        for x in range(cx - r - 3, cx + r + 4):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r + 2) ** 2 and c.ramp_at(x, y) == "stone":
                s = int(px.STEP_OF[c.a[y, x]])
                c.put(x, y, ramp, min(max(s + delta, 0), 5))


def crooked_chimney(c, x, top, bot, w=9, lean=0.12):
    t = C(c.w, c.h)
    chimney(t, x, top, bot, w=w)
    for y in range(c.h):
        sh = int(round((bot - y) * lean)) if y <= bot else 0
        for xx in range(c.w):
            if t.a[y, xx] and 0 <= xx + sh < c.w:
                c.a[y, xx + sh] = t.a[y, xx]


def carved_post(c, x, y0, y1, w=6, hi=("post", 4), body=("post", 3), lo=("post", 1)):
    c.rect(x, y0, x + w - 1, y1, *body)
    c.rect(x, y0, x, y1, *hi)
    c.rect(x + w - 1, y0, x + w - 1, y1, *lo)
    m = x + w // 2
    for yy in range(y0 + 6, y1 - 6, 9):  # carved diamonds
        c.put(m, yy - 2, *lo)
        c.put(m - 1, yy - 1, *lo)
        c.put(m + 1, yy - 1, *lo)
        c.put(m - 2, yy, *lo)
        c.put(m + 1, yy, *lo)
        c.put(m - 1, yy + 1, *lo)
        c.put(m, yy + 1, *lo)
        c.put(m, yy, "gold", 2)
    c.rect(x - 1, y0, x + w, y0 + 2, "post", 4)  # capital
    c.rect(x - 1, y0 + 2, x + w, y0 + 2, "post", 1)


def bargeboard(c, x0, x1, y):
    """A carved eave board: a plank with a scalloped lower edge and hanging drops."""
    c.rect(x0, y, x1, y + 4, "post", 3)
    c.rect(x0, y, x1, y, "post", 4)
    for x in range(x0, x1 + 1):
        o = x % 8
        if o in (2, 5):
            c.put(x, y + 2, "post", 1)  # pierced hole
        depth = (0, 3, 5, 6, 6, 5, 3, 0)[o]
        for k in range(depth):
            c.put(x, y + 5 + k, "post", 3 if k < depth - 1 else 1)
        if depth == 0:
            c.put(x, y + 4, "post", 1)
    c.rect(x0, y + 4, x1, y + 4, "post", 1)


def tiled(c, x0, x1, y0, y1, ramp="roof"):
    """Fish scale hung tiles on a wall."""
    for y in range(y0, y1 + 1):
        row = (y - y0) // 4
        v = (y - y0) % 4
        off = 3 if row % 2 else 0
        for x in range(x0, x1 + 1):
            u = (x + off) % 6
            s = 4 if v == 0 else 3
            if v == 3 or (v == 2 and u in (0, 5)):
                s = 1
            if u == 5 and v < 3:
                s = 2
            c.put(x, y, ramp, s)


def front_ground(c, y0):
    for x in range(c.w):
        for y in range(y0, c.h):
            if c.a[y, x] == 0:
                pass


def store3():
    W, H = 176, 168
    c = C(W, H, 31)
    mound(c, 88, 48, 3, 46, 74, 118, footing=False)
    window_round(c, 56, 89)
    window_round(c, 120, 89)
    chimney(c, 58, 12, 44, w=10)
    chimney(c, 108, 6, 40, w=10)
    x0, x1 = 8, 167
    shingles(c, x0 - 3, x1 + 3, 100, 112, "roof", 5, 4, 3, scallop=5)
    c.rect(x0 - 3, 113, x1 + 3, 114, "post", 2)
    c.rect(x0 - 3, 113, x1 + 3, 113, "post", 4)
    tiled(c, x0, x1, 115, 135)  # the tiled front, hung tiles
    c.planks(x0, 136, x1, 167, "siding", 4, 5, 3, pitch=4)
    c.rect(x0, 135, x1, 135, "post", 1)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 115, px_ + 5, 167, "post", 3)
        c.rect(px_, 115, px_, 167, "post", 4)
        c.rect(px_ + 5, 115, px_ + 5, 167, "post", 1)
    c.box(30, 121, 150, 131, ("paint", 3), ("post", 1), ("paint", 4))
    for x in range(36, 146, 8):
        c.put(x, 126, "gold", 3)
        c.put(x + 1, 126, "gold", 2)
    hat(c, 90, 132, 14, ("wool", 3), ("wool", 4), "cap", ("cloth", 3))
    c.box(24, 138, 84, 167, ("post", 3), ("post", 1))
    c.rect(26, 140, 82, 156, "post", 1)
    bay_goods(c, 28, 142, 80, 154)
    for mx in (45, 63):
        c.rect(mx, 140, mx + 1, 156, "post", 3)
    c.rect(24, 156, 84, 157, "post", 4)
    c.planks(26, 158, 82, 166, "post", 3, 4, 1, pitch=3)
    front_door(c, 98, 166, 20, 30, ("azure", 3), ("azure", 4), ("azure", 1))
    hat_peg(c, 124, 146, 3)
    c.box(130, 138, 152, 158, ("post", 3), ("post", 1), ("post", 4))
    c.rect(132, 140, 150, 156, "cream", 2)
    c.rect(133, 141, 149, 142, "fruit", 3)  # HELP WANTED strip
    for k, (nx, ny, nw, nh) in enumerate(((133, 144, 7, 8), (142, 145, 7, 6), (134, 153, 6, 3), (143, 152, 7, 4))):
        c.rect(nx, ny, nx + nw - 1, ny + nh - 1, "cream", 4 if k % 2 else 3)
        for ly in range(ny + 2, ny + nh - 1, 2):
            c.rect(nx + 1, ly, nx + nw - 2, ly, "cream", 1)
    crate(c, 156, 152, 12, 12)
    crate(c, 150, 160, 10, 8)
    sack(c, 6, 150, 12, 17, "cream", 3)
    sack(c, 17, 154, 11, 13, "gold", 2)
    barrel(c, 86, 156, 9, 11)
    c.outline()
    return c


def hatter3():
    W, H = 176, 168
    c = C(W, H, 32)
    mound(c, 88, 62, 6, 46, 76, 118, footing=False)
    for wx in (44, 132):
        window_round(c, wx, 89)
        paint_frame(c, wx, 89, 5, "cloth", 0)
    window_round(c, 88, 62, r=4)
    paint_frame(c, 88, 62, 4, "gold", 0)
    chimney(c, 112, 3, 40)
    x0, x1 = 8, 167
    shingles(c, x0 - 3, x1 + 3, 100, 114, "roof", 5, 4, 3)
    c.rect(x0 - 3, 115, x1 + 3, 116, "root", 2)
    c.rect(x0 - 3, 115, x1 + 3, 115, "root", 4)
    # painted facade: wide bright boards, a different colour in each bay
    bays = [("azure", 3), ("cloth", 3), ("gold", 3), ("sage", 3), ("cloth", 3), ("azure", 3), ("gold", 3)]
    bw = (x1 - x0 + 1) // len(bays) + 1
    for y in range(117, 168):
        for x in range(x0, x1 + 1):
            r, s = bays[min((x - x0) // bw, len(bays) - 1)]
            u = (x - x0) % bw
            ss = s + 1 if u < 2 else s - 1 if u == bw - 1 else s
            if y < 121:
                ss = s - 1
            c.put(x, y, r, max(1, min(ss, 4)))
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "root", 3)
        c.rect(px_, 117, px_, 167, "root", 4)
        c.rect(px_ + 5, 117, px_ + 5, 167, "root", 1)
    awning(c, x0 + 6, x1 - 6, 120, 9, [("cloth", 3), ("linen", 3)])
    c.box(24, 138, 100, 164, ("root", 3), ("root", 1), ("root", 4))
    c.rect(27, 141, 97, 160, "glass", 1)
    for y in range(141, 161, 3):
        for x in range(27, 98):
            if (x + y) % 6 == 0:
                c.put(x, y, "glass", 2)
    c.rect(27, 150, 97, 150, "post", 3)  # a shelf: hats on two levels
    kinds = [("round", ("cloth", 3), ("cloth", 4)), ("top", ("hair", 2), ("hair", 3)), ("wide", ("azure", 3), ("azure", 4)),
             ("toque", ("linen", 3), ("linen", 4)), ("cap", ("gold", 3), ("gold", 4)), ("round", ("sage", 3), ("sage", 4))]
    for k, (kind, body, hi) in enumerate(kinds):
        hat(c, 33 + k * 12, 149, 9, body, hi, kind, ("gold", 3))
    c.rect(27, 160, 97, 161, "post", 3)
    stands = [(38, "round", ("cloth", 3), ("cloth", 4)), (54, "top", ("hair", 2), ("hair", 3)),
              (70, "wide", ("azure", 3), ("azure", 4)), (86, "toque", ("linen", 3), ("linen", 4))]
    for sx, kind, body, hi in stands:
        c.rect(sx, 154, sx, 159, "stone", 2)
        c.rect(sx - 3, 159, sx + 3, 159, "stone", 1)
        hat(c, sx, 154, 11, body, hi, kind, ("gold", 3))
    c.rect(26, 162, 98, 166, "root", 2)
    c.rect(98, 141, 98, 160, "root", 3)
    front_door(c, 110, 166, 20, 30, ("root", 3), ("root", 4), ("root", 1))
    bracket_sign(c, 166, 133, "top", ("hair", 2), ("hair", 3), 20, ("gold", 3))
    for k, col in enumerate((3, 4, 2, 1)):
        hat_peg(c, 134 + (k % 2) * 10, 144 + (k // 2) * 14, col)
    c.rect(150, 156, 150, 166, "post", 2)
    hat(c, 150, 156, 11, ("gold", 3), ("gold", 4), "wide", ("cloth", 3))
    c.rect(156, 160, 156, 166, "post", 2)
    hat(c, 156, 160, 9, ("sage", 3), ("sage", 4), "round")
    flower_boxes(c, 26, 162, 36, [("cloth", 4), ("gold", 3), ("linen", 4), ("azure", 3)])
    flower_boxes(c, 112, 140, 16, [("cloth", 4), ("gold", 3)])  # over the door
    c.outline()
    return c


def smithy3():
    W, H = 176, 168
    c = C(W, H, 33)
    mound(c, 88, 80, 30, 58, 80, 118, footing=False)
    stone_patches(c, 16, 38, 70, seed=7)
    window_round(c, 30, 92)
    window_round(c, 146, 92)
    chimney(c, 66, 22, 56, w=18, smoke=False, cap_extra=2)
    for k in range(6):
        c.put(75 + int(math.sin(k * 1.3) * 3), 18 - k * 2, "wool", 3 if k < 4 else 2)
        c.put(76 + int(math.sin(k * 1.3) * 3), 18 - k * 2, "wool", 2)
    x0, x1 = 8, 167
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
    c.masonry(x0, 117, x1, 167, ch=5)
    for px_ in (x0, x1 - 5):
        c.rect(px_, 117, px_ + 5, 167, "stone", 2)
        c.rect(px_, 117, px_, 167, "stone", 4)
    c.rect(x0, 117, x1, 119, "stone", 1)
    c.rect(34, 126, 118, 131, "post", 2)
    c.rect(34, 126, 118, 126, "post", 4)
    c.rect(34, 131, 118, 131, "post", 0)
    c.rect(37, 132, 115, 167, "wall", 0)
    for y in range(132, 168):
        for x in range(37, 116):
            if (x + y) % 4 == 0:
                c.put(x, y, "soil", 0)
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
    for y in range(160, 168):
        for x in range(60, 118):
            if (x + y) % 2 == 0:
                c.put(x, y, "amber", 1)
    # soot: dark streaks rising from the bay and the side door over the stone
    r = np.random.default_rng(3)
    for sx in list(range(34, 120, 3)) + list(range(142, 160, 3)):
        n = int(r.integers(4, 13)) if 34 <= sx <= 118 else int(r.integers(3, 8))
        top = 125 - n if 34 <= sx <= 118 else 140 - n
        for yy in range(max(117, top), 126 if sx <= 118 else 142):
            if c.ramp_at(sx, yy) == "stone":
                c.put(sx, yy, "stone", 0 if (yy - top) % 3 else 1)
    for sx in range(120, 140, 2):
        for yy in range(126, 126 + int(r.integers(2, 9))):
            if c.ramp_at(sx, yy) == "stone":
                c.put(sx, yy, "stone", 1)
    anvil(c, 52, 148)
    c.box(122, 148, 140, 166, ("post", 3), ("post", 1), ("post", 4))
    c.rect(124, 150, 138, 154, "water", 3)
    c.rect(124, 150, 138, 150, "water", 5)
    for yy in (158, 163):
        c.rect(122, yy, 140, yy, "stone", 1)
    front_door(c, 144, 166, 14, 26, ("post", 2), ("post", 3), ("post", 1), glass_top=False)
    for (ox, oy, k) in ((12, 160, 5), (20, 163, 4), (16, 154, 4), (26, 160, 3)):
        c.disc(ox, oy, k, "stone", 2)
        c.disc(ox - 1, oy - 1, k - 2, "stone", 3)
        c.put(ox - 2, oy - 2, "stone", 4)
    for (ox, oy) in ((14, 162), (23, 161), (19, 156)):
        c.rect(ox, oy, ox + 1, oy + 1, "amber", 3)
    bracket_sign(c, 164, 128, "cap", ("post", 3), ("post", 4), 14, ("stone", 1))
    hat_peg(c, 124, 128, 2)
    c.outline()
    return c


def inn3():
    W, H = 240, 232
    c = C(W, H, 34)
    # a grand double mound: a broad left hump and a taller right one
    mound(c, 84, 78, 26, 72, 104, 180, footing=False)
    mound(c, 172, 66, 6, 58, 100, 180, footing=False)
    for wx, wy in ((38, 120), (112, 122), (170, 118), (216, 120)):
        window_round(c, wx, wy, r=6)
    chimney(c, 58, 10, 66, w=16, cap_extra=2)
    chimney(c, 188, 0, 50, w=16, cap_extra=2)
    x0, x1 = 8, 231
    shingles(c, x0 - 3, x1 + 3, 130, 150, "shingle", 5, 4, 3, scallop=7)
    c.rect(x0 - 3, 151, x1 + 3, 152, "post", 2)
    c.rect(x0 - 3, 151, x1 + 3, 151, "post", 4)
    for y in range(153, 191):
        for x in range(x0, x1 + 1):
            s = 5 if (x * 5 + y * 3) % 13 else 4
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
    c.planks(x0, 193, x1, 231, "siding", 4, 5, 3, pitch=4)
    c.rect(x0, 193, x1, 195, "siding", 1)
    for px_ in (x0, x1 - 5, 60, 172):
        c.rect(px_, 193, px_ + 5, 231, "post", 3)
        c.rect(px_, 193, px_, 231, "post", 4)
        c.rect(px_ + 5, 193, px_ + 5, 231, "post", 1)
    for wx in (14, 192):
        c.box(wx, 200, wx + 28, 222, ("post", 2), ("post", 0))
        c.rect(wx + 2, 202, wx + 26, 220, "glass", 1)
        for lx in range(wx + 2, wx + 27, 8):
            c.rect(lx, 202, lx, 220, "post", 1)
        c.rect(wx + 2, 202, wx + 26, 203, "glass", 3)
        c.rect(wx + 5, 216, wx + 9, 220, "gold", 3)
    # the deep porch: a shaded recess, two carved posts and a shingled porch roof
    c.rect(78, 197, 162, 231, "post", 1)
    c.planks(80, 199, 160, 231, "siding", 2, 3, 1, pitch=4)
    front_door(c, 107, 230, 26, 50, ("azure", 2), ("azure", 3), ("azure", 1))
    c.rect(109, 200, 130, 202, "gold", 3)  # brass door plate, kick plate, studs and handle
    c.rect(109, 200, 130, 200, "gold", 4)
    c.rect(109, 224, 130, 229, "gold", 3)
    c.rect(109, 224, 130, 224, "gold", 4)
    for yy in range(206, 222, 5):
        for xx in (111, 128):
            c.rect(xx, yy, xx + 1, yy + 1, "gold", 4)
    c.rect(124, 212, 126, 217, "gold", 4)
    c.rect(78, 232 - 4, 162, 231, "post", 3)  # porch deck
    c.rect(78, 228, 162, 228, "post", 4)
    shingles(c, 70, 170, 182, 194, "shingle", 5, 4, 3, scallop=7)
    c.rect(70, 195, 170, 196, "post", 2)
    c.rect(70, 195, 170, 195, "post", 4)
    for fx in range(74, 168, 5):  # carved apron under the roof
        c.rect(fx, 197, fx + 2, 199 + (fx // 5 % 2) * 2, "post", 3)
    carved_post(c, 72, 197, 231)
    carved_post(c, 160, 197, 231)
    for lx in (96, 142):  # brass lanterns
        c.rect(lx + 1, 197, lx + 1, 201, "stone", 1)
        c.box(lx - 2, 202, lx + 4, 210, ("gold", 3), ("gold", 1), ("gold", 4))
        c.rect(lx, 204, lx + 2, 208, "amber", 3)
    bracket_sign(c, 66, 202, "toque", ("gold", 3), ("gold", 4), 18, ("cloth", 3))
    # polished brass trim: the sign bracket, door ring and a bell by the road posts
    hat_peg(c, 176, 214, 3)
    bench(c, 4, 222, 24)
    barrel(c, 192, 218, 12, 13)
    c.rect(187, 215, 209, 217, "post", 4)
    c.rect(187, 217, 209, 217, "post", 1)
    sack(c, 210, 216, 10, 14, "cream", 3)
    barrel(c, 222, 218, 10, 13)
    c.rect(219, 214, 231, 216, "post", 4)
    c.outline()
    return c


def sawmill3():
    W, H = 240, 208
    c = C(W, H, 35)
    # a long low mound
    mound(c, 100, 94, 44, 74, 104, 150, footing=False)
    window_round(c, 30, 118)
    window_round(c, 170, 118)
    chimney(c, 100, 22, 66, w=12)
    x0, x1 = 8, 192
    shingles(c, x0 - 3, x1 + 3, 124, 138, "shingle", 4, 3, 2, scallop=8)
    c.rect(x0 - 3, 139, x1 + 3, 140, "post", 2)
    c.rect(x0 - 3, 139, x1 + 3, 139, "post", 4)
    bargeboard(c, x0 - 3, x1 + 3, 141)
    c.rect(x0, 148, x1, 207, "wall", 0)
    for y in range(148, 208):
        for x in range(x0, x1 + 1):
            if (x * 3 + y) % 5 == 0:
                c.put(x, y, "soil", 0)
    # the house end on the left: planks, a carved door surround and a timber porch
    c.planks(x0, 148, 66, 207, "siding", 4, 5, 3, pitch=4)
    door_round(c, 36, 206, ("amber", 3), ("amber", 4), ("amber", 1))
    for dy in range(176, 207, 4):  # carved dentils up the door surround
        c.rect(14, dy, 16, dy + 1, "post", 4)
        c.rect(56, dy, 58, dy + 1, "post", 4)
    c.rect(14, 170, 58, 172, "post", 2)
    for dx in range(14, 59, 3):
        c.put(dx, 173, "post", 1)
        c.put(dx, 174, "post", 3)
    shingles(c, 8, 70, 154, 164, "shingle", 4, 3, 2, scallop=8)
    c.rect(8, 165, 70, 166, "post", 2)
    bargeboard(c, 8, 70, 167)
    # open workshop on the right
    for sy in (172, 178):
        c.rect(78, sy, 150, sy + 6, "post", 2)
    c.rect(70, 182, 150, 188, "post", 2)
    c.rect(70, 182, 150, 182, "post", 4)
    c.rect(70, 189, 150, 192, "post", 1)
    c.rect(78, 170, 160, 181, "bark", 3)
    c.rect(78, 170, 160, 170, "bark", 5)
    c.rect(156, 170, 160, 181, "dirt", 3)
    c.disc(116, 170, 11, "stone", 3)
    c.ring(116, 170, 10, "stone", 4)
    c.disc(116, 170, 2, "stone", 1)
    for k in range(12):
        a = k * math.pi / 6
        c.put(round(116 + 11.5 * math.cos(a)), round(170 + 11.5 * math.sin(a)), "stone", 4)
    for px_ in (66, 106, 150, x1 - 5):
        carved_post(c, px_, 148, 207)
    c.rect(66, 148, x1, 153, "post", 2)
    c.rect(66, 148, x1, 148, "post", 4)
    c.rect(66, 153, x1, 153, "post", 0)
    for k in range(10):  # pierced trim along the front beam
        c.rect(72 + k * 12, 150, 75 + k * 12, 151, "post", 4)
    for row, n in enumerate((4, 5, 3)):
        for k in range(n):
            logs_end(c, 80 + k * 8 + row * 4, 202 - row * 7, 4)
    c.rect(124, 190, 188, 205, "siding", 5)
    for y in range(190, 206, 3):
        c.rect(124, y, 188, y, "siding", 3)
    c.rect(124, 190, 188, 190, "siding", 7)
    c.rect(124, 205, 188, 205, "siding", 1)
    c.rect(124, 190, 124, 205, "siding", 1)
    c.rect(188, 190, 188, 205, "siding", 1)
    for y in range(120, 208):
        for x in range(196, 240):
            s = 3 if (x + y // 2) % 5 else 4
            if (x * 7 + y * 3) % 17 == 0:
                s = 6
            c.put(x, y, "water", s)
    c.rect(196, 120, 196, 207, "stone", 1)
    c.rect(197, 120, 198, 207, "stone", 2)
    wcx, wcy, wr = 216, 172, 28
    c.disc(wcx, wcy + 6, wr - 4, "water", 2)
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
    for k in range(9):
        c.put(wcx - 9 + k * 2, wcy + wr + 1 + (k % 2), "water", 7)
    hat_peg(c, 62, 190, 2)
    bracket_sign(c, 100, 112, "wide", ("post", 3), ("post", 4), 14, ("cloth", 3))
    c.outline()
    return c


def gardener3():
    c = C(BW, BH, 41)
    mound(c, 56, 50, 12, 46, 62, 84)
    # roof garden: tilled rows and a few flowers on top of the mound
    for k, y in enumerate((20, 27, 34, 41)):
        for x in range(20, 94):
            if c.ramp_at(x, y) == "turf" and c.ramp_at(x, y + 2) == "turf":
                c.put(x, y, "soil", 3)
                c.put(x, y + 1, "soil", 3)
                c.put(x, y + 2, "soil", 1)
                if x % 5 == k % 5:
                    c.put(x, y - 2, "crop", 4)
                    c.put(x, y - 1, "crop", 3)
                    c.put(x + 1, y - 1, "crop", 4)
                if x % 9 == 4 and k % 2:
                    c.put(x, y - 2, "bloom", 1 + (x // 9) % 2)
    chimney(c, 86, 4, 34, w=8)
    window_round(c, 22, 72, flower_box=[("cloth", 4), ("gold", 3), ("linen", 4)])
    window_round(c, 90, 72, flower_box=[("azure", 3), ("cloth", 4), ("gold", 3)])
    door_round(c, 56, 84, ("cloth", 3), ("cloth", 4), ("cloth", 1))
    hat_peg(c, 70, 66, 2)
    for k in range(3):  # vegetable patch at the left
        y = 90 + k * 4
        c.rect(4, y, 28, y + 2, "soil", 3)
        c.rect(4, y + 2, 28, y + 2, "soil", 1)
        for x in range(6, 28, 5):
            c.put(x, y - 1, "crop", 4)
            c.put(x + 1, y - 1, "crop", 3)
            c.put(x, y, "crop", 2)
    for fx in (68, 90):  # two cold frames by the door: a low box under a slanted pane
        c.rect(fx, 88, fx + 17, 96, "post", 3)
        c.rect(fx, 96, fx + 17, 96, "post", 1)
        for k in range(8):
            c.rect(fx + 1, 87 - k // 3 + 3, fx + 16, 87 - k // 3 + 3, "glass", 1 + (k % 2))
        c.rect(fx, 84, fx + 17, 84, "post", 4)
        c.rect(fx + 1, 85, fx + 16, 90, "glass", 1)
        c.rect(fx + 1, 85, fx + 16, 85, "glass", 3)
        c.rect(fx + 8, 85, fx + 8, 90, "post", 3)
        c.rect(fx + 2, 91, fx + 15, 93, "crop", 3)
    c.rect(100, 98, 104, 100, "stone", 3)
    for k in range(4):
        c.rect(52 + (k % 2) * 4, 90 + k * 3, 60 + (k % 2) * 4, 91 + k * 3, "stone", 3)
    c.outline()
    return c


def retired3():
    c = C(BW, BH, 42)
    mound(c, 56, 52, 36, 62, 68, 86, footing=False)
    # a deep sunk house: grass banked up the front, moss on turf
    r = np.random.default_rng(9)
    for _ in range(150):
        x, y = int(r.integers(6, 106)), int(r.integers(38, 70))
        if c.ramp_at(x, y) == "turf":
            c.disc(x, y, float(r.choice([1, 2, 2])), "leaf", int(r.choice([2, 3, 3])))
    for x in range(4, 108):
        for y in range(80, 88):
            if y - 80 > 2 * math.sin(x * 0.4) + 2 and 0 <= y < c.h:
                c.put(x, y, "grass", 2 if (x + y) % 3 else 3)
    window_round(c, 22, 74)
    window_round(c, 88, 74)
    chimney(c, 28, 20, 52, w=8)
    door_round(c, 56, 86, ("azure", 2), ("azure", 3), ("azure", 1))
    hat_peg(c, 74, 72, 1)
    for px_ in (37, 75):
        c.rect(px_, 62, px_ + 2, 90, "post", 3)
        c.rect(px_, 62, px_, 90, "post", 4)
        c.rect(px_ + 2, 62, px_ + 2, 90, "post", 1)
    shingles(c, 32, 82, 54, 62, "roof", 4, 3, 2)
    c.rect(32, 63, 82, 64, "post", 2)
    c.rect(32, 63, 82, 63, "post", 4)
    c.rect(36, 90, 80, 94, "post", 3)
    c.rect(36, 90, 80, 90, "post", 4)
    c.rect(36, 94, 80, 94, "post", 1)
    for x in (40, 68):
        c.rect(x + 1, 76, x + 2, 88, "post", 2)
        c.rect(x + 1, 76, x + 1, 88, "post", 3)
        c.rect(x + 2, 85, x + 10, 86, "post", 3)
        c.rect(x + 10, 76, x + 10, 86, "post", 2)
        c.line(x - 1, 92, x + 4, 94, "post", 1)
        c.line(x + 4, 94, x + 10, 94, "post", 1)
        c.line(x + 10, 94, x + 13, 91, "post", 1)
        c.rect(x + 2, 82, x + 8, 84, "cloth", 3)
    c.rect(92, 80, 93, 102, "post", 2)
    c.rect(108, 80, 109, 102, "post", 2)
    c.line(93, 81, 108, 83, "stone", 3)
    for x, col in ((95, ("linen", 4)), (99, ("cloth", 3)), (103, ("linen", 3))):
        c.rect(x, 83, x + 3, 90, *col)
        c.rect(x, 83, x + 3, 83, "linen", 2)
        c.rect(x + 3, 84, x + 3, 90, col[0], max(1, col[1] - 2))
    # an old crooked tree at the left corner, and a trim hedge
    for k in range(26):
        tx = 12 + int(5 * math.sin(k * 0.22)) - k // 6
        c.rect(tx, 100 - k, tx + 4, 100 - k, "bark", 3 if k % 3 else 2)
    c.line(8, 78, 2, 70, "bark", 2)
    c.line(9, 80, 22, 70, "bark", 2)
    for (cx, cy, rad) in ((4, 66, 7), (16, 62, 9), (26, 70, 6), (8, 76, 6)):
        c.disc(cx, cy, rad, "leaf", 3)
        c.disc(cx - 2, cy - 2, rad - 3, "leaf", 4)
    c.rect(4, 100, 20, 100, "bark", 1)
    for x in range(30, 90):  # the hedge, clipped square
        c.rect(x, 97, x, 102, "leaf", 3 if (x // 3) % 2 else 4)
    c.rect(30, 97, 89, 97, "leaf", 5)
    c.rect(30, 102, 89, 102, "leaf", 1)
    c.outline()
    return c


def young3():
    c = C(BW, BH, 43)
    mound(c, 24, 20, 32, 56, 64, 86, footing=False)  # a lopsided pair: a low hump left,
    mound(c, 48, 26, 18, 52, 64, 86, footing=False)  # a taller one right
    c.masonry(8, 80, 72, 86, ch=3)
    window_round(c, 16, 72, r=4)
    window_round(c, 62, 72, r=4)
    crooked_chimney(c, 40, 4, 40, w=8, lean=0.18)
    # a small door, patched with a bright plank and a board across the foot
    door_round(c, 40, 86, ("gold", 3), ("gold", 4), ("gold", 1))
    c.rect(34, 80, 40, 86, "cloth", 3)
    c.rect(34, 80, 40, 80, "cloth", 4)
    c.line(34, 86, 40, 80, "post", 1)
    c.rect(32, 70, 33, 71, "stone", 1)
    hat_peg(c, 54, 66, 3)
    # the lean-to of odd planks
    c.rect(78, 54, 110, 92, "post", 1)
    r = np.random.default_rng(4)
    x = 80
    while x < 109:
        w = int(r.integers(3, 6))
        ramp, step = [("siding", 4), ("siding", 5), ("post", 3), ("wall", 3), ("siding", 3), ("amber", 2)][int(r.integers(0, 6))]
        top = 62 + int(r.integers(0, 3)) - (x - 80) // 8
        c.rect(x, top, min(x + w - 2, 109), 92, ramp, step)
        x += w
    shingles(c, 74, 112, 50, 60, "shingle", 5, 4, 2)
    c.rect(78, 61, 111, 62, "post", 1)
    c.rect(82, 70, 104, 90, "wall", 0)
    c.rect(82, 70, 104, 71, "post", 1)
    c.line(86, 90, 86, 74, "stone", 3)
    c.rect(85, 72, 87, 74, "stone", 4)
    c.line(96, 90, 98, 74, "post", 3)
    c.rect(96, 72, 100, 73, "stone", 3)
    c.box(52, 88, 74, 94, ("post", 3), ("post", 1), ("post", 4))
    c.line(52, 92, 42, 96, "post", 2)
    c.line(52, 93, 42, 97, "post", 2)
    for wx in (58, 70):
        c.disc(wx, 98, 4, "post", 1)
        c.disc(wx, 98, 2.5, "post", 3)
        c.put(wx, 98, "stone", 3)
    for x in (54, 61):
        c.rect(x, 86, x + 5, 88, "crop", 3)
    crate(c, 80, 92, 10, 9)
    crate(c, 91, 92, 10, 9)
    crate(c, 85, 84, 10, 8)
    crate(c, 102, 94, 8, 7)
    c.outline()
    return c


def mb3():
    made = {"brimmer-inn": inn3(), "brimmer-sawmill": sawmill3(), "brimmer-store": store3(),
            "brimmer-hatter": hatter3(), "brimmer-smithy": smithy3(), "brimmer-gardener": gardener3(),
            "brimmer-retired": retired3(), "brimmer-young": young3()}
    im = {}
    for name, c in made.items():
        im[name] = rgba(c.a)
        im[name].save(os.path.join(OUT, name.replace("brimmer-", "mb3-") + ".png"))
    sheet_set(3, "mb3-brimmer-variety-3x.png", [
        [("inn 14x10", im["brimmer-inn"]), ("sawmill and carpenter 14x10", im["brimmer-sawmill"]),
         ("general store 10x8", im["brimmer-store"]), ("hatter 10x8", im["brimmer-hatter"])],
        [("smithy 10x8", im["brimmer-smithy"]), ("gardener 6x5", im["brimmer-gardener"]),
         ("retired 6x5", im["brimmer-retired"]), ("young adults 6x5", im["brimmer-young"])],
    ], fs=8)
    street([im["brimmer-store"], im["brimmer-hatter"], im["brimmer-smithy"], im["brimmer-retired"],
            im["brimmer-young"]], 3, "mb3-street-3x.png")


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


def sheet_set(scale, name, cols_layout, fs=10):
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
    f = font(fs * (1 if scale == 1 else 2))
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


def street(items, scale, name="mb1-street-3x.png"):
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
    sheet.save(os.path.join(REVIEW, name))


def mb2(imgs, cot):
    cot_idx = px.read_indexed(os.path.join(ROOT, "art-source", "objects", "cottage.png"))
    made = {"elf-healer": healer(), "dwarf-library": library(), "long-table-ruined": long_table(True),
            "long-table-restored": long_table(False), "outpost": outpost(), "farm-burrow": player_burrow(),
            "farm-cottage-burrow": cottage_burrow(cot_idx)}
    for name, c in made.items():
        imgs[name] = rgba(c.a)
        imgs[name].save(os.path.join(OUT, name + ".png"))
    sheet_set(3, "mb2-peoples-3x.png", [
        [("Brimmer: burrow", imgs["burrow-gardener"]), ("Brimmer: shop", imgs["shop-hatter"]),
         ("Elf: healer", imgs["elf-healer"]), ("Dwarf: library", imgs["dwarf-library"])],
        [("Old kingdom: Outpost", imgs["outpost"]), ("Old kingdom: Long Table (restored)", imgs["long-table-restored"])],
    ], fs=7)
    sheet_set(3, "mb2-long-table-3x.png", [[("ruined (start)", imgs["long-table-ruined"]),
                                              ("restored (bundles done)", imgs["long-table-restored"])]], fs=8)
    sheet_set(3, "mb2-farm-home-3x.png", [[("A: approved cottage", cot),
                                             ("B: player burrow", imgs["farm-burrow"]),
                                             ("C: cottage with burrow", imgs["farm-cottage-burrow"])]], fs=8)


def mb2b(imgs, cot_img):
    cot_idx = px.read_indexed(os.path.join(ROOT, "art-source", "objects", "cottage.png"))
    made = {"long-table2-ruined": long_table2(True), "long-table2-restored": long_table2(False),
            "library-l1": library_l1(), "library-l2": library_l2(), "farm-turf-roof": turf_roof(cot_idx),
            "farm-bank": cottage_bank(cot_idx)}
    for name, c in made.items():
        imgs[name] = rgba(c.a)
        imgs[name].save(os.path.join(OUT, name + ".png"))
    sheet_set(3, "mb2b-long-table-3x.png", [[("ruined (start)", imgs["long-table2-ruined"]),
                                               ("restored (bundles done)", imgs["long-table2-restored"])]], fs=8)
    sheet_set(3, "mb2b-farm-home-3x.png", [[("A: approved cottage", cot_img), ("B: MB2 burrow", imgs["farm-burrow"]),
                                              ("D: turf roof cottage", imgs["farm-turf-roof"]),
                                              ("E: cottage into the bank", imgs["farm-bank"])]], fs=8)
    sheet_set(3, "mb2b-library-3x.png", [[("MB2 (castle)", imgs["dwarf-library"]), ("L1: pitched roof", imgs["library-l1"]),
                                            ("L2: into the rock", imgs["library-l2"]), ("Brimmer shop (scale)", imgs["shop-hatter"])]], fs=8)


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
         ("retired 6x5", imgs["burrow-retired"]), ("young adults 6x5", imgs["burrow-young"])],
        [("general store 10x8", imgs["shop-store"]), ("smithy 10x8", imgs["shop-smithy"]),
         ("hatter 10x8", imgs["shop-hatter"])],
        [("inn 14x10", imgs["shop-inn"]), ("sawmill and carpenter 14x10", imgs["shop-sawmill"])],
    ]
    sheet_set(1, "mb1-brimmer-set-1x.png", layout)
    sheet_set(3, "mb1-brimmer-set-3x.png", layout)
    street([imgs["shop-store"], imgs["shop-hatter"], imgs["shop-smithy"], imgs["burrow-gardener"]], 3)
    mb2(imgs, cot)
    mb2b(imgs, cot)
    mb3()
    print("wrote", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()
