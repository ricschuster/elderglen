#!/usr/bin/env python3
"""Seeds the wild ground pieces (note 147 A2): sand, dune grass, quarry floor, sea, surf, mud,
their loose stamps and the rock pools, as indexed PNGs beside this file.

    python3 art-source/terrain/wild/wild-seed.py --force

The PNGs are the source once the shape pass has run (FROZEN); this file stays as the record.
Drawn on existing ramps that the `home-shore` variants recolour (make_palette.py): thatch is
sand, water the sea, siding quarry grit, soil marsh mud, needle dune grass.

Every piece is painted from one number per pixel: `dist(name)`, the pixels from the shoreline
(plus inside the ground). At a cell's sides it only depends on the place along that side, so any
two pieces that may meet join, and the four surf frames are the same shoreline at four moments.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402

FROZEN = True
N = 16
I = px.INDEX_OF
V, U = np.mgrid[0:N, 0:N]


def ix(tok):
    return I[(RAMP[tok[0]], int(tok[1]))]


RAMP = {"t": "thatch", "x": "water", "h": "siding", "s": "soil", "e": "needle", "k": "stone",
        "o": "shoal", "j": "moss", "w": "lawn", "c": "cloth", "a": "amber", "b": "bark",
        "m": "cream", "n": "linen", "y": "bloom"}

PLAIN = ["corner-br", "corner-bl", "edge-bottom", "corner-tr", "edge-right", "join-trbl",
         "inner-tl", "corner-tl", "join-tlbr", "edge-left", "inner-tr", "edge-top", "inner-bl",
         "inner-br", "full"]
DIAG = ["diag-corner-br", "diag-corner-bl", "diag-corner-tr", "diag-corner-tl", "diag-inner-tl",
        "diag-inner-tr", "diag-inner-bl", "diag-inner-br", "diag-join-trbl", "diag-join-tlbr"]
EDGES = ["edge-top", "edge-bottom", "edge-left", "edge-right"]


def piece_names(fulls, full=True):
    out = [n for n in PLAIN if full or n != "full"] + DIAG
    for k in (2, 3, 4):
        out += [f"{e}-v{k}" for e in EDGES]
    out += [f"{n}-v2" for n in DIAG[:8]]
    out += [f"full-v{k}" for k in range(2, fulls + 1)] if full else []
    return out


def dist(base):
    """Pixels inside the ground from its edge (minus outside), 16 by 16."""
    u, v = U + 0.5, V + 0.5
    if base == "full":
        return np.full((N, N), 99.0)
    if base.startswith("diag-"):
        s, d = U + V, V - U
        c = {"br": s - 23.5, "tl": 7.5 - s, "bl": d - 7.5, "tr": -8.5 - d}
        kind, w = base[5:].split("-")
        if kind == "corner":
            r = c[w]
        elif kind == "inner":
            r = -c[w]
        else:
            r = -np.maximum(c["tr"], c["bl"]) if w == "tlbr" else -np.maximum(c["tl"], c["br"])
        return r / math.sqrt(2)
    c = {"br": 8 - np.hypot(16 - u, 16 - v), "bl": 8 - np.hypot(u, 16 - v),
         "tr": 8 - np.hypot(16 - u, v), "tl": 8 - np.hypot(u, v)}
    e = {"edge-top": 8 - v, "edge-bottom": v - 8, "edge-left": 8 - u, "edge-right": u - 8}
    if base in e:
        return e[base]
    kind, w = base.split("-")
    if kind == "corner":
        return c[w]
    if kind == "inner":
        return -c[w]
    return np.maximum(c["tr"], c["bl"]) if w == "trbl" else np.maximum(c["tl"], c["br"])


def periodic(seed, cell, amp=1.0, sx=1.0):
    """Value noise, -amp to amp, repeating every 16 px, on a lattice of `cell` pixels."""
    n = max(1, int(N / cell))
    nx = max(1, int(N / (cell * sx)))
    g = np.random.default_rng(seed).uniform(-1, 1, (n, nx))
    fx, fy = (U + 0.5) / N * nx, (V + 0.5) / N * n
    x0, y0 = np.floor(fx).astype(int), np.floor(fy).astype(int)
    a, b = fx - x0, fy - y0
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    p = lambda yy, xx: g[yy % n, xx % nx]  # noqa: E731
    top = p(y0, x0) * (1 - a) + p(y0, x0 + 1) * a
    bot = p(y0 + 1, x0) * (1 - a) + p(y0 + 1, x0 + 1) * a
    return amp * (top * (1 - b) + bot * b)


def window():
    """0 at a cell's sides, 1 in its middle: a variant's own wobble never reaches a seam."""
    return np.sin(np.pi * (U + 0.5) / N) * np.sin(np.pi * (V + 0.5) / N)


def split(name):
    base, _, k = name.partition("-v")
    return base, int(k or 1)


def h_of(name, salt=0):
    return px.string_salt(f"{name}:{salt}")


def wobble(name, base_amp, own_amp, salt=0):
    return (periodic(77 + salt, 5, base_amp) + periodic(h_of(name, salt), 4, own_amp) * window())


def dabs(a, rng, tok, n, wmin=2, wmax=4, on=None, two=0.4):
    """Short flat strokes, whole inside the cell, one or two rows."""
    for _ in range(n):
        w = int(rng.integers(wmin, wmax + 1))
        x, y = int(rng.integers(0, N - w + 1)), int(rng.integers(0, N - 1))
        rows = [(x, y, w)]
        if rng.random() < two and w > 2:
            rows.append((x + int(rng.integers(0, 2)), y + 1, w - 1))
        for (rx, ry, rw) in rows:
            for q in range(rx, min(N, rx + rw)):
                if a[ry, q] and (on is None or a[ry, q] in on):
                    a[ry, q] = ix(tok)


def sheet(name, names, paint, extra=None):
    cols = 16
    rows = -(-len(names) // cols)
    out = np.zeros((rows * N, min(cols, len(names)) * N), np.uint8)
    for k, n in enumerate(names):
        y, x = divmod(k, cols)
        out[y * N:(y + 1) * N, x * N:(x + 1) * N] = paint(n)
    px.write_indexed(out, os.path.join(HERE, name + ".png"))
    with open(os.path.join(HERE, name + ".json"), "w") as f:
        json.dump({"cell": [N, N], "names": names}, f, indent=2)
        f.write("\n")


# ---- sand ----------------------------------------------------------------------------------

def sand(name):
    base, k = split(name)
    rng = np.random.default_rng(h_of(name, 1))
    a = np.full((N, N), ix("t5"), np.uint8)
    dabs(a, rng, "t4", 4 + k % 2, 2, 4, two=0.3)
    dabs(a, rng, "t6", 3, 2, 3, on=(ix("t5"),), two=0.2)
    if base == "full" and k in (3, 6):  # a faint wind ripple
        y, x = (5, 3) if k == 3 else (10, 5)
        for q in range(8):
            r = y + (1 if q in (0, 1, 6, 7) else 0)
            a[r, x + q] = ix("t4")
            if 1 < q < 6:
                a[r + 1, x + q] = ix("t6")
    if base != "full":
        d = dist(base) + wobble(name, 0.9, 1.6)
        a[(d < 1.2)] = ix("t4")
        a[(d < 1.0) & ((U + 2 * V) % 5 == 0)] = ix("t3")
        a[d <= 0] = 0
        for _ in range(3):  # crumbs beyond the edge
            y, x = int(rng.integers(1, 15)), int(rng.integers(1, 15))
            if -2.5 < d[y, x] <= -1:
                a[y, x] = ix("t4")
    return a


# ---- quarry floor --------------------------------------------------------------------------

def patch(a, cx, cy, rx, ry, rng, body, lit, shade, crack=None):
    """A flat bedrock patch: a lumpy low plate, lit at the top left, a dark lower rim."""
    ph = rng.uniform(0, 6.28, 3)
    H, W = a.shape
    ys, xs = np.mgrid[0:H, 0:W]
    dx, dy = (xs + 0.5 - cx) / rx, (ys + 0.5 - cy) / ry
    th = np.arctan2(dy, dx)
    r = np.hypot(dx, dy) * (1 + 0.10 * np.sin(3 * th + ph[0]) + 0.07 * np.sin(5 * th + ph[1]))
    m = r < 1
    up = np.zeros_like(m)
    up[1:] = m[:-1]
    left = np.zeros_like(m)
    left[:, 1:] = m[:, :-1]
    down = np.zeros_like(m)
    down[:-1] = m[1:]
    right = np.zeros_like(m)
    right[:, :-1] = m[:, 1:]
    a[m] = ix(body)
    a[m & (~up | ~left)] = ix(lit)
    a[m & (~down | ~right)] = ix(shade)
    if crack:
        y = cy - ry * 0.7
        x = cx + rng.uniform(-0.2, 0.3) * rx
        while y < cy + ry * 0.8:
            yy, xx = int(y), int(round(x))
            if 0 <= yy < H and 0 <= xx < W and m[yy, xx]:
                a[yy, xx] = ix(crack)
            x += rng.choice([-1, 0, 0, 1])
            y += 1
    return m


def stonefloor(name, snow=False):
    base, k = split(name)
    rng = np.random.default_rng(h_of(name, 2))
    a = np.full((N, N), ix("h4"), np.uint8)
    dabs(a, rng, "h3", 3, 2, 4)
    dabs(a, rng, "h5", 5, 2, 4, on=(ix("h4"),), two=0.5)
    if base == "full":
        if k == 2:  # chips
            for (x, y) in ((4, 5), (11, 10)):
                a[y, x] = a[y, x + 1] = ix("h6")
                a[y + 1, x] = a[y + 1, x + 1] = ix("h3")
        elif k == 4:
            patch(a, 8.5, 7, 5.6, 2.6, rng, "h5", "h5", "h4")
        elif k == 5:
            for (x, y) in ((10, 4), (11, 4), (12, 5), (12, 6)):
                a[y, x] = ix("h3")
    else:
        d = dist(base) + wobble(name, 1.0, 1.8, 3)
        a[d < 1.3] = ix("h3")
        a[(d < 1.0) & ((U * 2 + V) % 7 < 2)] = ix("h5")
        a[d <= 0] = 0
        for _ in range(4):
            y, x = int(rng.integers(1, 15)), int(rng.integers(1, 14))
            if -3.5 < d[y, x] <= -1:
                a[y, x] = ix("h4")
                a[y, x + 1] = ix("h3")
    if snow:  # a thin dusting: flat dabs lying whole in the cell, a small patch in some
        solid = a > 0
        rng = np.random.default_rng(h_of(name, 21))
        for _ in range((0, 1, 0, 1, 2, 0, 1, 1, 0)[k]):
            w = int(rng.integers(2, 6))
            x, y = int(rng.integers(0, N - w)), int(rng.integers(1, N - 1))
            a[y, x:x + w] = ix("h7")
        a[~solid] = 0
    return a


def snowpatch(a, cx, cy, rx, ry, rng):
    """Thin lying snow: a ragged flat patch, its lower edge a soft blue, dabs breaking off."""
    ph = rng.uniform(0, 6.28, 3)
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    dx, dy = (xs + 0.5 - cx) / rx, (ys + 0.5 - cy) / ry
    row = np.sin(ys * 2.4 + ph[2]) * 0.16
    th = np.arctan2(dy, dx)
    r = np.hypot(dx + row, dy) * (1 + 0.12 * np.sin(3 * th + ph[0]) + 0.10 * np.sin(5 * th + ph[1]))
    m = r < 1
    dn = np.zeros_like(m)
    dn[:-1] = m[1:]
    a[m] = ix("w3")
    a[m & ~dn] = ix("w1")


# ---- sea and surf --------------------------------------------------------------------------

def dashes(a, rng, tok, n, on, wmin=4, wmax=8, thick=True):
    """The pond's flat strokes: one long thin row with a shorter one under or over it."""
    for _ in range(n):
        w = int(rng.integers(wmin, wmax + 1))
        x, y = int(rng.integers(0, N - w + 1)), int(rng.integers(1, N - 1))
        for q in range(w):
            if a[y, x + q] in on:
                a[y, x + q] = ix(tok)
        if thick and w > 4:
            y2 = y + (1 if rng.random() < 0.5 else -1)
            x2 = x + int(rng.integers(1, 3))
            for q in range(max(2, w - 4)):
                if a[y2, x2 + q] in on:
                    a[y2, x2 + q] = ix(tok)


def flat_noise(seed):
    """Row noise that repeats every 16 px, long along the row: water's broken tone edges."""
    return periodic(seed, 1.4, 1.0, 4)


def sea(name):
    base, k = split(name)
    rng = np.random.default_rng(h_of(name, 6))
    a = np.full((N, N), ix("x4"), np.uint8)
    if k != 5:
        dashes(a, rng, "x5", 1 + (k in (1, 6)), (ix("x4"),))
    if k == 8:
        dashes(a, rng, "x3", 1, (ix("x4"),))
    if base != "full":
        d = dist(base) + wobble(name, 0.8, 1.2, 1)
        a[d + 2.2 * flat_noise(31) < 5.0] = ix("x5")
        a[d < 1.2] = ix("x6")
        a[d <= 0] = 0
    return a


def seadeep(name):
    base, k = split(name)
    rng = np.random.default_rng(h_of(name, 7))
    a = np.full((N, N), ix("x3"), np.uint8)
    dashes(a, rng, "x4", (0, 1, 2, 0, 1, 1, 3, 1, 2)[k], (ix("x3"),))
    if base == "full" and k == 8:
        y, x = int(rng.integers(4, 12)), int(rng.integers(3, 10))
        a[y, x:x + 3] = ix("x5")
    if base != "full":
        d = dist(base) + wobble(name, 0.7, 1.0, 2) + 3.4 * flat_noise(43)
        a[d <= 0] = 0
    return a


#            front  breaker  foam   wash
SURF = [dict(front=-0.4, breaker=None, foam=2.0, state="lift"),
        dict(front=3.0, breaker=None, foam=1.6, state="run"),
        dict(front=5.0, breaker=7.4, foam=1.1, state="top"),
        dict(front=2.4, breaker=4.2, foam=0.9, state="back")]
WET = 6.1


def bands(land, fine, reach, glitter, f):
    """One surf frame's colours. land: pixels up the beach from the shoreline (minus out to
    sea); fine: small noise; reach: how far this frame's water has run up; glitter: along the
    shore, where a wave crest is whole. Empty where the sand or the sea sheet should show."""
    p = SURF[f]
    r = land - reach
    a = np.zeros(land.shape, np.uint8)
    rim = WET + 0.6 * fine
    a[(land > -4) & (land < rim)] = ix("t3")
    a[(land > rim - 1.1) & (land < rim)] = ix("t4")
    near = 1.6 if p["state"] in ("top", "back") else 1.0
    a[(r > -1) & (r < near) & (land < rim)] = ix("t2")
    wash = (r <= 0) & (land > -5)
    a[wash] = ix("x6")
    a[wash & (land < -0.6)] = ix("x5")
    if p["state"] == "back":  # the wash drains: wet sand shows through it
        a[wash & (land > 0) & (fine + 0.25 * (land - 1) > 0.25)] = ix("t2")
    foam = p["foam"] * (1 + 0.45 * glitter)
    a[wash & (r > -foam)] = ix("x7")
    if p["state"] == "back":
        a[wash & (r > -foam) & (fine > 0.1)] = ix("x6")
    if p["state"] in ("run", "top"):  # lace behind the front
        a[wash & (np.abs(r + 3.6) < 0.75) & (fine > 0.05)] = ix("x7")
    if p["breaker"]:
        b = land + p["breaker"] + 0.5 * fine
        whole = glitter > (-0.35 if f == 3 else 0.0)
        a[(np.abs(b) < 1.1) & (whole | (fine > 0.2))] = ix("x6")
        a[(np.abs(b) < (0.8 if f == 3 else 0.55)) & whole] = ix("x7")
    # Leave the rest of the sea to the sea sheet.
    a[(land <= -5) & ~np.isin(a, [ix("x6"), ix("x7")])] = 0
    return a


def surf(name, f):
    base, k = split(name)
    front = SURF[f]["front"]
    land = -(dist(base) + wobble(name, 0.9, 1.5, 1))
    reach = front + (periodic(91, 6, 1.0) + periodic(h_of(name, 8), 6, 1.1) * window()) * (
        0.45 + 0.13 * max(0, front))
    return bands(land, periodic(12, 2.4, 1.0), reach, periodic(64, 4, 1.0), f)


def around(seed, waves, w=64):
    """Smooth noise along the shore, -1 to 1, repeating every w px."""
    rng = np.random.default_rng(seed)
    x = np.arange(w) + 0.5
    out = sum(rng.uniform(0.5, 1) * np.sin(2 * np.pi * k * x / w + rng.uniform(0, 6.28))
              for k in waves)
    return out / np.abs(out).max()


STRIP_W, STRIP_LAND, STRIP_SEA = 64, 8, 32


def shore():
    """The same shoreline as straight strips, 64 px along the shore (periodic) by 40 across it:
    rows 0 to 7 the last 8 px of land, row 8 the first pixel of sea. For a painter that has a
    smooth outline and a distance per pixel, in place of the dual grid pieces. `shallows` lies on
    the sea's own fill, a surf frame over it."""
    rows = STRIP_LAND + STRIP_SEA
    ys = np.mgrid[0:rows, 0:STRIP_W][0]
    land = STRIP_LAND - 0.5 - ys
    rng = np.random.default_rng(5)
    g = rng.uniform(-1, 1, (rows + 1, STRIP_W // 4))
    g = np.repeat(g, 4, 1)
    fine = (g[:-1] + np.roll(g, 1, 1)[:-1] + np.roll(g[:-1], 2, 1)) / 3 * 1.4
    lump = 1.1 * around(2, (1, 2, 5, 7))[None, :]
    a = np.zeros((rows, STRIP_W), np.uint8)
    sea_d = -(land - lump)
    tone = sea_d + 3.2 * fine
    a[(sea_d > 0) & (tone < 25)] = ix("x4")
    a[(sea_d > 0) & (tone < 7)] = ix("x5")
    a[(sea_d > 0) & (sea_d < 2)] = ix("x6")
    out = [a]
    for f in range(4):
        front = SURF[f]["front"]
        reach = front + around(7, (2, 3, 5, 9))[None, :] * (0.7 + 0.2 * max(0, front))
        out.append(bands(land - lump, fine, reach, around(9, (3, 4, 7))[None, :] * np.ones(
            (rows, 1)), f))
    names = ["shallows"] + [f"surf-{f}" for f in range(4)]
    px.write_indexed(np.concatenate(out, 1), os.path.join(HERE, "shore.png"))
    with open(os.path.join(HERE, "shore.json"), "w") as f:
        json.dump({"cell": [STRIP_W, rows], "names": names}, f, indent=2)
        f.write("\n")


# ---- dune grass (over the grass pieces' own edges) -----------------------------------------

def blade(a, x, y, h, lean, tip="e5", body="e4", foot="e2"):
    for q in range(h):
        xx = x + int(round(lean * (q / max(1, h - 1)) ** 1.6))
        yy = y - q
        if 0 <= yy < a.shape[0] and 0 <= xx < a.shape[1]:
            a[yy, xx] = ix(tip if q >= h - 1 - (h > 5) else foot if q == 0 else
                           "e3" if q < h * 0.45 else body)


def tuft(a, x, y, rng, size=1.0):
    """A marram clump: long thin blades from one foot, bending out at the tip."""
    n = 5 if size < 0.8 else 7 if size < 1.4 else 9
    fan = np.linspace(-1, 1, n)
    for i in sorted(range(n), key=lambda i: -abs(fan[i])):
        t = fan[i]
        h = (11 - 4.5 * abs(t) + rng.uniform(-1.2, 1.2)) * size
        blade(a, x + int(round(t * 1.8 * size)), y, max(3, int(round(h))),
              (t * 5.5 + 0.8) * size, tip="e6" if i % 2 else "e5",
              body="e4" if i % 3 else "e5")
    w = int(round(2 * size)) + 1
    for q in range(-w, w + 1):
        if 0 <= x + q < a.shape[1] and 0 <= y < a.shape[0]:
            a[y, x + q] = ix("e1" if abs(q) < w - 1 else "e2")


def dune_sheet():
    idx, cell, names = px.read_sheet(os.path.join(HERE, "..", "grass-spring.png"))
    cells = px.sheet_cells(idx, cell, names)
    names = [n for n in names if not n.startswith("full")]

    def paint(n):
        g = cells[n] > 0
        rng = np.random.default_rng(h_of(n, 9))
        a = np.zeros((N, N), np.uint8)
        spots = []
        for y in range(8, N):
            for x in range(4, N - 4):
                near = g[max(0, y - 3):y + 4, max(0, x - 2):x + 3]
                if near.any() and not near.all():
                    spots.append((x, y))
        rng.shuffle(spots)
        placed = []
        for (x, y) in spots:
            if all(abs(x - q) + abs(y - r) > 7 for q, r in placed) and len(placed) < (
                    1 if h_of(n, 13) % 5 < 2 else 2):
                placed.append((x, y))
        # The straight edges run on for many tiles: each version its own rhythm, one near bare.
        set_edges = {"edge-top": [(5, 10, 0.95)], "edge-top-v2": [(11, 9, 0.5)],
                     "edge-top-v3": [(4, 9, 0.6), (11, 11, 1.0)],
                     "edge-bottom": [(9, 12, 0.9)], "edge-bottom-v2": [(4, 10, 0.55)],
                     "edge-bottom-v3": [(5, 12, 1.0), (12, 10, 0.6)]}
        spots = set_edges.get(n) or [(x, y, rng.uniform(0.62, 0.95)) for x, y in placed]
        for (x, y, size) in sorted(spots, key=lambda p: p[1]):
            tuft(a, x, y, rng, size)
        return a
    sheet("dune", names, paint)


# ---- mud -----------------------------------------------------------------------------------

def mud(name):
    base, k = split(name)
    rng = np.random.default_rng(h_of(name, 11))
    a = np.full((N, N), ix("s2"), np.uint8)
    dabs(a, rng, "s3", 3, 3, 6)
    dabs(a, rng, "s1", 2, 2, 4, on=(ix("s2"),))
    if base == "full" and k == 5:  # a wet sheen
        x, y = 6, 9
        for q in range(7):
            a[y, x + q - 1] = ix("s1")
            a[y + 1, x + q] = ix("o1")
        for q in range(2, 5):
            a[y + 1, x + q] = ix("o3")
        for q in range(1, 6):
            a[y + 2, x + q] = ix("s3")
    if base != "full":
        d = dist(base) + wobble(name, 1.2, 2.0, 5)
        up = np.zeros((N, N))
        up[1:] = d[:-1]
        up[0] = d[0]
        a[d < 1.6] = ix("s3")
        a[(d < 1.6) & (up <= 0)] = ix("s4")
        dn = np.ones((N, N))
        dn[:-1] = d[1:]
        a[(d < 1.6) & (dn <= 0)] = ix("s1")
        a[d <= 0] = 0
    return a


# ---- loose stamps --------------------------------------------------------------------------

def save(name, a):
    ys, xs = np.nonzero(a)
    px.write_indexed(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1],
                     os.path.join(HERE, name + ".png"))


def ripples(name, w, lines, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((lines * 4 + 6, w + 8), np.uint8)
    for n in range(lines):
        inset = abs(n - (lines - 1) / 2) * 3 + rng.uniform(0, 4)
        ph, amp = rng.uniform(0, 6.28), rng.uniform(0.8, 1.4)
        x0, x1 = int(2 + inset), int(w - inset + rng.uniform(0, 4))
        gap = rng.integers(x0 + 5, max(x0 + 6, x1 - 5))
        for x in range(x0, x1):
            if gap <= x < gap + 2 and w > 18:
                continue
            y = int(round(2 + n * 4 + amp * math.sin(x / 4.2 + ph)))
            end = min(x - x0, x1 - 1 - x)
            a[y, x] = ix("t4" if end < 3 else "t3")
            if end >= 2:
                a[y + 1, x] = ix("t6")
    save(name, a)


def art(name, rows, key=None):
    """A hand drawn stamp: two characters a pixel, `..` empty."""
    a = np.zeros((len(rows), max(len(r) for r in rows) // 2), np.uint8)
    for y, r in enumerate(rows):
        for x in range(0, len(r), 2):
            if r[x:x + 2] != "..":
                a[y, x // 2] = ix(r[x:x + 2])
    save(name, a)


def wrack(name, w, seed):
    """A tide line: small flat rags of dried weed strung along a bent line, thick in places,
    with a few crumbs of shell caught in it."""
    rng = np.random.default_rng(seed)
    a = np.zeros((16, w), np.uint8)
    ph = rng.uniform(0, 6.28)
    x = 1
    while x < w - 6:
        t = x / w
        y = int(round(8 + 2.4 * math.sin(x / 11 + ph)))
        n = int(rng.integers(3, 8))
        a[y, x:min(w, x + n)] = ix("j2")
        if n > 4:
            a[y - 1, x + 1:min(w, x + n - 2)] = ix("j3")
            a[y + 1, x + 2:min(w, x + n)] = ix("j1")
        if n > 5 and rng.random() < 0.6:
            a[y + 2, x + 3:min(w, x + n + 1)] = ix("j2")
        if rng.random() < 0.35:
            q = min(w - 2, x + n + 1)
            a[y + 1, q] = ix("t7")
            a[y + 2, q] = ix("t3")
        x += n + int(rng.integers(0, 3 if 0.2 < t < 0.8 else 5))
    save(name, a)


def slab(name, w, h, seed, crack="h2"):
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w), np.uint8)
    m = patch(a, w * 0.42, h * 0.45, w * 0.38, h * 0.38, rng, "h5", "h6", "h2", crack)
    patch(a, w * 0.76, h * 0.68, w * 0.21, h * 0.25, rng, "h5", "h6", "h2")
    sub = np.zeros_like(a)
    sub[:] = a
    ys, xs = np.nonzero(m)
    for _ in range(w * h // 60):
        q = int(rng.integers(0, len(ys)))
        y, x = ys[q], xs[q]
        for dx in range(int(rng.integers(2, 5))):
            if x + dx < w and a[y, x + dx] == ix("h5"):
                a[y, x + dx] = ix("h6")
    save(name, a)


def rubble(name, w, h, n, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w), np.uint8)
    pts = sorted(((rng.normal(h / 2, h / 6), rng.normal(w / 2, w / 5)) for _ in range(n)))
    for (cy, cx) in pts:
        s = int(rng.integers(1, 4))
        x, y = int(np.clip(cx, 1, w - 5)), int(np.clip(cy, 1, h - 4))
        shape = {1: ["66", "22"], 2: [".66.", "6543", ".22."], 3: ["66.", "653", "222"]}[s]
        for r, row in enumerate(shape):
            for q, c in enumerate(row):
                if c != "." and y + r < h and x + q < w:
                    a[y + r, x + q] = ix("h" + c)
    save(name, a)


def ruts(name, w, h, upright):
    """Cart ruts, 32 px long and periodic, so a run of them joins end to end."""
    a = np.zeros((h, w), np.uint8)
    ln = h if upright else w
    for lane in (2, 11):
        for q in range(ln):
            off = lane + int(round(0.55 * math.sin(2 * math.pi * q / ln)))
            worn = (q * 7 + lane) % 11 < 1
            for k, t in ((0, "h3"), (1, "h3"), (2, "h5")):
                y, x = (q, off + k) if upright else (off + k, q)
                if not (worn and k == 0):
                    a[y, x] = ix(t)
    px.write_indexed(a, os.path.join(HERE, name + ".png"))


def stamps():
    ripples("sand-detail-ripple-a", 26, 3, 4)
    ripples("sand-detail-ripple-b", 18, 2, 9)
    ripples("sand-detail-ripple-c", 36, 4, 21)
    art("sand-detail-pebbles-a", [
        "..............k4k3......",
        "..k4k3k3......k2t2t3....",
        "k4k3k3k2t2..............",
        "k2k2k2t2t3......t7t2....",
        "..t3t3..........t3......",
        "..........k4k3k2........",
        "..........t2t2t3........"])
    art("sand-detail-pebbles-b", [
        "..m3m2......",
        "m3m2m1t3....",
        "t2t2t2..k4k3",
        "........t2t2"])
    art("sand-detail-pebbles-c", [
        "k4k3............t3",
        "t2t2t3....k4k3k2..",
        "..........k3k2k2t2",
        "....m3m2..t2t2t2..",
        "....t2t2.........."])
    art("sand-detail-shell-a", [
        "..n4n4n3..",
        "n4n3n4n3n2",
        "n3n4n3n2n1",
        "..n2n2n1t2",
        "....t2t2.."])
    art("sand-detail-shell-b", [
        "..m4m4....",
        "m4m2m3m2..",
        "m3m4m2m1t2",
        "..t2t2t2.."])
    art("sand-detail-crumbs-a", [
        "t7t3..........t7",
        "..............t3",
        "......n4n3......",
        "......t3t3..t7..",
        "..t7........t3..",
        "..t3............"])
    art("sand-detail-crumbs-b", [
        "....t7..........",
        "....t3....m4m3..",
        "..........t3t3..",
        "t7t3............",
        "........t7......",
        "........t3......"])
    wrack("sand-detail-weed-a", 44, 3)
    wrack("sand-detail-weed-b", 28, 8)
    wrack("sand-detail-weed-c", 16, 14)
    for n, seed, feet in (("a", 5, ((9, 19, 1.1), (21, 17, 0.8), (17, 22, 1.45))),
                          ("b", 12, ((8, 14, 0.8), (15, 16, 1.15))),
                          ("c", 19, ((9, 17, 1.35),))):
        a = np.zeros((26, 34), np.uint8)
        rng = np.random.default_rng(seed)
        for (x, y, size) in sorted(feet, key=lambda q: q[1]):
            tuft(a, x, y, rng, size)
        save("sand-detail-dune-" + n, a)
    for n, w, seed in (("a", 34, 3), ("b", 24, 6), ("c", 18, 10)):  # a long low swell
        a = np.zeros((6, w), np.uint8)
        for x in range(w):
            t = x / (w - 1)
            y = 3 - int(round(1.6 * math.sin(math.pi * t)))
            if (x * 7 + seed) % 13:
                a[y, x] = ix("x5" if 0.25 < t < 0.7 else "x4")
            if 0.2 < t < 0.85:
                a[y + 1, x] = ix("x4")
            if 0.3 < t < 0.75:
                a[y + 2, x] = ix("x2")
        save("sea-detail-swell-" + n, a)
    for n, w, h, seed in (("a", 46, 20, 4), ("b", 30, 14, 9), ("c", 20, 10, 15)):
        a = np.zeros((h, w), np.uint8)
        rng = np.random.default_rng(seed)
        snowpatch(a, w * 0.42, h * 0.45, w * 0.36, h * 0.34, rng)
        snowpatch(a, w * 0.74, h * 0.66, w * 0.2, h * 0.24, rng)
        save("stonefloor-snow-" + n, a)
    slab("stonefloor-detail-slab-a", 40, 26, 2)
    slab("stonefloor-detail-slab-b", 28, 18, 7)
    slab("stonefloor-detail-slab-c", 56, 32, 11)
    rubble("stonefloor-detail-rubble-a", 24, 14, 9, 3)
    rubble("stonefloor-detail-rubble-b", 14, 10, 5, 8)
    art("stonefloor-detail-picks-a", [
        "....h2......h2....",
        "..h2h6....h2h6....",
        "h2h6....h2h6....h2",
        "h6....h2h6....h2h6",
        "......h6......h6.."])
    art("stonefloor-detail-picks-b", [
        "..h2....h2",
        "h2h6..h2h6",
        "h6..h2h6..",
        "....h6...."])
    ruts("stonefloor-detail-ruts-across", 32, 16, False)
    ruts("stonefloor-detail-ruts-along", 16, 32, True)
    art("mud-detail-puddle-a", [
        "......s1s1s1s1s1s1........",
        "..s1s1o1o1o2o2o2o1s1s1....",
        "s1o1o2o2o3o3o3o2o2o2o1s1..",
        "s1o1o2o3o4o3o2o2o2o1o1s3..",
        "..s3o1o1o2o2o2o1o1s3s3....",
        "......s3s3s3s3s3s3........"])
    art("mud-detail-puddle-b", [
        "....s1s1s1s1....",
        "s1s1o1o2o2o1s1..",
        "s1o2o3o4o2o1s3..",
        "..s3s3s3s3s3...."])
    art("mud-detail-prints", [  # a wading bird crossed here
        "....s1..............",
        "s1s1s1s1............",
        "....s1......s1......",
        "........s1s1s1s1....",
        "............s1......",
        "..................s1",
        "..............s1s1s1",
        "..................s1"])


def lump(shape, cx, cy, rx, ry, p, power=2.3):
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]
    dx, dy = (xs + 0.5 - cx) / rx, (ys + 0.5 - cy) / ry
    th = np.arctan2(dy, dx)
    r = (np.abs(dx) ** power + np.abs(dy) ** power) ** (1 / power)
    return r * (1 + 0.07 * np.sin(3 * th + p) + 0.05 * np.sin(5 * th + 2 * p)), dx, dy


def step(m, dy, dx):
    """The mask moved by dy, dx."""
    out = np.zeros_like(m)
    H, W = m.shape
    out[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[
        max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
    return out


def rockpool(name, w, h, shelf, pool, stones, extra=()):
    """A tidal pool lying in a low shelf of grey rock. shelf, pool: lumps (cx, cy, rx, ry) added
    up; stones: loose boulders on its rim, back to front."""
    a = np.zeros((h, w), np.uint8)
    rk = np.zeros((h, w), bool)
    for k, (cx, cy, rx, ry) in enumerate(shelf):
        rk |= lump(a.shape, cx, cy, rx, ry, k * 1.7 + 0.4)[0] < 1
    water = np.zeros((h, w), bool)
    for k, (cx, cy, rx, ry) in enumerate(pool):
        water |= lump(a.shape, cx, cy, rx, ry, k * 2.1)[0] < 1
    a[rk] = ix("k3")
    face = rk & ~(step(rk, -1, 0) & step(rk, -2, 0) & step(rk, -3, 0))  # the low front face
    a[face] = ix("k2")
    a[rk & ~step(rk, -1, 0)] = ix("k1")
    a[rk & ~face & ~step(rk, 2, 1)] = ix("k4")
    # The pool: a dark back wall, deep water under it, the lit shallow side toward the viewer.
    a[water] = ix("x4")
    a[water & ~(step(water, 3, 0) & step(water, 4, 1))] = ix("x3")
    a[water & ~(step(water, 1, 0) & step(water, 2, 0))] = ix("k1")
    low = water & ~(step(water, -1, 0) & step(water, -2, 0))
    a[low] = ix("x5")
    lip = rk & ~water & step(water, 1, 0)
    a[lip & ~face] = ix("k4")
    for k, (cx, cy, rx, ry) in enumerate(stones):
        r, dx, dy = lump(a.shape, cx, cy, rx, ry, k * 1.3 + 2)
        m = r < 1
        a[m] = ix("k3")
        a[m & (dy + 0.4 * dx > 0.25)] = ix("k2")
        a[m & (dy + 0.4 * dx > 0.8)] = ix("k1")
        a[m & (dy + 0.6 * dx < -0.45)] = ix("k4")
        a[m & ~(step(m, 1, 0) & step(m, -1, 0) & step(m, 0, 1) & step(m, 0, -1))] = ix("k0")
        rk |= m
    body = rk | water
    a[body & ~(step(body, 1, 0) & step(body, -1, 0) & step(body, 0, 1) & step(body, 0, -1))] = (
        ix("k0"))
    for (x, y, toks) in extra:
        for q in range(0, len(toks), 2):
            if toks[q:q + 2] != "..":
                a[y, x + q // 2] = ix(toks[q:q + 2])
    save(name, a)


def pools():
    rockpool("rockpool-a", 30, 20, [(13, 11, 10.5, 6.4), (20, 12, 7, 5)],
             [(13, 10.5, 6, 3.2)], [(22, 9, 5, 4.6), (4.6, 12, 3.4, 3)],
             [(11, 11, "x6x7"), (15, 13, "x6"), (8, 15, "j2j3j2"), (9, 16, "j1j2")])
    rockpool("rockpool-b", 46, 30, [(20, 16, 17, 10), (33, 18, 10, 7.5)],
             [(18, 15, 9.5, 5), (26, 17, 6.5, 3.8)],
             [(8, 8, 7, 6), (36, 13, 6.4, 6), (41, 20, 4, 3.6)],
             [(14, 15, "x6x7x7"), (24, 18, "x6x7"), (20, 23, "j2j3j3j2"), (21, 24, "j1j2j2"),
              (28, 22, "j2j3"), (14, 18, "..a2"), (13, 19, "a2a3a2"), (14, 20, "a1"),
              (32, 23, "n3"), (34, 22, "n3"), (33, 24, "n2")])
    rockpool("rockpool-c", 68, 44, [(26, 23, 23, 15), (47, 26, 17, 12), (36, 32, 18, 8)],
             [(23, 21, 13, 7.5), (37, 25, 11, 6)],
             [(12, 11, 9.5, 8.5), (24, 7, 6, 5.4), (55, 16, 9, 8.6), (62, 27, 4.6, 4.4),
              (7, 27, 5, 4.6)],
             [(16, 21, "x6x7x7x6"), (32, 26, "x6x7x7"), (27, 23, "x6x7"), (25, 34, "j2j3j3j2j2"),
              (26, 35, "j1j2j2j2"), (28, 36, "j1j2"), (44, 32, "j2j3j2"), (45, 33, "j1j2"),
              (20, 25, "..c3"), (19, 26, "c3c4c3"), (20, 27, "c2"), (40, 34, "n3"), (42, 35, "n3"),
              (38, 35, "n2"), (13, 31, "n3"), (15, 32, "n3")])


def main():
    if FROZEN and "--force" not in sys.argv:
        sys.exit("the PNGs are the source (hand edited after the seed); --force to reseed")
    sheet("sand", piece_names(8), sand)
    sheet("stonefloor", piece_names(8), stonefloor)
    sheet("stonefloor-winter", piece_names(8), lambda n: stonefloor(n, True))
    sheet("sea", piece_names(8), sea)
    sheet("seadeep", piece_names(8), seadeep)
    for f in range(4):
        sheet(f"surf-{f}", piece_names(0, False), lambda n, f=f: surf(n, f))
    shore()
    sheet("mud", piece_names(6), mud)
    dune_sheet()
    stamps()
    pools()


if __name__ == "__main__":
    main()
