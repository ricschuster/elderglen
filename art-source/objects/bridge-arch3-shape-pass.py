#!/usr/bin/env python3
"""bridge-arch3-shape-pass: BD2b, the shape pass on the arch bridge's deck (note 126).

Reads the BD2 pictures (bridge-arch-bd2.png and bridge-arch-bd2-winter.png, 128 by 92, kept as
the record) and writes bridge-arch.png and bridge-arch-winter.png (same size, anchor (64, 91)).
Rerunning redoes the whole pass. Only the deck's earth pixels change; the arch, wing walls, moss,
copings and the stone pebbles are untouched.
  1. the deck speckle is worn into a track: two faint wheel ruts along the crossing (they follow
     the hump and wander a row now and then, with gaps), a lighter worn middle between them,
     darker packed rows by the two parapets, and far fewer random flecks;
  2. both ends fade the track features out over 12 columns into the plain earth the road tile
     has, so the deck meets the road and the copings with no seam;
  3. winter: the same track, trodden bare in the snow (ruts and a slushy middle), snow lying on
     the shoulders and by the parapets; the snow on the copings stays.
Run from art-source/:   python3 objects/bridge-arch3-shape-pass.py
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

I = px.INDEX_OF
RA = px.RAMP_OF
W, OY, HMAX, N = 128, 16, 16, 21
D2, D3, D1 = I[("dirt", 2)], I[("dirt", 3)], I[("dirt", 1)]
E0, E1 = I[("earth", 0)], I[("earth", 1)]
S7, S6 = I[("lawn", 7)], I[("lawn", 6)]


def rise(x):
    u = (x - 63.5) / 64.0
    return int(round(HMAX * (1 - u * u)))


def pick(r, *opts):
    """opts: (probability, index) pairs, the last one takes the rest."""
    acc = 0.0
    for p, s in opts[:-1]:
        acc += p
        if r < acc:
            return s
    return opts[-1][1]


def build(src, dst, winter):
    a = px.read_indexed(os.path.join(HERE, src))
    rng = np.random.default_rng(57)
    for x in range(W):
        d0 = 11 - rise(x) + OY
        w = min(1.0, min(x, W - 1 - x) / 12.0)  # 0 at the ends, 1 from 12 columns in
        wob = (round(0.7 * math.sin(x / 17.0)), round(0.7 * math.sin(x / 17.0 + 0.4)))
        for k in range(N):
            y = d0 + k
            if y >= a.shape[0] or RA[a[y, x]] not in ("dirt", "earth", "grain"):
                continue
            r, f = rng.random(), rng.random()
            feat = f < w  # this pixel gets the track feature, else plain earth
            ra, rb = 6 + wob[0], 14 + wob[1]
            if feat and k <= 1:  # packed by the far parapet
                s = pick(r, (0.6, D1), (0.3, E0), (0.1, E1)) if k == 0 else pick(r, (0.55, E0), (0.45, D2))
                if winter:
                    s = pick(r, (0.6, S7), (0.3, S6), (0.1, D2)) if k == 0 else pick(r, (0.7, S7), (0.2, S6), (0.1, D2))
            elif feat and k >= N - 2:  # packed under the near coping
                s = pick(r, (0.6, D1), (0.4, E0)) if k == N - 1 else pick(r, (0.55, E0), (0.45, D2))
                if winter:
                    s = pick(r, (0.6, S7), (0.3, S6), (0.1, D1)) if k == N - 1 else pick(r, (0.7, S7), (0.2, S6), (0.1, D2))
            elif feat and k in (ra, rb):  # a wheel rut, with gaps
                s = pick(r, (0.4, E0), (0.52, D1), (0.08, D2))
                if winter:
                    s = pick(r, (0.75, D1), (0.17, D2), (0.08, S6))
            elif feat and ra < k < rb:  # the worn middle, lighter
                s = pick(r, (0.3, E1), (0.7, D2)) if not winter else pick(r, (0.7, D2), (0.2, D3), (0.1, D1))
            else:  # shoulders and the plain earth at the ends
                if winter and feat:
                    s = pick(r, (0.78, S7), (0.14, S6), (0.08, D2))
                else:
                    s = pick(r, (0.07, E0), (0.07 + 0.12 * (1 - w), E1), (0.86 - 0.12 * (1 - w), D2))
            a[y, x] = s
    px.write_indexed(a, os.path.join(HERE, dst))


if not os.path.exists(os.path.join(HERE, "bridge-arch-bd2.png")):
    raise SystemExit("bridge-arch-bd2.png (the BD2 record) is missing")
build("bridge-arch-bd2.png", "bridge-arch.png", False)
build("bridge-arch-bd2-winter.png", "bridge-arch-winter.png", True)
print("wrote bridge-arch.png and bridge-arch-winter.png (128 by 92)")
