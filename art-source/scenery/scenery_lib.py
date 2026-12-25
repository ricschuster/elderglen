"""Shared drawing parts for the wild areas' scenery seeds (note 147, package A3a).

Everything draws palette indices on the shared palette. The methods are the approved trees':
crowns are clumps with lobed stamps read as steps relative to the clump (oak-grown-seed.py),
wood is a chain of round sections lit from the upper left, stone is a few flat planes with
drawn cracks (boulder-big), snow lies on the top edges under a kept outline (stump-winter).
Moss is on `leaf` in spring and summer, as on the approved rocks, and on the olive `moss` ramp
in the fall and winter pictures, where `leaf` turns red and grey (`mossy`); the tufts at a foot
are on `lawn`, so they turn with the ground and become snow banks in winter.
"""
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.path.insert(0, os.path.join(HERE, "..", "objects"))
import px  # noqa: E402

I = px.INDEX_OF
TOP = {}
for (_r, _k) in I:
    TOP[_r] = max(TOP.get(_r, 0), _k)


def c(ramp, s):
    return I[(ramp, int(min(TOP[ramp], max(0, s))))]


def h2(x, y, salt=0):
    n = (x * 374761393 + y * 668265263 + salt * 2246822519) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536


def noise(w, h, cell, salt):
    gw, gh = w // cell + 2, h // cell + 2
    g = np.array([[h2(i, j, salt) for i in range(gw)] for j in range(gh)])
    ys, xs = np.mgrid[0:h, 0:w] / cell
    x0, y0 = xs.astype(int), ys.astype(int)
    fx, fy = xs - x0, ys - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def new(w, h):
    return np.zeros((h, w), np.uint8)


def over(under, top, x=0, y=0):
    """Paste `top` on `under` in place, index 0 skipped, clipped."""
    H, W = under.shape
    for j in range(top.shape[0]):
        for i in range(top.shape[1]):
            if top[j, i] and 0 <= y + j < H and 0 <= x + i < W:
                under[y + j, x + i] = top[j, i]
    return under


def grid(text, legend):
    """A picture from rows of characters; `.` is empty."""
    rows = [r for r in text.strip("\n").split("\n")]
    w = max(len(r) for r in rows)
    out = new(w, len(rows))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch not in ". ":
                out[y, x] = c(*legend[ch])
    return out


def edge_of(mask):
    p = np.pad(mask, 1)
    return mask & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])


def outline(pic, skip=()):
    """Edge pixels to their ramp's step 0 (ramps in `skip` keep their tone)."""
    skip = {px.NAMES.index(f"{r} 0") for r in skip}
    for y, x in zip(*np.nonzero(edge_of(pic > 0))):
        z = I[(px.RAMP_OF[pic[y, x]], 0)]
        if z not in skip:
            pic[y, x] = z
    return pic


def wrap_outline(pic, colour, sides="lrbt"):
    """Add an outline around the picture, outside it, on the given sides."""
    m = pic > 0
    out = np.zeros_like(m)
    if "t" in sides:
        out[:-1] |= m[1:]
    if "b" in sides:
        out[1:] |= m[:-1]
    if "l" in sides:
        out[:, :-1] |= m[:, 1:]
    if "r" in sides:
        out[:, 1:] |= m[:, :-1]
    pic[out & ~m] = colour
    return pic


# ---------------------------------------------------------------- crowns
STAMPS = {
    "d": ["-445-445-", "455324543", "453313432", "343323322", "-3332322-", "--2222---"],
    "e": ["--44---", "-4543--", "4532445", "4421332", "-33322-", "--222--"],
    "f": ["-44-", "4532", "3322", "-22-"],
}
REL = {n: [[int(ch) - 3 if ch != "-" else None for ch in r] for r in rows]
       for n, rows in STAMPS.items()}
L3 = np.array([-0.5, -0.72, 0.48])
L3 = L3 / np.linalg.norm(L3)


def crown(w, h, clumps, seed, holes=(), ramp="leaf", kinds="ddeef", base=2.4, fall=1.3,
          floor=None, lo=1, hi=6):
    """Clumps (cx, cy, rx, ry) back to front, each a lit dome with a lumpy rim and a shade
    pocket under it, with the lobed stamps over them. Returns the picture and its mask."""
    rng = random.Random(seed)
    yy, xx = np.mgrid[0:h, 0:w]
    n1, n2 = noise(w, h, 4, seed), noise(w, h, 3, seed + 1)
    top = min(k[1] - k[3] for k in clumps)
    bot = max(k[1] + k[3] for k in clumps)
    zone, owner = np.full((h, w), -9.0), np.full((h, w), -1)
    for k, (cx, cy, rx, ry) in enumerate(clumps):
        u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
        d2 = u * u + v * v
        inside = d2 < 1 + 0.18 * (n2 - 0.5)
        n = max(4, int((rx + ry) / 3))
        for j in range(n):
            ang = np.pi * (1.05 + 0.9 * j / (n - 1)) + rng.uniform(-0.18, 0.18)
            bx, by = cx + rx * 0.85 * np.cos(ang), cy + ry * 0.85 * np.sin(ang)
            br = rng.uniform(0.27, 0.42) * min(rx, ry, 9)
            inside |= np.hypot(xx + 0.5 - bx, yy + 0.5 - by) < br
        z = np.sqrt(np.clip(1 - d2, 0, 1))
        lam = (u * L3[0] + v * L3[1] + z * L3[2]) / 1.15
        s = base + 3.6 * lam - fall * (yy - top) / (bot - top)
        zone, owner = np.where(inside, s, zone), np.where(inside, k, owner)
    m = owner >= 0
    if floor is not None:
        m &= yy <= floor
    for hx, hy, rx, ry in holes:
        m &= ((xx + 0.5 - hx) / rx) ** 2 + ((yy + 0.5 - hy) / ry) ** 2 > 1 + 0.3 * (n1 - 0.5)
    for k in range(len(clumps)):
        front = owner == k
        for dy in range(1, 4):
            for dx in range(3):
                sh = np.zeros_like(front)
                sh[dy:, dx:] = front[:-dy, :w - dx]
                zone = np.where(sh & (owner < k) & m, np.minimum(zone, 1.2 if dy < 3 else 2.0),
                                zone)
    off = np.zeros((h, w), int)
    for row, y in enumerate(range(h - 2, -6, -4)):
        for x in range(-3 + (row % 2) * 3, w, 6):
            jx, jy = rng.randint(-2, 2), rng.randint(-1, 1)
            for dy, r in enumerate(REL[rng.choice(kinds)]):
                for dx, o in enumerate(r):
                    if o is not None and 0 <= x + jx + dx < w and 0 <= y + jy + dy < h:
                        off[y + jy + dy, x + jx + dx] = o
    out = new(w, h)
    for y, x in zip(*np.nonzero(m)):
        b = int(round(min(6.0, max(1.0, zone[y, x] + 0.7 * (n2[y, x] - 0.5)))))
        o = min(off[y, x], 0) if b <= 1 else off[y, x]
        out[y, x] = c(ramp, max(lo, min(hi, b + o)))
    return out, m


# ---------------------------------------------------------------- wood
def curve(pts, n=90):
    """A smooth line through 2, 3 (quadratic control) or 4 (cubic) points."""
    p = [np.array(q, float) for q in pts]
    t = np.linspace(0, 1, n)[:, None]
    if len(p) == 2:
        p = [p[0], (p[0] + p[1]) / 2, p[1]]
    if len(p) == 3:
        q = (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * p[1] + t ** 2 * p[2]
    else:
        q = ((1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2]
             + t ** 3 * p[3])
    tan = np.gradient(q, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    return q, tan, t[:, 0]


def wood(w, h, parts, seed, ramp="bark", fiss=3.0, lo=1, hi=5, mid=2.5):
    """Round tapering limbs (points, r0, r1[, flare]) drawn in order, later ones in front.
    Returns the picture, the part of every pixel (-1 none) and its place across (-1 to 1)."""
    yy, xx = np.mgrid[0:h, 0:w]
    n1, n3 = noise(w, h, 4, seed), noise(w, h, 7, seed + 2)
    out, part, side = new(w, h), np.full((h, w), -1), np.zeros((h, w))
    for k, spec in enumerate(parts):
        pts, r0, r1 = spec[:3]
        flare = spec[3] if len(spec) > 3 else 0
        q, tan, t = curve(pts)
        length = np.hypot(*np.diff(q, axis=0).T).sum()
        best, cr, al = np.full((h, w), 1e9), np.zeros((h, w)), np.zeros((h, w))
        nx, ny = np.zeros((h, w)), np.zeros((h, w))
        for j in range(len(q)):
            r = r0 + (r1 - r0) * t[j] + flare * max(0, 1 - t[j] * 4) ** 2
            dx, dy = xx + 0.5 - q[j, 0], yy + 0.5 - q[j, 1]
            d = np.hypot(dx, dy) / r
            hit = (d < 1) & (d < best)
            cross = dx * -tan[j, 1] + dy * tan[j, 0]
            best = np.where(hit, d, best)
            cr = np.where(hit, cross / r, cr)
            al = np.where(hit, t[j] * length, al)
            nx = np.where(hit, -tan[j, 1] * np.sign(cross + 1e-6), nx)
            ny = np.where(hit, tan[j, 0] * np.sign(cross + 1e-6), ny)
        m = best < 1
        a = np.abs(cr)
        lam = (nx * -0.62 + ny * -0.78) * a + 0.55 * np.sqrt(np.clip(1 - a * a, 0, 1))
        v = mid + 2.3 * lam
        f = np.sin(cr * fiss * np.pi / 2 + 2.0 * n3 + 0.5 * n1 * al / 7 + k)
        v = np.where(f > 0.8, v - 1.4, v)
        v = np.clip(np.round(v + 0.5 * (n1 - 0.5)), lo, hi).astype(int)
        for y, x in zip(*np.nonzero(m)):
            out[y, x] = c(ramp, v[y, x])
        part[m], side[m] = k, cr[m]
    return out, part, side


def mossy(kind, s):
    """Moss tone s (1 shade to 5 light) for a picture of that kind: green, fall or winter."""
    return c("leaf", s) if kind == "green" else c("moss", s - 1)


def moss_top(pic, depth, seed, where=None, kind="green", lit=4):
    """A moss cap on the upward edges: `depth` px deep at most, a ragged lower edge, lit on
    top, dark where it hangs over. `where(x, y)` limits it."""
    h, w = pic.shape
    n = noise(w, max(h, 4), 3, seed)
    src = pic > 0
    for x in range(w):
        y = 0
        while y < h:
            if src[y, x] and (y == 0 or not src[y - 1, x]):
                run = 0
                while y + run < h and src[y + run, x]:
                    run += 1
                d = int(round(depth * (0.25 + 1.1 * n[1, x])))
                d = min(d, run - 2)
                d = 0 if d < 2 else d  # no green thread down a steep side
                for k in range(1 if kind == "winter" else 0, d):
                    if where and not where(x, y + k):
                        continue
                    s = lit if k <= max(1, d // 3) else 3 if k < d - 1 else 1
                    if s == lit and h2(x // 2, y + k, seed) > 0.72:
                        s = lit + 1
                    pic[y + k, x] = mossy(kind, s if k else 2)
                y += run
            else:
                y += 1
    return pic


# ---------------------------------------------------------------- stone
def stone(pic, cx, cy, rx, ry, seed, flat=2.6, lift=0.0, tilt=0.0):
    """One boulder: a blunt rounded block of flat planes, lit upper left. Later stones stand
    in front. `flat` above 2 squares the shape."""
    h, w = pic.shape
    yy, xx = np.mgrid[0:h, 0:w]
    u, v = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    u = u + tilt * v
    ang = np.arctan2(v, u)
    ph = h2(seed, 3) * 6.28
    wob = 1 + 0.05 * np.sin(3 * ang + ph) + 0.035 * np.sin(5 * ang + 2 * ph)
    d = (np.abs(u) ** flat + np.abs(v) ** flat) ** (1 / flat) / wob
    m = d < 1
    # Planes: the top, the lit front left, the front, the shaded right and the foot.
    split = 0.16 * np.sin(4 * u + ph) + 0.10 * np.sin(9 * v + ph)
    t = np.full((h, w), 3)
    t[(v < -0.35 + split)] = 4
    t[(u < -0.15 + split) & (v < 0.25)] = 4
    t[(u > 0.42 + split)] = 2
    t[(v > 0.42 + 0.5 * split) & (u > -0.55)] = 2
    t[(u > 0.70 + split) & (v > -0.2)] = 1
    t[(v > 0.74 + 0.3 * split)] = 1
    t[(u > 0.42 + split) & (v < -0.5)] = 3
    t = np.clip(t + lift, 1, 4).astype(int)
    lookup = np.array([c("stone", k) for k in range(5)], np.uint8)
    # a dark seam where this stone stands before another
    ring = np.zeros_like(m)
    ring[1:] |= m[:-1]
    ring[:-1] |= m[1:]
    ring[:, 1:] |= m[:, :-1]
    ring[:, :-1] |= m[:, 1:]
    pic[ring & ~m & (pic > 0)] = c("stone", 0)
    pic[m] = lookup[t[m]]
    return pic


def crack(pic, pts):
    """A crack: dark line with a lit lower right lip, only on stone."""
    ramp = {c("stone", k) for k in range(1, 5)}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
            if pic[y, x] in ramp:
                pic[y, x] = c("stone", 1)
                if y + 1 < pic.shape[0] and pic[y + 1, x] in ramp and pic[y + 1, x] != c("stone", 1):
                    pic[y + 1, x] = c("stone", 4)
    return pic


# ---------------------------------------------------------------- blades and tufts
def blade(pic, x, y, dx, height, ramp, tones, width=1, bend=1.8):
    """One grass or reed blade from its foot (x, y) up, bending to dx at the tip. `tones`
    run foot to tip."""
    h, w = pic.shape
    for k in range(height):
        t = k / max(1, height - 1)
        px_ = x + dx * t ** bend
        s = tones[min(len(tones) - 1, int(t * len(tones)))]
        for i in range(width if t < 0.6 else 1):
            xi, yi = int(round(px_)) + i, y - k
            if 0 <= xi < w and 0 <= yi < h:
                pic[yi, xi] = c(ramp, s - (1 if i and s else 0))
    return pic


def tufts(pic, spans, seed, ramp="lawn", tall=5):
    """Grass at the foot, in front of the piece: loose blades in small bunches on the bottom
    rows over (x0, x1) spans, in the ground's own tones, so the foot has no hard line."""
    h, w = pic.shape
    rng = random.Random(seed)
    for x0, x1 in spans:
        x = x0
        while x <= x1:
            n = rng.choice((2, 3, 3, 4))
            y = h - 1 - rng.choice((0, 0, 1))
            hi = max(2, int(round(tall * rng.uniform(0.6, 1.1))))
            for k in range(n):
                lean = -1 if k == 0 else 1 if k == n - 1 else 0
                tone = [2, 2, 3, 4] if (k + n) % 2 else [2, 3, 3, 4]
                blade(pic, x + k, y, lean, hi - abs(2 * k - n + 1) // 2, ramp, tone)
            x += n + rng.choice((0, 1, 2))
    return pic


def snow(pic, depth, seed, where=None, least=3, keep=()):
    """Snow on every upward edge at least `least` px thick below it: the outline stays, white
    under it with a soft blue lower edge. Steep edges carry less."""
    h, w = pic.shape
    src = pic > 0
    n = noise(w, 8, 3, seed)[2]
    tops = np.full(w, -1)
    keep = {px.NAMES.index(f"{r} 0") for r in keep}
    out = pic.copy()
    for x in range(w):
        y = 0
        while y < h:
            if src[y, x] and (y == 0 or not src[y - 1, x]):
                run = 0
                while y + run < h and src[y + run, x]:
                    run += 1
                steep = 0
                for i in (-2, 2):
                    if 0 <= x + i < w:
                        col = np.nonzero(src[max(0, y - 6):y + 9, x + i])[0]
                        steep = max(steep, abs((col[0] + max(0, y - 6) - y)) if len(col) else 9)
                d = int(round(depth * (0.6 + 0.7 * n[x]) - max(0, steep - 2) * 0.6))
                d = min(d, run - 2)
                if run >= least and d > 0 and not (where and not where(x, y)):
                    for k in range(1, d + 1):
                        out[y + k, x] = c("lawn", 7)
                    if d > 1:
                        out[y + d, x] = c("lawn", 1)
                    if pic[y, x] and I[(px.RAMP_OF[pic[y, x]], 0)] in keep:
                        out[y, x] = c("lawn", 7)
                y += run
            else:
                y += 1
        tops[x] = 0
    return out


def remap(pic, table):
    """Move ramps: {"meadow": ("thatch", 1)} puts meadow k on thatch k + 1; a list gives the
    step for each step."""
    out = pic.copy()
    for ramp, to in table.items():
        for k in range(TOP[ramp] + 1):
            s = to[1][k] if isinstance(to[1], (list, tuple)) else k + to[1]
            out[pic == c(ramp, k)] = c(to[0], s)
    return out


def foot(pic):
    """Slide the picture down so that its lowest pixel stands on the bottom row."""
    rows = np.nonzero(pic.any(axis=1))[0]
    gap = pic.shape[0] - 1 - rows[-1]
    return np.vstack([pic[pic.shape[0] - gap:] * 0, pic[:pic.shape[0] - gap]]) if gap else pic


# ---------------------------------------------------------------- leaves on a rib, bare bushes
def ribbon(pic, pts, width, ramp, tones, saw=0, shape=(4, 0.7, 0.15), dark=None):
    """A leaf or fern frond along a curve: its upper half lit, its lower half in shade, the rib
    between. `tones` is (shade, lit, rib); `saw` is the leaflets' spacing (0 a smooth leaf);
    `shape` the swell at the foot and the taper to the tip. `dark` rims what lies behind it."""
    h, w = pic.shape
    q, tan, t = curve(pts, 120)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    lay = new(w, h)
    for y in range(h):
        for x in range(w):
            dx, dy = x + 0.5 - q[:, 0], y + 0.5 - q[:, 1]
            d = np.hypot(dx, dy)
            i = int(np.argmin(d))
            if d[i] > width + 1 or (i in (0, 119) and d[i] > 0.8):
                continue
            f = t[i]
            half = width * min(1, f * shape[0] + shape[2]) * (1 - f) ** shape[1]
            cross = dx[i] * -tan[i, 1] + dy[i] * tan[i, 0]
            up = (-tan[i, 1] * cross) * 0.4 + (tan[i, 0] * cross) < 0  # towards the light
            tone = tones[1] if up else tones[0]
            if saw:
                ph = (s[i] - 0.7 * d[i]) % saw
                if ph > saw * 0.62:
                    half *= 0.35
                    if d[i] > 1:
                        tone -= 1
            if d[i] <= max(0.62, half):
                rib = d[i] < 0.6 and 0.3 < f < 0.9
                lay[y, x] = c(ramp, tones[2] if rib else tone if f > 0.22 else tones[0])
    if dark:
        m = lay > 0
        rim = np.zeros_like(m)
        rim[1:] |= m[:-1]
        rim[:, 1:] |= m[:, :-1]
        rim[:, :-1] |= m[:, 1:]
        pic[rim & ~m & (pic > 0)] = c(*dark)
    return over(pic, lay)


def frond(pic, p, up, down, tones, ramp="leaf"):
    """A fern frond as a comb: a rib, short lit leaflets on its back, longer ones hanging
    under it, one pixel of shade between them. `tones`: gap, hanging, back, rib."""
    h, w = pic.shape
    q, tan, _ = curve(p, 200)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    n = int(s[-1])
    lay = new(w, h)

    def put(x, y, t):
        if 0 <= x < w and 0 <= y < h:
            lay[y, x] = c(ramp, t)
    ends = []
    for k in range(n + 1):
        i = int(np.argmin(np.abs(s - k)))
        x, y = int(round(q[i, 0])), int(round(q[i, 1]))
        f = k / n
        wide = min(1, f * 3 + 0.1) * (1 - f) ** 0.6
        ends.append((x, y, tan[i, 0], tan[i, 1], wide, k))
    for x, y, dx, dy, wide, k in ends:
        flat = abs(dx) > abs(dy)
        out = 1 if dx > 0 else -1
        for ln, side in ((up * wide, -1), (down * wide, 1)):
            ln = int(round(ln if k % 2 == 0 else ln - 1.2))
            for j in range(1, ln + 1):
                if flat:       # leaflets stand on and hang under the rib, tips forward
                    put(x + (out if j > 1 else 0), y + side * j, tones[2 if side < 0 else 1] if k % 2 == 0 else tones[0])
                else:          # a rising rib: leaflets to the left and right
                    put(x + side * j, y - (1 if j > 1 else 0),
                        tones[2 if side < 0 else 1] if k % 2 == 0 else tones[0])
    for x, y, *_, k in ends:
        put(x, y, tones[3] if k > n * 0.25 else tones[0])
    return over(pic, lay)


def bare(w, h, crown_mask, seed, n=9):
    """The bush in winter: stems fanning out of one foot to the leafy outline, side twigs, small
    loads of snow in the forks and on the tips, snow at the foot."""
    rng = random.Random(seed)
    pic = new(w, h)
    ys, xs = np.nonzero(crown_mask)
    cx = w / 2
    top = {x: ys[xs == x].min() for x in set(xs)}
    x0, x1 = xs.min() + 1, xs.max() - 1
    loads = []
    order = sorted(range(n), key=lambda k: -abs(k - (n - 1) / 2) % 3)
    for k in order:
        f = k / (n - 1)
        tx = x0 + (x1 - x0) * f + rng.uniform(-1, 1)
        ty = top[int(min(xs.max(), max(xs.min(), round(tx))))] + 1 + rng.uniform(0, 2)
        fx = cx + (f - 0.5) * w * 0.42
        ctl = (fx + (tx - fx) * 0.35, h * 0.42 + abs(f - 0.5) * h * 0.3)
        q, tan, t = curve(((fx, h - 2), ctl, (tx, ty)), 80)
        front = k % 2
        for i, (x, y) in enumerate(q):
            xi, yi = int(x), int(y)
            if 0 <= xi < w and 0 <= yi < h:
                pic[yi, xi] = c("paint", 3 if front and t[i] < 0.75 else 2)
                if t[i] < 0.3 and xi + 1 < w and k % 3 == 1:
                    pic[yi, xi + 1] = c("paint", 1)
        for i in (34, 46, 58, 68):
            side = 1 if (i // 11 + k) % 2 else -1
            a = np.arctan2(tan[i, 1], tan[i, 0]) + side * rng.uniform(0.5, 0.8)
            ln = rng.uniform(3, 5.5) * min(1, h / 26)
            for j in range(int(ln * 2)):
                x, y = q[i] + np.array([np.cos(a), np.sin(a)]) * j / 2
                xi, yi = int(x), int(y)
                if 0 <= xi < w and 1 <= yi < h and crown_mask[yi, xi] and pic[yi, xi] == 0:
                    pic[yi, xi] = c("paint", 2)
            if rng.random() < 0.26:
                loads.append(q[i])
        loads.append(q[-1]) if rng.random() < 0.5 else None
    for x, y in loads:
        xi, yi = int(x), int(y)
        r = rng.choice((1, 1, 2))
        for dx in range(-r, r + 1):
            for dy, s in ((0, 0), (-1, 7)) if abs(dx) == r else ((0, 7), (-1, 7)):
                if 0 <= xi + dx < w and 0 <= yi + dy < h:
                    pic[yi + dy, xi + dx] = c("lawn", s)
    tufts(pic, [(int(cx - w * 0.3), int(cx + w * 0.3))], seed, tall=4)
    return foot(pic)


def save(name, pic):
    """Write a trial picture. The PNGs beside this file had a hand shape pass and are the source,
    so a seed never writes there."""
    if len(sys.argv) < 2 or os.path.abspath(sys.argv[1]) == HERE:
        raise SystemExit("frozen: give an output folder other than art-source/scenery/")
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    px.write_indexed(pic.astype(np.uint8), os.path.join(out, name + ".png"))
