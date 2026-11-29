"""Seed only (the PNG is the source, ADR 0018): run once, then refine by hand with px.
Spring ground swatches for note 116 step 3, 64 by 64, seamless (everything wraps).

    python3 terrain/legacy/swatch-seed.py [grass|earth|path|tilled ...]   (from art-source/)

grass:  rule 4 noise in four turf tones (U2 to U5), made by annealing a small energy
        model: vertical light-over-dark steps are rewarded (a blade with a lit tip),
        same tone neighbours are penalised (mostly single pixels), tone shares held to
        the targets, a faint smooth field shifts the tone a little (no flat patches).
earth:  dirt 2 bulk with earth Y0/Y1 near tone grain, a few separate pebbles.
path:   dirt 3 bulk with grain N0 to N2, faint smooth wear, pebble groups.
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
def grass(seed=116):
    rng = random.Random(seed)
    tones = [ix("turf", s) for s in (2, 3, 4, 5)]
    target = np.array([0.12, 0.40, 0.36, 0.12])
    field = smooth_field(rng, 2.0)
    t = np.array([[rng.choices(range(4), target)[0] for _ in range(N)] for _ in range(N)])
    w_same_h, w_same_v, w_up, w_far, w_diag, w_share, w_field = 1.0, 0.1, 1.1, 0.7, 0.2, 400.0, 0.12
    counts = np.bincount(t.ravel(), minlength=4).astype(float)

    def local(x, y, k):
        e = 0.0
        up, dn = t[(y - 1) % N, x], t[(y + 1) % N, x]
        lf, rt = t[y, (x - 1) % N], t[y, (x + 1) % N]
        e += w_same_h * ((k == lf) + (k == rt))
        e += w_same_v * ((k == up) + (k == dn))
        # a blade: the pixel above is one step lighter (tip on top), lean allowed
        e -= w_up * ((up == k + 1) + (k == dn + 1))
        e += w_far * sum(abs(k - n) >= 2 for n in (up, dn, lf, rt))
        diag = (t[(y - 1) % N, (x - 1) % N], t[(y - 1) % N, (x + 1) % N],
                t[(y + 1) % N, (x - 1) % N], t[(y + 1) % N, (x + 1) % N])
        e += w_diag * sum(k == d for d in diag)  # no checkerboard
        if k == 3 and dn != 2:  # the light tone sits on a blade, not loose
            e += 0.8
        e -= w_field * field[y, x] * (k - 1.5)
        return e

    temp = 2.0
    for sweep in range(40):
        for _ in range(N * N):
            x, y = rng.randrange(N), rng.randrange(N)
            old, new = t[y, x], rng.randrange(4)
            if new == old:
                continue
            c2 = counts.copy()
            c2[old] -= 1
            c2[new] += 1
            d_share = w_share * (((c2 / (N * N) - target) ** 2).sum()
                                 - ((counts / (N * N) - target) ** 2).sum()) * 100
            d = local(x, y, new) - local(x, y, old) + d_share
            if d < 0 or rng.random() < math.exp(-d / temp):
                t[y, x] = new
                counts = c2
        temp = max(0.25, temp * 0.9)
    return np.array(tones)[t]


# ---- dirt ---------------------------------------------------------------------------
def pebble(a, rng, x, y, lit, body, dark, big=True):
    shape = rng.choice(("2x2", "L", "bar")) if big else "dot"
    if shape == "2x2":
        put(a, x, y, lit), put(a, x + 1, y, body), put(a, x, y + 1, body), put(a, x + 1, y + 1, dark)
    elif shape == "L":
        put(a, x, y, lit), put(a, x + 1, y, body), put(a, x + 1, y + 1, dark)
    elif shape == "bar":
        put(a, x, y, lit), put(a, x + 1, y, body), put(a, x + 2, y, body), put(a, x + 2, y + 1, dark)
    else:
        put(a, x, y, lit), put(a, x + 1, y + 1, dark)


def spaced_points(rng, n, gap):
    pts, tries = [], 0
    while len(pts) < n:
        tries += 1
        if tries % 2000 == 0:
            gap -= 1  # the spacing cannot always be met on a 64 px torus
        p = (rng.randrange(N), rng.randrange(N))
        if p[0] % 16 in (0, 13, 14, 15) or p[1] % 16 in (0, 14, 15):
            continue  # off the 16 px window edges (pebbles would cut there, and seam)
        if all(min(abs(p[0] - q[0]), N - abs(p[0] - q[0])) ** 2
               + min(abs(p[1] - q[1]), N - abs(p[1] - q[1])) ** 2 >= gap * gap for q in pts):
            pts.append(p)
    return pts


def earth(seed=117):
    rng = random.Random(seed)
    field = smooth_field(rng, 5.0)
    a = grain(rng, ix("dirt", 2), [ix("earth", 0), ix("earth", 1)], [0.16, 0.13], field, 0.3)
    for x, y in spaced_points(rng, 7, 16):
        pebble(a, rng, x, y, ix("grain", 1), ix("dirt", 3), ix("dirt", 1))
    return a


def path(seed=118):
    rng = random.Random(seed)
    wear = smooth_field(rng, 4.0)
    a = grain(rng, ix("dirt", 3), [ix("grain", 0), ix("grain", 1), ix("grain", 2)],
              [0.15, 0.13, 0.05], wear, 0.4)
    for gx, gy in spaced_points(rng, 5, 24):
        for _ in range(rng.choice((2, 3, 3, 4))):
            x, y = gx + rng.randint(-4, 4), gy + rng.randint(-3, 3)
            if x % 16 in (0, 13, 14, 15) or y % 16 in (0, 14, 15):
                continue
            pebble(a, rng, x, y, ix("dirt", 4), ix("grain", 2), ix("dirt", 2))
    return a


def tilled(seed=119):
    rng = random.Random(seed)
    field = smooth_field(rng, 5.0)
    a = grain(rng, ix("soil", 2), [ix("soil", 1), ix("soil", 3)], [0.06, 0.15], field, 0.4)
    for gy in range(0, N, 4):
        for gx in range(0, N, 4):
            if rng.random() < 0.55:
                x, y = gx + rng.randint(0, 3), gy + rng.randint(0, 3)
                put(a, x, y, ix("soil", 0))
                if rng.random() < 0.3:
                    put(a, x, y + 1, ix("soil", 1))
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
