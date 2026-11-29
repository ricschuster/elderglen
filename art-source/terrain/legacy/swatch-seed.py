"""Seed only (the PNG is the source, ADR 0018): run once, then refine by hand with px.
Spring ground swatches for note 116 step 3, 64 by 64, seamless (everything wraps).

    python3 terrain/legacy/swatch-seed.py [grass|earth|path|tilled ...]   (from art-source/)

grass:  four turf tones (U2 to U5). Round 1 was rule 4 fine noise and read as carpet;
        round 2 a calmer noise with lit flecks, still static at 4x. Round 3: a quiet U3
        field with sparse U2 grain, and jittered groups of 2 or 3 leaning blades (U2
        root, U4 body, U5 tip) so blades read at 4x; rule 4's single pixel share is
        given up for that (owner and coordinator, 2026-11-29).
earth:  dirt 2 bulk with earth Y0/Y1 near tone grain, rounded 3 to 6 px stones.
path:   track J1 bulk with J0/J2 grain, soft scuffs, larger stones, some in groups.
tilled: soil S2 bulk, S1/S3 grain, dark S0 dots on a jittered 4 px grid.
`stats` prints the numbers the report quotes (shares, neighbour value difference,
single pixel groups)."""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import px  # noqa: E402

N = 64
OUT = os.path.join(HERE, "..")


def ix(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def smooth_field(rng, scale):
    """Toroidal smooth noise, mean 0, std 1: white noise low passed in Fourier space."""
    w = np.array([[rng.gauss(0, 1) for _ in range(N)] for _ in range(N)])
    f = np.fft.fftfreq(N)
    fx, fy = np.meshgrid(f, f)
    k = np.exp(-(fx ** 2 + fy ** 2) * (scale ** 2) * 2 * math.pi ** 2)
    s = np.real(np.fft.ifft2(np.fft.fft2(w) * k))
    return (s - s.mean()) / (s.std() or 1)


def grain(rng, bulk, tones, shares, field=None, bias=0.0):
    """Bulk tone with sparse near tones; field > 0 favours tones[-1], < 0 tones[0]."""
    a = np.full((N, N), bulk, int)
    for y in range(N):
        for x in range(N):
            r = rng.random()
            acc = 0.0
            for k, (t, p) in enumerate(zip(tones, shares)):
                if field is not None:
                    side = -1 if k == 0 else 1
                    p = p * math.exp(side * bias * field[y, x])
                acc += p
                if r < acc:
                    a[y, x] = t
                    break
    return a


def put(a, x, y, v):
    a[y % N, x % N] = v


# ---- grass --------------------------------------------------------------------------
# Round 3: readable blade groups on a quiet field. Templates are drawn leaning right and
# mirrored for a left lean (30 percent): T lit tip (U5), b blade body (U4), r dark root
# (U2) that separates each group from the field.
BLADES = [
    (["T.T", "b.b", "b.b", ".b.", ".r."], 3),              # V
    (["..T", "T.b", "b.b", "bb.", "rr."], 3),              # leaning pair
    ([".T..", ".b.T", "Tb.b", "bbb.", "rrr."], 3),         # Y of three
    ([".T", ".b", "b.", "b.", "r."], 2),                   # single, leaning
    (["T..", "b.T", "b.b", ".bb", ".rr"], 3),              # pair
    (["..T.", "T.b.", "b.b.", "b.bT", ".bb.", ".rr."], 2),  # tall fan of three
    (["T", "b", "b", "r"], 1),                             # single, upright
]
BLADE_STEP = {"T": 5, "b": 4, "r": 2}
BLADE_AREA = 50  # about one group per 50 px, at least 6 px apart


def grass(seed=116):
    """Round 3: the field is mostly U3 with sparse U2 grain and a few soft U2 clusters,
    and single U4 grain only (U4 and U5 belong to the blades). Blade groups sit jittered,
    never on a lattice, each inside one 16 px window so window pairings show no seam."""
    rng = random.Random(seed)
    tones = [ix("turf", s) for s in range(8)]
    t = np.full((N, N), 3, int)
    t[smooth_field(rng, 0.9) < -2.0] = 2
    smooth_field(rng, 0.9)  # round 3 dropped the U4 clusters; keeps the random stream
    r = np.array([[rng.random() for _ in range(N)] for _ in range(N)])
    t[r < 0.06] = 2
    t[(r >= 0.06) & (r < 0.075)] = 4
    gap = int(math.sqrt(BLADE_AREA) * 0.85)
    shapes, weights = zip(*BLADES)
    placed, tries = [], 0
    while len(placed) < N * N // BLADE_AREA and tries < 300000:
        tries += 1
        shape = rng.choices(shapes, weights)[0]
        flip = rng.random() < 0.3
        x, y = rng.randrange(N), rng.randrange(N)  # (x, y): bottom left of the group
        if y % 16 < len(shape) - 1 or x % 16 > 16 - len(shape[0]):
            continue  # the group would straddle a window edge
        if all(min(abs(x - q[0]), N - abs(x - q[0])) ** 2
               + min(abs(y - q[1]), N - abs(y - q[1])) ** 2 >= gap * gap for q, _, _ in placed):
            placed.append(((x, y), shape, flip))
    for (x, y), shape, flip in placed:
        h = len(shape)
        for j, row in enumerate(shape):
            row = row[::-1] if flip else row
            for i, c in enumerate(row):
                if c in BLADE_STEP:
                    t[(y - h + 1 + j) % N, (x + i) % N] = BLADE_STEP[c]
                if c == "T" and j == 0 and t[(y - h) % N, (x + i) % N] >= 4:
                    t[(y - h) % N, (x + i) % N] = 3  # a calm pixel above the top tips
    return np.array(tones)[t]


# ---- dirt ---------------------------------------------------------------------------
# Rounded stones, rows top to bottom: l lit (top left), b body, d dark (bottom right).
STONES = {
    3: [["lb", ".d"]],
    4: [["lb", "bd"]],
    5: [["lbb", ".bd"], [".lb", "lbd"]],
    6: [["lbb", "bbd"], [".lb", "lbb", ".bd"]],
    8: [[".lb.", "lbbd", ".bd."], ["lbb.", "bbbd", ".dd."]],
}


def stone_fits(x, y, shape):
    h, w = len(shape), len(shape[0])
    return 1 <= x % 16 <= 15 - w and 1 <= y % 16 <= 15 - h  # off the window edges


def stone(a, x, y, shape, lit, body, dark):
    for j, row in enumerate(shape):
        for i, c in enumerate(row):
            if c != ".":
                put(a, x + i, y + j, {"l": lit, "b": body, "d": dark}[c])


def stone_spots(a, rng, spots, sizes, group_share, lit, body, dark):
    """Spots spread irregularly; some hold a loose group of 2 or 3 stones."""
    for gx, gy in spaced_points(rng, spots, 9, edges=False):
        n = rng.choice((2, 2, 3)) if rng.random() < group_share else 1
        placed, tries = 0, 0
        while placed < n and tries < 60:
            tries += 1
            shape = rng.choice(STONES[rng.choice(sizes)])
            x = gx + (rng.randint(-3, 3) if placed else 0)
            y = gy + (rng.randint(-3, 3) if placed else 0)
            if not stone_fits(x, y, shape):
                if not placed:
                    gx, gy = rng.randrange(N), rng.randrange(N)
                continue
            stone(a, x, y, shape, lit, body, dark)
            placed += 1


def spaced_points(rng, n, gap, edges=True):
    pts, tries = [], 0
    while len(pts) < n:
        tries += 1
        if tries % 2000 == 0:
            gap -= 1  # the spacing cannot always be met on a 64 px torus
        p = (rng.randrange(N), rng.randrange(N))
        if edges and (p[0] % 16 in (0, 13, 14, 15) or p[1] % 16 in (0, 14, 15)):
            continue  # off the 16 px window edges
        if all(min(abs(p[0] - q[0]), N - abs(p[0] - q[0])) ** 2
               + min(abs(p[1] - q[1]), N - abs(p[1] - q[1])) ** 2 >= gap * gap for q in pts):
            pts.append(p)
    return pts


def earth(seed=117):
    rng = random.Random(seed)
    field = smooth_field(rng, 5.0)
    a = grain(rng, ix("dirt", 2), [ix("earth", 0), ix("earth", 1)], [0.16, 0.13], field, 0.3)
    stone_spots(a, rng, 12, (3, 4, 5, 5, 6), 0.3, ix("dirt", 4), ix("dirt", 3), ix("dirt", 1))
    return a


def path(seed=118):
    """Round 2: half a step over the field earth on the TRACK ramp (J1 bulk, J0/J2 grain),
    soft darker scuffs, stones a little larger and more of them."""
    rng = random.Random(seed)
    wear = smooth_field(rng, 4.0)
    a = grain(rng, ix("track", 1), [ix("track", 0), ix("track", 2)], [0.16, 0.16], wear, 0.3)
    # scuffs: short soft streaks one tone down, dithered ends, inside a window
    placed = 0
    while placed < 6:
        L, x0, y0 = rng.randint(5, 9), rng.randrange(N), rng.randrange(N)
        if not (1 <= x0 % 16 <= 14 - L and 2 <= y0 % 16 <= 12):
            continue
        tilt = rng.choice((0, 0, 1, -1))
        for i in range(L):
            yy = y0 + (tilt * i) // 4
            end = i in (0, L - 1)
            for dy in (0, 1):
                if rng.random() < (0.4 if end else 0.95 if dy == 0 else 0.55):
                    put(a, x0 + i, yy + dy, ix("dirt", 2) if rng.random() < 0.75 else ix("earth", 0))
        placed += 1
    stone_spots(a, rng, 11, (4, 5, 6, 6, 8), 0.45, ix("dirt", 4), ix("grain", 1), ix("dirt", 1))
    return a


def tilled(seed=119):
    rng = random.Random(seed)
    field = smooth_field(rng, 5.0)
    a = grain(rng, ix("soil", 2), [ix("soil", 1), ix("soil", 3)], [0.04, 0.12], field, 0.4)
    for gy in range(0, N, 4):
        for gx in range(0, N, 4):
            if rng.random() < 0.4:
                x, y = gx + rng.randint(0, 3), gy + rng.randint(0, 3)
                put(a, x, y, ix("soil", 0))
                if rng.random() < 0.25:  # a small clod: a second dot beside it
                    dx, dy = rng.choice(((1, 0), (0, 1), (1, 1)))
                    put(a, x + dx, y + dy, ix("soil", 1))
    return a


# ---- numbers ------------------------------------------------------------------------
def stats(a, label):
    v = px.value_of(a)
    nd = (np.abs(v - np.roll(v, 1, 1)).mean() + np.abs(v - np.roll(v, 1, 0)).mean()) / 2
    same = ((a == np.roll(a, 1, 1)) | (a == np.roll(a, -1, 1))
            | (a == np.roll(a, 1, 0)) | (a == np.roll(a, -1, 0)))
    tones, counts = np.unique(a, return_counts=True)
    share = ", ".join(f"{px.LETTER[px.RAMP_OF[t]]}{px.STEP_OF[t]} {c / a.size:.0%}" for t, c in zip(tones, counts))
    print(f"{label}: {share}; neighbour dv {nd:.3f}; single px {1 - same.mean():.0%}")


def main():
    which = sys.argv[1:] or ["grass", "earth", "path", "tilled"]
    for name in which:
        a = globals()[name]()
        out = os.path.join(OUT, f"{name}-spring-swatch.png")
        px.write_indexed(a, out)
        stats(a, name)


if __name__ == "__main__":
    main()
