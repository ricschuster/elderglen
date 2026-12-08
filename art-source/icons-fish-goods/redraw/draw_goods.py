"""IR5: the fish sheet goods and shellfish icons redrawn by the icon drawing rules (note 115) from
the specs in `maps_goods.py`. A spec is one of:

- a fish kit spec (`art-source/icons-fish/redraw/fishkit.py`): frostfin, lamp minnow, midnight gar;
- a shape spec: `parts` drawn back to front, each a shape lit from the top left in four bands of
  its own ramp, outlined in its own darkest step; then `lines` (thin pixel lines), `px` (single
  pixel touches) and `glints`.

Shapes (pixel units on the 16 by 16 icon, x right, y down):

- `("ell", cx, cy, rx, ry, angle)`: an ellipse turned by `angle` degrees;
- `("tube", [(x, y, r), ...])`: a round tube along a polyline, its radius blended along it;
- `("poly", [(x, y), ...])`: a polygon, lit as the ellipse of its bounding box.

A part is a dict: `shape`, `ramp` (ramp name, outline, shadow, mid, light, shine steps), and
optionally `clip` (x0, y0, x1, y1), `rings` and `spiral` (cx, cy, period, width, step: dark
growth rings round a point, or a spiral line, no lighter than `step`; a ring step given as
(ramp, step) paints a band of another ramp), `seam` (False: no dark line where it meets a part behind),
`bands` (three thresholds), `outline` (False: no outline), `cut` (True: the shape clears what
is under it, then the edges round it are outlined; a pincer slit), `ribs` (cx, cy, period, amp:
concentric ribs that tilt the surface so each catches the light).

A spec with `map` and `legend` is a hand-placed role map (`iconmap.build`), for the IR5b creatures.

Writes art-source/icons-fish-goods/icon-<key>.png only with --write.

    python3 art-source/icons-fish-goods/redraw/draw_goods.py [--write] [--only=a,b]
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-materials", "redraw"))
sys.path.insert(0, HERE)
import fishkit  # noqa: E402
from iconmap import REVIEW, SLOT, px, rgba  # noqa: E402

OUT = os.path.dirname(HERE)
N, SS = 16, 4
LIGHT = np.array([-0.55, -0.7, 0.45])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
BANDS = (0.8, 0.4, -0.05)  # shine, light, mid; below is shadow


def I(ramp, step):
    return px.INDEX_OF[(ramp, step)]


def _grid():
    s = (np.arange(N * SS) + 0.5) / SS
    return np.meshgrid(s, s)


XX, YY = _grid()


def _shape(sh):
    """Coverage mask (supersampled) and a surface normal per sample."""
    kind = sh[0]
    if kind == "ell":
        _, cx, cy, rx, ry, ang = sh
        a = math.radians(ang)
        dx, dy = XX - cx, YY - cy
        u = (dx * math.cos(a) + dy * math.sin(a)) / rx
        v = (-dx * math.sin(a) + dy * math.cos(a)) / ry
        m = u * u + v * v <= 1.0
        # back to screen axes for the normal
        nx = u * math.cos(a) - v * math.sin(a)
        ny = u * math.sin(a) + v * math.cos(a)
        return m, nx, ny
    if kind == "tube":
        pts = sh[1]
        best = np.full(XX.shape, 1e9)
        nx = np.zeros(XX.shape)
        ny = np.zeros(XX.shape)
        for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
            vx, vy = x1 - x0, y1 - y0
            ln2 = vx * vx + vy * vy or 1e-9
            t = np.clip(((XX - x0) * vx + (YY - y0) * vy) / ln2, 0, 1)
            qx, qy = x0 + t * vx, y0 + t * vy
            r = r0 + t * (r1 - r0)
            d = np.hypot(XX - qx, YY - qy) / r
            take = d < best
            best = np.where(take, d, best)
            nx = np.where(take, (XX - qx) / r, nx)
            ny = np.where(take, (YY - qy) / r, ny)
        return best <= 1.0, nx, ny
    if kind == "poly":
        pts = sh[1]
        m = np.zeros(XX.shape, bool)
        n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            c = ((y0 > YY) != (y1 > YY)) & (XX < (x1 - x0) * (YY - y0) / ((y1 - y0) or 1e-9) + x0)
            m ^= c
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        rx, ry = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
        return m, (XX - cx) / rx, (YY - cy) / ry
    raise ValueError(kind)


def _down(a):
    return a.reshape(N, SS, N, SS).mean(axis=(1, 3))


def draw_shapes(spec):
    idx = np.zeros((N, N), np.uint8)
    owner = np.full((N, N), -1, int)
    ramps = []
    for k, p in enumerate(spec["parts"]):
        m, nx, ny = _shape(p["shape"])
        if "clip" in p:
            x0, y0, x1, y1 = p["clip"]
            m = m & (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)
        cov = _down(m.astype(float))
        on = cov >= p.get("thr", 0.45)
        if "ribs" in p:  # concentric ribs round a point: the normal tilts in and out along the radius
            cx, cy, per, amp = p["ribs"]
            r = np.maximum(np.hypot(XX - cx, YY - cy), 1e-6)
            w = amp * np.sin(2 * np.pi * r / per)
            nx, ny = nx + w * (XX - cx) / r, ny + w * (YY - cy) / r
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        lit = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
        lit = _down(np.where(m, lit, 0)) / np.maximum(cov, 1e-6)
        name, o, d, mid, li, sh = p["ramp"]
        b = p.get("bands", BANDS)
        col = np.where(lit > b[0], sh, np.where(lit > b[1], li, np.where(lit > b[2], mid, d)))
        if "flat" in p:
            col = np.full((N, N), p["flat"])
        yy, xx = np.mgrid[0:N, 0:N] + 0.5
        over = {}
        for cx, cy, per, w, step in p.get("rings", ()):
            r = np.hypot(xx - cx, yy - cy)
            if isinstance(step, tuple):  # a band in another ramp
                for y, x in zip(*np.nonzero((r % per) < w)):
                    over[(y, x)] = I(*step)
            else:
                col = np.where((r % per) < w, np.minimum(col, step), col)
        for cx, cy, per, w, step in p.get("spiral", ()):
            r = np.hypot(xx - cx, yy - cy)
            th = (np.arctan2(yy - cy, xx - cx) / (2 * np.pi)) % 1.0
            col = np.where(((r - per * th) % per) < w, np.minimum(col, step), col)
        if p.get("cut"):  # carve a gap (a pincer slit) out of the parts drawn so far
            idx[on] = 0
            owner[on] = -1
            ramps.append(p)
            continue
        for y, x in zip(*np.nonzero(on)):
            idx[y, x] = over.get((y, x), I(name, int(col[y, x])))
            owner[y, x] = k
        ramps.append(p)
    # outlines: the silhouette edge of every part, and a seam where a part meets one behind it
    edge = idx.copy()
    for y in range(N):
        for x in range(N):
            k = owner[y, x]
            if k < 0:
                continue
            p = spec["parts"][k]
            if p.get("outline", True) is False:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                out = not (0 <= xx < N and 0 <= yy < N) or owner[yy, xx] < 0
                seam = not out and owner[yy, xx] < k and p.get("seam", True) and spec["parts"][owner[yy, xx]].get("under", True)
                if out or seam:
                    edge[y, x] = I(p["ramp"][0], p["ramp"][1])
                    break
    idx = edge
    for pts, c in spec.get("lines", ()):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                if 0 <= x < N and 0 <= y < N:
                    idx[y, x] = I(*c)
    return idx


def touch(a, spec):
    for x, y, c in spec.get("px", ()):
        a[y, x] = 0 if c is None else I(*c)
    if spec.get("glints"):
        fishkit.sparkles(a, spec["glints"], spec.get("glintcol", ("gold", 4)))
    return a


def draw_map(spec):
    """A hand-placed role map (iconmap): 16 strings of 16 characters, `legend` gives each role."""
    from iconmap import build as build_map
    return build_map(spec["map"], spec["legend"])


def draw(spec):
    if "map" in spec:
        return touch(draw_map(spec), spec)
    a = fishkit.draw(spec) if "body" in spec or "rows" in spec else draw_shapes(spec)
    return touch(a, spec)


def build(names=None):
    from maps_goods import ICONS
    return {n: draw(s) for n, s in ICONS.items() if not names or n in names}


if __name__ == "__main__":
    from PIL import Image

    only = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")), "")
    built = build(set(filter(None, only.split(","))))
    if "--write" in sys.argv:
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, f"icon-{n}.png"))
        print("wrote", len(built))
    os.makedirs(REVIEW, exist_ok=True)
    per, W = 9, 54
    names = list(built)
    rows = (len(names) + per - 1) // per
    im = Image.new("RGBA", (per * W + 6, rows * (W + 22) + 6), SLOT)
    for k, n in enumerate(names):
        x, y = 6 + (k % per) * W, 6 + (k // per) * (W + 22)
        g = rgba(built[n])
        im.alpha_composite(g.resize((48, 48), Image.NEAREST), (x, y))
        im.alpha_composite(g, (x + 16, y + W))
    im.save(os.path.join(REVIEW, "ir5-fishgoods-new-3x.png"))
