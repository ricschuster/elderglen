#!/usr/bin/env python3
# FROZEN (2026-12-06): WH2b ran; the PNGs are the source now. It refuses to write without --force.
"""mill-wheel-v2-shape-pass: the WH2b shape pass on the sawmill's water wheel (note 126), one shot.

The WH2 seed (mill-wheel-v2-seed.py) drew the wheel along the river by the owner's ruling, but
it stood on the bank, read as a muddy brown lump, and its splash was small. This pass keeps the
seed's model (sizes, the hub, the plate and bearing block, eight frames of 3.75 degrees) and
redraws it clean:
  - the camera: the near rim is the river side one (t = T), the far rim is offset 7 px toward
    the wall;
  - the turn (owner's ruling, 2026-12-06, after the first WH2b GIF): the river flows south, so
    the paddles in the water are pushed down the screen and the top comes back north: the left
    half of the oval goes down into the race, the right half comes up out of the river;
  - flat values by part: the near rim one bright band (siding 4 to 6), the far rim and its
    spokes a thinner darker oval (post 1 to 3), crisp paddle boards with a lit face and a
    shadow edge; a shadow under every near piece, a dark silhouette line; no depth speckle;
  - a mill race: a stone lined channel cut through the bank strip between the corner post and
    the river (picture x 14 to 33, rows 50 to 75), so the wheel's lower quarter stands in water
    (the water line is row 53); wet darkening on the bank at its lips;
  - the bearing block: grain, four bolts, iron straps, a shadow under it on the corner post;
  - the splash at the foot where paddles go in (left, in the race), larger and different each
    frame, foam rings and drips on the right where they come up, a wake drifting south
    (period 8);
  - winter: the same frames with snow on the copings, the block, the plate and the rim's crown,
    icicles under the block and the axle and ice along the race; no dirt or leaf ramps.
Written once; the PNGs are the source now and the seed is frozen. Run from art-source/:
    python3 objects/mill-wheel-v2-shape-pass.py            (writes the 16 PNGs)
    python3 objects/mill-wheel-v2-shape-pass.py --review   (also build/review/wh2b-wheel-3x.png, .gif)
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

_spec = importlib.util.spec_from_file_location("mill_wheel_v2_seed", os.path.join(HERE, "mill-wheel-v2-seed.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
W, H, HX, HY, R, T, NP, FRAMES, T_WALL = S.W, S.H, S.HX, S.HY, S.R, S.T, S.NP, S.FRAMES, S.T_WALL
I = px.INDEX_OF
WL = 53  # the water line: the wheel's lower quarter (rows 54 to 70) is under it
RACE_X0, RACE_X1 = 14, 33  # the race between the corner post's east face and the river
RACE_Y0, RACE_Y1 = 50, 75  # north coping top row, south coping face row
RIVER_X = 32
# local (t, q, p) -> screen (x right, up, near); the viewer stands south south east
AX_T = np.array([0.92, 0.0, 0.38])
AX_Q = np.array([-0.38, 0.0, 0.92])
AX_P = np.array([0.0, 1.0, 0.0])
LIGHT = np.array([-0.55, 0.65, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


def proj(t, q, p):
    return HX + 0.92 * t - 0.38 * q, HY - p, 0.92 * q + 0.38 * t


class Buf:
    def __init__(self):
        self.pts = []

    def add(self, t, q, p, idx, part):
        x, y, near = proj(t, q, p)
        self.pts.append((x, y, near, np.asarray(idx), np.full(len(t), part)))

    def render(self):
        x, y, near, idx, part = (np.concatenate([a[i] for a in self.pts]) for i in range(5))
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        pid = yi[ok] * W + xi[ok]
        near, idx, part = near[ok], idx[ok], part[ok]
        order = np.lexsort((near, pid))
        pid, near, idx, part = pid[order], near[order], idx[order], part[order]
        last = np.r_[pid[1:] != pid[:-1], True]
        img = np.zeros(H * W, np.uint8)
        dep = np.full(H * W, -1e9)
        prt = np.full(H * W, -1, int)
        img[pid[last]] = idx[last]
        dep[pid[last]] = near[last]
        prt[pid[last]] = part[last]
        return img.reshape(H, W), dep.reshape(H, W), prt.reshape(H, W)


def lit(n, steps):
    """Flat values: the normal's light picks one of a few steps."""
    d = n @ LIGHT
    k = np.clip(np.digitize(d, [-0.15, 0.3, 0.7]), 0, len(steps) - 1)
    return np.array(steps)[k]


def box(buf, ranges, axes, to, ramp, steps, part):
    u, v, w = S.grid(*ranges)
    n = S.face_normal(u, v, w, ranges, axes)
    t, q, p = to(u, v, w)
    buf.add(t, q, p, [I[(ramp, s)] for s in lit(n, steps)], part)


def ident(u, v, w):
    return u, v, w


# part ids
P_PLATE, P_BLOCK, P_STRAP, P_AXLE, P_FRIM, P_FSPOKE, P_HUB, P_CAP, P_NRIM, P_NSPOKE = range(10)
P_PADDLE = 20  # + paddle number
NEAR_PARTS = {P_NRIM, P_NSPOKE, P_HUB, P_CAP}


def fixed_parts(buf):
    axes = [AX_T, AX_Q, AX_P]
    box(buf, [(T_WALL - 1.5, T_WALL, 0.25), (-3.5, 3.5, 0.3), (-15, 13, 0.3)], axes, ident,
        "siding", (2, 3, 3, 4), P_PLATE)
    box(buf, [(T_WALL, T_WALL + 8, 0.25), (-6, 6, 0.3), (-7, 6, 0.3)], axes, ident,
        "post", (2, 3, 3, 4), P_BLOCK)
    for p0 in (-5.5, 3.0):
        box(buf, [(T_WALL - 0.2, T_WALL + 8.2, 0.25), (-6.3, 6.3, 0.3), (p0, p0 + 1.4, 0.3)],
            axes, ident, "stone", (1, 2, 2, 3), P_STRAP)
    u, a = S.grid((T_WALL + 8, T + 2.0, 0.25), (0, 2 * math.pi, 0.15))[:2]
    q, p = 2.2 * np.cos(a), 2.2 * np.sin(a)
    n = np.outer(np.cos(a), AX_Q) + np.outer(np.sin(a), AX_P)
    buf.add(u, q, p, [I[("stone", s)] for s in lit(n, (1, 2, 3, 3))], P_AXLE)


def radial(phi):
    er = np.array([math.sin(phi), math.cos(phi)])  # (q, p) outward
    ef = np.array([math.cos(phi), -math.sin(phi)])  # along the turn

    def to(u, v, w):
        return u, v * er[0] + w * ef[0], v * er[1] + w * ef[1]

    return to, [AX_T, er[0] * AX_Q + er[1] * AX_P, ef[0] * AX_Q + ef[1] * AX_P]


def ring(buf, t0, dt, r0, r1, ramp, steps, part):
    t, r, a = S.grid((t0, t0 + dt, 0.25), (r0, r1, 0.25), (0, 2 * math.pi, 0.01))
    q, p = r * np.sin(a), r * np.cos(a)
    edge = np.minimum(r - r0, r1 - r)
    side = np.minimum(t - t0, t0 + dt - t)
    radial_n = np.where(r > (r0 + r1) / 2, 1.0, -1.0)
    nr = np.outer(radial_n * np.sin(a), AX_Q) + np.outer(radial_n * np.cos(a), AX_P)
    nt = np.outer(np.where(t - t0 < dt / 2, -1.0, 1.0), AX_T)
    n = np.where((edge < side)[:, None], nr, nt)
    buf.add(t, q, p, [I[(ramp, s)] for s in lit(n, steps)], part)


def wheel_parts(buf, phase):
    for i in range(NP):
        to, axes = radial(math.radians(phase + i * 360.0 / NP))
        box(buf, [(0.2, T - 0.2, 0.25), (24.0, R - 0.5, 0.25), (-0.7, 0.7, 0.25)], axes, to,
            "siding", (2, 3, 4, 5), P_PADDLE + i)
    ring(buf, 0.0, 1.2, 23.0, 25.0, "post", (0, 1, 1, 2), P_FRIM)
    ring(buf, T - 1.6, 1.6, 22.5, 25.5, "siding", (4, 5, 6, 6), P_NRIM)
    for t0, part, ramp, steps in ((0.0, P_FSPOKE, "post", (0, 1, 1, 1)),
                                  (T - 1.4, P_NSPOKE, "siding", (3, 4, 4, 5))):
        for j in range(6):
            to, axes = radial(math.radians(phase + 15.0 + j * 60.0))
            box(buf, [(t0, t0 + 1.2, 0.25), (4.0, 23.0, 0.25), (-0.7, 0.7, 0.25)], axes, to,
                ramp, steps, part)
    t, r, a = S.grid((-1.0, T + 1.2, 0.25), (0, 4.6, 0.25), (0, 2 * math.pi, 0.05))
    q, p = r * np.sin(a), r * np.cos(a)
    nr = np.outer(np.sin(a), AX_Q) + np.outer(np.cos(a), AX_P)
    n = np.where((r > 4.1)[:, None], nr, np.outer(np.where(t < 4, -1.0, 1.0), AX_T))
    cap = (t > T + 0.9) & (r < 2.6)
    st = lit(n, (3, 4, 4, 5))
    buf.add(t[~cap], q[~cap], p[~cap], [I[("siding", s)] for s in st[~cap]], P_HUB)
    buf.add(t[cap], q[cap], p[cap], [I[("stone", min(4, s - 1))] for s in st[cap]], P_CAP)


def step(v, d, lo=0):
    r, s = px.RAMP_OF[v], px.STEP_OF[v]
    return I[(r, max(lo, s + d))]


def shadows_and_lines(img, dep, prt):
    """A shadow under every nearer piece (light from above), a dark silhouette line."""
    out = img.copy()
    for y in range(1, H):
        for x in range(W):
            if not img[y, x] or prt[y, x] < 0:
                continue
            for dx, dy, d in ((0, -1, -2), (-1, 0, -1), (1, 0, -1), (0, 1, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= xx < W and yy < H and img[yy, xx] and prt[yy, xx] != prt[y, x] and dep[yy, xx] - dep[y, x] > 2.5:
                    out[y, x] = step(img[y, x], d)
                    break
    for y in range(H):
        for x in range(W):
            if img[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and img[yy, xx] and prt[yy, xx] >= 0:
                    out[y, x] = I[("post", 0)]
                    break
    return out


def block_detail(a):
    """Grain, bolts and a shadow under the bearing block."""
    bx = range(10, 22)
    face = [(x, y) for x in bx for y in range(26, 50)
            if a[y, x] and px.RAMP_OF[a[y, x]] == "post" and px.STEP_OF[a[y, x]] >= 3]
    xs = sorted({x for x, _ in face})
    ys = sorted({y for _, y in face})
    # grain: broken streaks along the block, a step darker
    for x, y in face:
        if (y - ys[0]) % 3 == 1 and (x * 7 + y * 3) % 6 not in (0, 1):
            a[y, x] = step(a[y, x], -1)
    # bolts: an iron head with a lit pin and a dark under edge, four on the face
    x0, x1, y0, y1 = xs[0] + 1, xs[-1] - 1, ys[0] + 3, ys[-1] - 3
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        a[y, x] = I[("stone", 4)]
        a[y + 1, x] = I[("stone", 1)]
        if a[y, x + 1]:
            a[y, x + 1] = I[("stone", 2)]
    # a shadow under the block on the corner post (the post is the sawmill's, x 7 to 13)
    low = max(y for y in range(H) for x in bx if a[y, x] and px.RAMP_OF[a[y, x]] in ("post", "stone"))
    for x in range(7, 14):
        for d, st in ((1, 1), (2, 1), (3, 2)):
            if a[low + d, x] == 0 and (d < 3 or x % 2):
                a[low + d, x] = I[("siding", st)]


def race(a, k):
    """The stone lined mill race through the bank strip; drawn under the wheel."""
    x0, x1 = RACE_X0, RACE_X1
    for y in range(WL, RACE_Y1 - 2):
        for x in range(x0 + 2, x1 + 1):
            a[y, x] = I[("water", 3)]
    for x in range(x0 + 2, x1 + 1):  # shade under the north coping
        a[WL, x] = I[("water", 1)]
        a[WL + 1, x] = I[("water", 2)]
    for y in range(WL, RACE_Y1 - 2):  # shade along the west wall
        a[y, x0 + 2] = I[("water", 1)]
        if y % 2:
            a[y, x0 + 3] = I[("water", 2)]
    # flow streaks drifting south, one row a frame (period 8, seamless)
    for y in range(WL + 2, RACE_Y1 - 3):
        for x in range(x0 + 4, x1 + 1):
            h = ((x * 41 + ((y - k) % 8) * 13) * 2654435761) % 1000
            if h < 110:
                a[y, x] = I[("water", 4)]
            elif h < 140:
                a[y, x] = I[("water", 5)]
    # north coping: the top (lit) and its face toward the viewer, with joints
    for x in range(x0, x1 + 1):
        a[RACE_Y0, x] = I[("stone", 4 if (x - x0) % 5 else 3)]
        a[RACE_Y0 + 1, x] = I[("stone", 3 if (x - x0) % 5 else 1)]
        a[RACE_Y0 + 2, x] = I[("stone", 2 if (x - x0 + 2) % 5 else 1)]
    # west wall top along the corner post
    for y in range(RACE_Y0, RACE_Y1 + 1):
        a[y, x0] = I[("stone", 3 if (y - RACE_Y0) % 4 else 1)]
        a[y, x0 + 1] = I[("stone", 4 if (y - RACE_Y0) % 4 else 2)]
    # south coping: its top, then its outer face toward the viewer
    for x in range(x0, x1 + 1):
        a[RACE_Y1 - 2, x] = I[("stone", 4 if (x - x0 + 3) % 5 else 3)]
        a[RACE_Y1 - 1, x] = I[("stone", 3 if (x - x0 + 3) % 5 else 2)]
        a[RACE_Y1, x] = I[("stone", 1 if (x - x0 + 1) % 5 else 0)]
    # the race's mouth: the copings end in a squared stone at the river
    for y in (RACE_Y0, RACE_Y0 + 1, RACE_Y0 + 2, RACE_Y1 - 2, RACE_Y1 - 1, RACE_Y1):
        a[y, x1 + 1] = I[("stone", 1 if y in (RACE_Y0 + 2, RACE_Y1) else 2)]
    # wet bank at the lips (the lawn ramp: dark grass in spring, snow shade in winter)
    for x in range(x0 + 1, x1 + 1):
        if (x * 7) % 5 < 3:
            a[RACE_Y0 - 1, x] = I[("lawn", 1)]
        if (x * 5) % 7 < 2:
            a[RACE_Y0 - 2, x] = I[("lawn", 2)]
        if (x * 3) % 4 == 0:
            a[RACE_Y1 + 1, x] = I[("lawn", 1)]


def submerge(a, prt):
    """Below the water line the wheel is a dark shape seen through the water (the river's
    base is water 3), no checker."""
    for y in range(WL + 1, H):
        for x in range(W):
            if prt[y, x] < 0 or not a[y, x]:
                continue
            v = a[y, x]
            bright = px.RAMP_OF[v] == "siding" and px.STEP_OF[v] >= 4
            if y <= WL + 6:
                a[y, x] = I[("water", 2 if bright else 1)]
            elif y <= WL + 11:
                a[y, x] = I[("water", 2)] if bright or (x + y) % 3 else I[("water", 1)]
            else:
                a[y, x] = I[("water", 2)]


def put(a, x, y, r, s, over=True):
    if 0 <= x < W and 0 <= y < H and (over or a[y, x] == 0):
        a[y, x] = I[(r, s)]


def tips(phase):
    out = []
    for i in range(NP):
        phi = math.radians(phase + i * 360.0 / NP)
        q, p = R * math.sin(phi), R * math.cos(phi)
        out.append((proj(T / 2, q, p)[0], HY - p, q))
    return out


def water(a, k, phase):
    rng = np.random.default_rng(2400 + k)
    # the surface line across the wheel: a lit rim where water meets the timber
    for x in range(RACE_X0 + 2, W):
        if a[WL, x] and px.RAMP_OF[a[WL, x]] in ("siding", "post"):
            put(a, x, WL, "water", 6)
    # the entry (left, in the race): a paddle tip coming down to the line drives the splash
    ent = [(x, y) for x, y, q in tips(phase) if q > 0 and WL - 10 <= y <= WL + 6]
    power = max([1.0 - abs(y - WL) / 8.0 for _, y in ent] + [0.3])
    cx = 27
    for dx in range(-8, 10):
        fall = 1.0 - abs(dx - 1) / 11.0
        for dy, p_, st in ((0, 0.98, 7), (1, 0.9, 7), (2, 0.7, 6), (3, 0.45, 6), (4, 0.25, 5)):
            if rng.random() < p_ * fall:
                put(a, cx + dx, WL + dy, "water", st)
    # a foam mound where the paddle goes in, higher when a tip hits the line
    mound = 2 + int(round(3 * power))
    for dx in range(-mound, mound + 1):
        hgt = int(round((mound - abs(dx)) * 0.8 * power + (1 if rng.random() < 0.6 else 0)))
        for d in range(1, hgt + 1):
            put(a, cx + dx, WL - d, "water", 7 if d < hgt or rng.random() < 0.5 else 6)
    # a crown of spray: drops flung up and outward, taller when a tip hits the line
    for _ in range(int(14 + 26 * power)):
        dx = int(rng.integers(-9, 11))
        dy = int(rng.integers(2, 5 + int(10 * power)))
        st = 7 if rng.random() < 0.6 else 6
        put(a, cx + dx, WL - dy, "water", st, over=rng.random() < 0.75)
        if rng.random() < 0.3:
            put(a, cx + dx, WL - dy + 1, "water", 5, over=False)
    # the exit (right, in the river): foam rings and drips off the paddles coming up
    for x, y, q in tips(phase):
        if q < 0 and WL - 8 <= y <= WL + 3:
            xi = int(round(x))
            for dx in range(-3, 4):
                if rng.random() < 0.8:
                    put(a, xi + dx, WL + 1, "water", 6 if abs(dx) > 1 else 7)
            for _ in range(3):
                put(a, xi + int(rng.integers(-2, 3)), WL - int(rng.integers(1, 7)), "water", 6, over=False)
    for x in range(44, 56):
        if rng.random() < 0.4:
            put(a, x, WL + 1, "water", 5)
    # the wake: foam streaks drifting south one row a frame (period 8, seamless)
    for y in range(WL + 2, H):
        band = (y - k) % 8
        fade = 1.0 - (y - WL) / (H - WL + 6)
        centre = 30 + 0.5 * (y - WL)
        spread = 7 + 0.4 * (y - WL)
        for x in range(RACE_X0 + 4, W):
            if x <= RACE_X1 + 1 and y >= RACE_Y1 - 3:
                continue
            if abs(x - centre) > spread:
                continue
            h = ((x * 37 + band * 11) * 2654435761) % 1000 / 1000.0
            if band in (0, 1) and h < 0.6 * fade:
                put(a, x, y, "water", 7 if band == 0 else 6)
            elif band == 4 and h < 0.3 * fade:
                put(a, x, y, "water", 6)


def winter(a, prt):
    out = a.copy()
    # snow on the copings and the west wall top
    for x in range(RACE_X0, RACE_X1 + 2):
        put(out, x, RACE_Y0, "lawn", 7)
        put(out, x, RACE_Y0 - 1, "lawn", 6 if x % 4 else 7)
        put(out, x, RACE_Y1 - 2, "lawn", 7)
        if x % 3:
            put(out, x, RACE_Y1 - 3, "lawn", 6)
    for y in range(RACE_Y0, RACE_Y1 - 1):
        put(out, RACE_X0 + 1, y, "lawn", 7 if y % 3 else 6)
    # ice along the race's edges
    for x in range(RACE_X0 + 2, RACE_X1 + 1):
        if prt[WL + 1, x] < 0:
            put(out, x, WL + 1, "glass", 2 if x % 3 else 3)
    for y in range(WL, RACE_Y1 - 2):
        if prt[y, RACE_X0 + 2] < 0:
            put(out, RACE_X0 + 2, y, "glass", 2)
    # the first opaque pixel in each column of the block and the plate takes snow
    for x in range(8, 22):
        for y in range(18, int(HY)):
            if out[y, x] and prt[y, x] in (P_PLATE, P_BLOCK, P_STRAP):
                put(out, x, y, "lawn", 7)
                put(out, x, y - 1, "lawn", 7 if x % 3 else 5, over=False)
                put(out, x, y + 1, "lawn", 5)
                break
    # the rim's crown
    for x in range(24, 58):
        for y in range(0, 16):
            if out[y, x]:
                if px.RAMP_OF[out[y, x]] in ("post", "siding"):
                    put(out, x, y, "lawn", 7)
                    if out[y + 1, x] and x % 3:
                        put(out, x, y + 1, "lawn", 5)
                break
    # icicles under the block and the axle
    for x in range(9, 25):
        if x % 2:
            continue
        for y in range(WL - 4, 20, -1):
            if out[y, x] and prt[y, x] in (P_BLOCK, P_STRAP, P_AXLE) and out[y + 1, x] in (0, I[("siding", 1)], I[("siding", 2)]):
                n = 2 + (x * 5) % 4
                for d in range(1, n + 1):
                    if prt[y + d, x] < 0:
                        put(out, x, y + d, "glass", 3 if d == n else 2)
                break
    return out


def build(k):
    phase = k * (360.0 / NP) / FRAMES  # the left half goes down into the water, the top comes back
    buf = Buf()
    fixed_parts(buf)
    wheel_parts(buf, phase)
    img, dep, prt = buf.render()
    img = shadows_and_lines(img, dep, prt)
    block_detail(img)
    base = np.zeros((H, W), np.uint8)
    race(base, k)
    prt2 = prt.copy()
    prt2[(img != 0) & (prt < 0)] = 99  # outline pixels belong to the wheel too
    m = img != 0
    base[m] = img[m]
    submerge(base, prt2)
    water(base, k, phase)
    return base, winter(base, prt2)


def review(sp, wi):
    from PIL import Image
    z = 3
    saw = {v: px.read_indexed(os.path.join(HERE, f)) for v, f in
           (("home", "sawmill.png"), ("home-winter", "sawmill-winter.png"))}
    rows, gif = [], []
    for frames, variant in ((sp, "home"), (wi, "home-winter")):
        pal = px.variant_palette(variant)
        water_c = np.array((*pal[I[("water", 3)]], 255), np.uint8)
        bank = np.array((*pal[I[("grass", 3) if variant == "home" else ("lawn", 5)]], 255), np.uint8)
        back = np.tile(water_c, (H, W, 1))
        back[:, :RIVER_X] = bank
        s = px.to_rgba(saw[variant], pal)[144:208, 192:224]
        mk = s[..., 3] > 0
        back[:64, :32][mk] = s[mk]
        cells = []
        for f in frames:
            cell = back.copy()
            im = px.to_rgba(f, pal)
            m = im[..., 3] > 0
            cell[m] = im[m]
            cells.append(cell)
            cells.append(np.tile(np.array([0, 0, 0, 255], np.uint8), (H, 2, 1)))
            if variant == "home":
                gif.append(Image.fromarray(cell).resize((W * 4, H * 4), Image.NEAREST))
        rows.append(np.concatenate(cells, 1))
    out = np.concatenate([rows[0], np.zeros((4, rows[0].shape[1], 4), np.uint8), rows[1]], 0)
    base = os.path.join(HERE, "..", "build", "review")
    Image.fromarray(out).resize((out.shape[1] * z, out.shape[0] * z), Image.NEAREST).save(
        os.path.join(base, "wh2b-wheel-3x.png"))
    gif[0].save(os.path.join(base, "wh2b-wheel.gif"), save_all=True, append_images=gif[1:],
                duration=143, loop=0)
    print("wrote build/review/wh2b-wheel-3x.png and wh2b-wheel.gif")


if __name__ == "__main__":
    if "--force" not in sys.argv and "--dry" not in sys.argv:
        sys.exit("frozen: the mill-wheel PNGs are the source now (--force to rewrite, --dry to look)")
    sps, wis = [], []
    for k in range(FRAMES):
        sp, wi = build(k)
        sps.append(sp)
        wis.append(wi)
        if "--dry" not in sys.argv:
            px.write_indexed(sp, os.path.join(HERE, f"mill-wheel-{k}.png"))
            px.write_indexed(wi, os.path.join(HERE, f"mill-wheel-{k}-winter.png"))
    print("built mill-wheel-0..%d and winter" % (FRAMES - 1))
    if "--review" in sys.argv:
        review(sps, wis)
