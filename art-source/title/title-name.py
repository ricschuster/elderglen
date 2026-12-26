"""Draw art/title/title-name.png: the word Elderglen, lettered for the title (note 148).

Frozen since the shape pass (note 148): the PNG is the source and is edited by hand;
running this refuses to overwrite it.
Each letter is a set of pen strokes with a slanted broad nib, in the manner of an
uncial book hand, then coloured as raised gold with a dark oak outline.
"""

import json

import numpy as np
from PIL import Image

from title_common import OUT, ramp

W, H, S = 220, 64, 8
NIB = 6.2  # pen width in pixels
SLANT = np.radians(28)
DARK = ramp("thatch", 0)[0]
GOLD = ramp("wall", 2, 3, 4, 5) + ramp("gold", 4)

TOP, MID, BASE = 9, 21, 43  # ascender, x height and base line


def arc(cx, cy, rx, ry, a0, a1):
    a = np.radians(np.linspace(a0, a1, 40))
    return list(zip(cx + rx * np.cos(a), cy + ry * np.sin(a)))


def bez(*p):
    p = [np.array(q, float) for q in p]
    t = np.linspace(0, 1, 40)[:, None]
    if len(p) == 3:
        pts = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t**2 * p[2]
    else:
        pts = (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1]
        pts = pts + 3 * t**2 * (1 - t) * p[2] + t**3 * p[3]
    return [tuple(q) for q in pts]


def big_e(x):
    m = (TOP + BASE) / 2
    return [
        arc(x + 15, m, 12, 17, -42, -318),
        bez((x + 5, m), (x + 13, m - 2), (x + 22, m)),
    ], 29


def small_e(x):
    m = (MID + BASE) / 2
    return [
        arc(x + 11, m, 8.6, 10.2, -10, -318),
        bez((x + 4, m + 1), (x + 12, m + 1), (x + 19.5, m - 2)),
    ], 23


def ell(x):
    return [
        [(x + 2, TOP + 2), (x + 5, TOP)],
        [(x + 5, TOP), (x + 5, BASE - 5)],
        bez((x + 5, BASE - 5), (x + 5, BASE), (x + 11, BASE - 2)),
    ], 12


def dee(x):
    m = (MID + BASE) / 2
    return [
        arc(x + 11, m, 8.6, 10.2, -60, -300),
        [(x + 19, TOP + 1), (x + 19, BASE - 4)],
        [(x + 16, TOP + 3), (x + 19, TOP)],
        bez((x + 19, BASE - 5), (x + 19.5, BASE), (x + 24, BASE - 2)),
    ], 25


def arr(x):
    return [
        [(x + 2, MID + 2), (x + 5, MID)],
        [(x + 5, MID), (x + 5, BASE)],
        bez((x + 5, MID + 7), (x + 9, MID), (x + 13, MID + 0.5)),
        bez((x + 13, MID + 0.5), (x + 15, MID + 1), (x + 15.5, MID + 4)),
    ], 18


def gee(x):
    m = (MID + BASE) / 2
    return [
        arc(x + 11, m - 0.5, 8.6, 9.8, -55, -300),
        [(x + 19, MID), (x + 19, BASE + 4)],
        bez((x + 19, BASE + 3), (x + 18, BASE + 14), (x + 8, BASE + 13), (x + 3, BASE + 8)),
    ], 24


def enn(x):
    return [
        [(x + 2, MID + 2), (x + 5, MID)],
        [(x + 5, MID), (x + 5, BASE)],
        bez((x + 5, MID + 8), (x + 9, MID - 1), (x + 15, MID)),
        bez((x + 15, MID), (x + 19, MID + 1), (x + 19, MID + 8)),
        [(x + 19, MID + 7), (x + 19, BASE - 4)],
        bez((x + 19, BASE - 5), (x + 19.5, BASE), (x + 24, BASE - 2)),
    ], 25


def stroke(cover, pts):
    """Drag the slanted nib along the points on the fine grid."""
    pts = np.array(pts, float)
    half = NIB / 2 * np.array([np.cos(SLANT), -np.sin(SLANT)])
    thick = 1.15
    yy, xx = np.mgrid[0 : H * S, 0 : W * S] / S
    seg = np.hypot(*np.diff(pts, axis=0).T)
    n = max(2, int(seg.sum() * 3))
    d = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, d[-1], n)
    for px, py in zip(np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])):
        x0, x1 = int((px - 6) * S), int((px + 6) * S)
        y0, y1 = int((py - 6) * S), int((py + 6) * S)
        x0, y0 = max(0, x0), max(0, y0)
        gx, gy = xx[y0:y1, x0:x1] - px, yy[y0:y1, x0:x1] - py
        u = np.clip((gx * half[0] + gy * half[1]) / (half @ half), -1, 1)
        cover[y0:y1, x0:x1] |= np.hypot(gx - u * half[0], gy - u * half[1]) < thick


def grow(m, steps=1, corners=False):
    for _ in range(steps):
        g = m.copy()
        g[1:] |= m[:-1]
        g[:-1] |= m[1:]
        g[:, 1:] |= m[:, :-1]
        g[:, :-1] |= m[:, 1:]
        if corners:
            g[1:, 1:] |= m[:-1, :-1]
            g[:-1, :-1] |= m[1:, 1:]
            g[1:, :-1] |= m[:-1, 1:]
            g[:-1, 1:] |= m[1:, :-1]
        m = g
    return m


def word():
    letters = [big_e, ell, dee, small_e, arr, gee, ell, small_e, enn]
    gaps = [0, 1, 0, 0, -1, 0, 1, 0, 0]
    total = sum(f(0)[1] for f in letters) + sum(gaps)
    x = (W - total) / 2
    masks = []
    for f, g in zip(letters, gaps):
        x += g
        strokes, adv = f(round(x))
        cover = np.zeros((H * S, W * S), bool)
        for s in strokes:
            stroke(cover, s)
        masks.append(cover.reshape(H, S, W, S).mean((1, 3)) > 0.5)
        x += adv
    return masks


def knot(x0, count, y):
    """A two strand plait of count crossings, over and under by turns, ends closed."""
    gold = np.zeros((H, W), bool)
    gap = np.zeros((H, W), bool)
    span = 9
    for k in range(count):
        for strand in range(2):
            under = strand == k % 2
            for i in range(-1, span + 1):
                t = np.clip(i / (span - 1), 0, 1)
                lift = 3 * np.cos(np.pi * t) * (1 if strand else -1)
                x, yy = x0 + k * span + i, int(round(y + lift))
                if not 0 <= i < span:
                    continue
                if under and abs(i - (span - 1) / 2) < 1.6:
                    gap[yy : yy + 2, x] = True
                else:
                    gold[yy : yy + 2, x] = True
    for x, side in ((x0 - 1, -1), (x0 + count * span, 1)):
        gold[y - 2 : y + 4, x] = True
        gold[y - 1 : y + 3, x + side] = True
        gold[y : y + 2, x + 2 * side] = True
    return gold, gap & ~gold


def main():
    img = np.zeros((H, W, 4), np.uint8)
    masks = word()
    ink = np.logical_or.reduce(masks)
    kn = np.zeros((H, W), bool)
    for x0, count in ((25, 9), (146, 6)):
        kn |= knot(x0, count, 54)[0]
    kn &= ~grow(ink, 3, True)
    both = ink | kn
    line = grow(both, 1, True)
    drop = np.zeros_like(line)
    drop[2:] = line[:-2]
    drop = (drop | np.roll(line, 1, 0)) & ~line
    img[drop] = (*DARK, 255)
    img[line] = (*DARK, 255)
    # Gold: light from the upper right, as in the picture.
    for y in range(H):
        t = (y - TOP) / (BASE + 6 - TOP)
        step = 3 if t < 0.42 else 2 if t < 0.8 else 1
        img[y, both[y]] = (*GOLD[step], 255)
    up = both & ~np.roll(both, 1, 0)
    right = both & ~np.roll(both, -1, 1)
    down = both & ~np.roll(both, -1, 0)
    left = both & ~np.roll(both, 1, 1)
    img[left & ~up] = (*GOLD[1], 255)
    img[down] = (*GOLD[0], 255)
    img[(up | right) & ~down] = (*GOLD[4], 255)
    img[kn & up] = (*GOLD[3], 255)
    img[kn & ~up] = (*GOLD[1], 255)
    # Where a letter meets the next, keep a dark seam.
    for a, b in zip(masks, masks[1:]):
        img[a & grow(b)] = (*DARK, 255)
    Image.fromarray(img).save(OUT / "title-name.png", optimize=True)
    (OUT / "title-name.json").write_text(
        '{ "cell": [220, 64], "names": ["title-name"] }\n'
    )
    print(json.dumps({"box": Image.fromarray(img).getbbox()}))


if __name__ == "__main__":
    raise SystemExit(
        "title-name.py: frozen since the shape pass of note 148. The PNG is the source;"
        " it refuses to overwrite."
    )
    main()
