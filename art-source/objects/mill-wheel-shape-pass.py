#!/usr/bin/env python3
# RETIRED (2026-12-06): WH1, superseded by mill-wheel-v2-seed.py (WH2); do not run, it writes over the WH2 frames.
"""mill-wheel-shape-pass: the WH1b shape pass on the sawmill's water wheel (note 126), one shot.

Takes the seed's bare timber frames (mill-wheel-seed.py, 80 by 48, eight frames of 45 degrees)
and finishes them:
  - grain streaks along the beam and the bearing block, a pale edge on the cap;
  - the water line at row 32: whatever of the wheel is below it, on the river side (x 32 on),
    is seen through the water, dithered into the dark water steps, so the lower third sits in the
    river and the open spokes show the river through them;
  - splash and foam, different each frame: a spray where a paddle goes in (west, the wheel turns
    counter clockwise), a long wake and flung drops where paddles come out (east), a ring of foam
    round every tip just under the surface and drips off the tips just out of it;
  - winter (mill-wheel-N-winter.png): the same frames with icicles hanging off the paddle tips in
    the upper half and under the beam, snow on the cap, the block and the top of the rim. The
    winter palette recolours the water, timber and stone ramps by itself, so the river keeps the
    winter river colour; the snow is the lawn ramp and the ice the glass ramp, never dirt or leaf.
Written once; the PNGs are the source now and mill-wheel-seed.py is frozen. Run from art-source/:
    python3 objects/mill-wheel-shape-pass.py            (writes the 16 PNGs)
    python3 objects/mill-wheel-shape-pass.py --review   (also build/review/wh1-wheel-3x.png)
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("mill_wheel_seed", os.path.join(HERE, "mill-wheel-seed.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
W, H, CX, CY, WL, FRAMES = S.W, S.H, S.CX, S.CY, S.WL, S.FRAMES
I = px.INDEX_OF
RIVER_X = 32  # the bank ends here: the water starts at the region's left edge


def put(a, x, y, r, s, over=True):
    if 0 <= x < W and 0 <= y < H and (over or a[y, x] == 0):
        a[y, x] = I[(r, s)]


def ramp(a, x, y):
    if 0 <= x < W and 0 <= y < H and a[y, x]:
        return px.RAMP_OF[a[y, x]]
    return None


def grain(a):
    # beam: darker streaks, a pale lit top edge
    for x in range(0, 51):
        if (x * 7) % 11 < 3:
            y = 22 + (x * 5) % 3
            if ramp(a, x, y) == "siding":
                put(a, x, y, "siding", 3)
        if (x * 5) % 13 == 0 and ramp(a, x, 24) == "siding":
            put(a, x, 25, "siding", 5)
    for x in range(0, 51):
        if ramp(a, x, 17) == "shingle" and x % 3 == 0:
            put(a, x, 17, "shingle", 5)
    # bearing block: a bolt in each corner
    for x, y in ((45, 17), (49, 17), (45, 29), (49, 29)):
        put(a, x, y, "stone", 4)


def submerge(a):
    """Below the line on the river side the wheel is seen through water."""
    for y in range(WL + 1, H):
        for x in range(RIVER_X, W):
            v = a[y, x]
            if not v:
                continue
            r, s = px.RAMP_OF[v], px.STEP_OF[v]
            deep = min(3, 1 + (y - WL) // 5)
            if r == "post" and s == 0:
                a[y, x] = I[("water", 1)]
            elif (x + y) % 2 == 0:
                a[y, x] = I[("water", deep + (1 if s >= 3 else 0))]
            else:
                a[y, x] = I[("post", 1 if s < 3 else 2)] if deep < 3 else I[("water", 2)]


def tips(k):
    out = []
    for i in range(8):
        ang = math.radians(k * 45.0 / FRAMES + i * 45.0)
        out.append((CX + 22.0 * math.cos(ang), CY - 22.0 * math.sin(ang), i))
    return out


def foam(a, k):
    rng = np.random.default_rng(900 + k)
    # the surface line round the wheel: a thin lit edge where the water meets the timber
    for x in range(RIVER_X, W):
        if a[WL, x] and rng.random() < 0.7:
            put(a, x, WL, "water", 6)
    for tx, ty, i in tips(k):
        depth = ty - WL
        x = int(round(tx))
        if 0 <= depth <= 7:  # a tip just under the surface: a foam ring on the surface
            half = 3 if depth < 3 else 2
            for dx in range(-half - 1, half + 2):
                if rng.random() < 0.8:
                    put(a, x + dx, WL, "water", 7 if abs(dx) <= half - 1 else 6, over=True)
            for dx in range(-half, half + 1):
                if rng.random() < 0.5:
                    put(a, x + dx, WL + 1, "water", 6)
        elif -6 <= depth < 0:  # a tip just out: drips falling off it
            for _ in range(2):
                dx, dy = int(rng.integers(-1, 2)), int(rng.integers(1, 5))
                if ty + dy < WL:
                    put(a, x + dx, int(ty) + dy, "water", 6, over=False)
    # the entry spray (west): a foam bank on the surface with a fan of spray above it
    for dx in range(-3, 8):
        for dy, p_, st in ((0, 0.95, 7), (1, 0.7, 6), (2, 0.4, 5)):
            if rng.random() < p_:
                put(a, 35 + dx, WL + dy, "water", st)
    for _ in range(9):
        put(a, 33 + int(rng.integers(0, 9)), WL - int(rng.integers(1, 6)), "water", 7 if rng.random() < 0.6 else 6, over=False)
    # the wake (east): a long trailing band, drops flung off the rising paddles
    for dx in range(-4, 12):
        fade = 1.0 - max(0, dx - 4) / 10.0
        for dy, p_, st in ((0, 0.95, 7), (1, 0.8, 6), (2, 0.55, 6), (3, 0.3, 5)):
            if rng.random() < p_ * fade:
                put(a, 74 + dx, WL + dy, "water", st)
    for _ in range(12):
        put(a, 66 + int(rng.integers(0, 13)), WL - int(rng.integers(1, 9)), "water", 7 if rng.random() < 0.5 else 6, over=False)


def winter(a, k):
    out = a.copy()
    # icicles under the beam (lengths from the column) and off the paddle tips in the upper half
    for x in range(2, 43):
        if x % 3 != 1 or ramp(out, x, 28) != "post":
            continue
        n = 2 + (x * 7) % 4
        for d in range(n):
            if out[29 + d, x] == 0:
                put(out, x, 29 + d, "glass", 3 if d == n - 1 else 2)
    for tx, ty, i in tips(k):
        if ty > CY - 2:
            continue
        x, y0 = int(round(tx)), int(round(ty))
        for y in range(y0, min(H - 1, y0 + 3)):
            if out[y, x] and out[y + 1, x] == 0:
                n = 3 + int((CY - ty) / 9)
                for d in range(n):
                    if y + 1 + d < H and out[y + 1 + d, x] == 0:
                        put(out, x, y + 1 + d, "glass", 3 if d == n - 1 else 2)
                break
    # snow: the cap, the block, a dusting on the rim's crown
    for x in range(0, 51):
        if ramp(out, x, 16) == "post" and ramp(out, x, 17) == "shingle":
            put(out, x, 16, "lawn", 7)
            put(out, x, 15, "lawn", 7 if x % 3 else 5, over=False)
            if x % 5 < 3:
                put(out, x, 14, "lawn", 7, over=False)
    for x in range(43, 52):
        put(out, x, 13, "lawn", 7)
        put(out, x, 14, "lawn", 5)
    for x in range(int(CX) - 9, int(CX) + 10):
        for y in range(0, 6):
            if out[y, x] and not (out[y - 1, x] if y else 0) and ramp(out, x, y) in ("post", "siding"):
                put(out, x, y, "lawn", 7)
                break
    return out


def build(k):
    a = S.frame(k)
    grain(a)
    submerge(a)
    foam(a, k)
    return a, winter(a, k)


def review(sp, wi):
    from PIL import Image
    z = 3
    rows = []
    for frames, variant in ((sp, "home"), (wi, "home-winter")):
        pal = px.variant_palette(variant)
        water = np.array((*pal[I[("water", 4)]], 255), np.uint8)
        bank = np.array((*pal[I[("grass", 3) if variant == "home" else ("lawn", 5)]], 255), np.uint8)
        cells = []
        for f in frames:
            cell = np.tile(water, (H, W, 1))
            cell[:, :RIVER_X] = bank
            im = px.to_rgba(f, pal)
            mk = im[..., 3] > 0
            cell[mk] = im[mk]
            cells.append(cell)
            cells.append(np.tile(np.array([0, 0, 0, 255], np.uint8), (H, 2, 1)))
        rows.append(np.concatenate(cells, 1))
    out = np.concatenate([rows[0], np.zeros((4, rows[0].shape[1], 4), np.uint8), rows[1]], 0)
    path = os.path.join(HERE, "..", "build", "review", "wh1-wheel-3x.png")
    Image.fromarray(out).resize((out.shape[1] * z, out.shape[0] * z), Image.NEAREST).save(path)
    print("wrote", os.path.normpath(path))


if __name__ == "__main__":
    sps, wis = [], []
    for k in range(FRAMES):
        sp, wi = build(k)
        sps.append(sp)
        wis.append(wi)
        px.write_indexed(sp, os.path.join(HERE, f"mill-wheel-{k}.png"))
        px.write_indexed(wi, os.path.join(HERE, f"mill-wheel-{k}-winter.png"))
    print("wrote mill-wheel-0..%d and winter" % (FRAMES - 1))
    if "--review" in sys.argv:
        review(sps, wis)
