"""Colour direction mock (note 125, version 3: earthy with rich shade).

Takes two frames of the same game moment, the full frame and a ground only frame
(scripts/playtest/look-ground-split.mjs), splits ground from standing things by where
they differ, and regrades both the way the chosen direction asks. A target to build the
palette ramps toward, not art: nothing it writes goes into the game.

    python3 scripts/art/mock_grade.py <full.png> <ground.png> <out.png>

Prints value spread, light and dark shares and the share of strong colour, before and
after. Writes <out.png> and a grey copy beside it (<out>-values.png).
"""

import sys

import numpy as np
from PIL import Image


def rgb2hsv(x):
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    mx, mn = x.max(2), x.min(2)
    d = mx - mn
    h = np.zeros_like(mx)
    m = d > 0
    rm = m & (mx == r)
    gm = m & (mx == g) & ~rm
    bm = m & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    return np.stack([h / 6, np.where(mx > 0, d / np.maximum(mx, 1e-9), 0), mx], 2)


def hsv2rgb(x):
    h, s, v = (x[..., 0] % 1) * 6, x[..., 1], x[..., 2]
    i = np.floor(h) % 6
    f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    out = np.zeros(x.shape)
    for k, (a, b, c) in enumerate(
        [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]
    ):
        m = i == k
        out[..., 0][m], out[..., 1][m], out[..., 2][m] = a[m], b[m], c[m]
    return out


def stats(img):
    x = rgb2hsv(img)
    v, s = x[..., 2], x[..., 1]
    return "value spread %.2f, over 0.8 %2.0f%%, under 0.3 %2.0f%%, saturation over 0.7 %2.0f%%" % (
        v.std(), 100 * (v > 0.8).mean(), 100 * (v < 0.3).mean(), 100 * (s > 0.7).mean()
    )


def grade(full, ground):
    standing = np.abs(full - ground).sum(2) > 0.02
    h, s, v = (c.copy() for c in np.moveaxis(rgb2hsv(full), 2, 0))
    gr = ~standing
    hd = h * 360
    dirt = gr & (hd > 15) & (hd < 55)
    grass = gr & (hd >= 55) & (hd < 170)
    other = gr & ~dirt & ~grass
    h1, s1, v1 = h.copy(), s.copy(), v.copy()
    # Ground light: dirt lightest, grass a step under it, a touch yellower.
    v1[grass] = np.clip(0.12 + 0.84 * v[grass], 0, 1)
    s1[grass] = np.clip(s[grass] + 0.05, 0, 1)
    h1[grass] -= 0.01
    v1[dirt] = np.clip(0.40 + 0.72 * v[dirt], 0, 1)
    v1[other] = np.clip(0.2 + 0.8 * v[other], 0, 1)
    # Standing things darker, with more contrast.
    v1[standing] = np.clip((v[standing] - 0.5) * 1.3 + 0.40, 0, 1)
    # Rich shade: under value 0.62 saturation climbs as the tone darkens,
    # greens bend to teal and warm materials to wine.
    shade = np.clip((0.62 - v1) / 0.42, 0, 1)
    hd1 = (h1 * 360) % 360
    green = (hd1 >= 60) & (hd1 < 190)
    warm = (hd1 < 60) | (hd1 >= 330)
    s1 = np.clip(s1 + shade * 0.45 * (s1 > 0.08), 0, 1)
    h1[green] += shade[green] * 0.06
    h1[warm] -= shade[warm] * 0.05
    v1 = np.clip(v1 - shade * 0.04, 0, 1)
    # Lights stay muted and golden.
    s1[v1 > 0.8] *= 0.9
    return hsv2rgb(np.stack([h1, s1, v1], 2))


def main():
    full_p, ground_p, out_p = sys.argv[1:4]
    load = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(float) / 255
    full, ground = load(full_p), load(ground_p)
    out = grade(full, ground)
    print("before:", stats(full))
    print("after: ", stats(out))
    img = Image.fromarray((out * 255).astype(np.uint8))
    img.save(out_p)
    img.convert("L").save(out_p.rsplit(".", 1)[0] + "-values.png")


if __name__ == "__main__":
    main()
