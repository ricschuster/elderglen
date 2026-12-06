#!/usr/bin/env python3
"""mill-wheel-v2-seed: the Brimmer sawmill's water wheel along the river (note 126, WH2).

The owner's ruling on WH1 (2026-12-06): the wheel's plane runs north to south, its axle runs
east from the sawmill's east wall, and it is seen at a slant as a tall oval, pressed against
the lower, timber part of the facade. This seed renders a small 3D model (an orthographic
camera, z buffer) into 8 spring and 8 winter frames of 64 by 80, written over the WH1 names
`mill-wheel-N.png` and `mill-wheel-N-winter.png`.

Picture and world: the frame's top left is world (864, 1152); the `mill-wheel` region is
tile (56, 72), 2 by 5, and the anchor is its bottom left corner, picture (32, 79). The
sawmill's timber corner post is picture x 7 to 13 (world 871 to 877), the river starts at
picture x 32 (world 896), the facade's foot row is picture y 64.

The model, in wheel coordinates (t along the axle, east; q across, toward the viewer; p up):
  - a backing plate and a bearing block bolted to the corner post, an iron axle from it to
    the hub (drawn over the wheel's near rim, so the wheel reads as hung on it), a stub out
    of the far face;
  - two rims (t 0 and t T), six spokes on each, a hub with an iron cap;
  - twelve paddle boards spanning both rims.
The camera: screen x = HX + 0.92 t + 0.38 q, screen y = HY - p, nearness = 0.92 q - 0.38 t.
So the 64 px wheel shows as an oval 24 px across with the rims 7 px apart; the far half is
shaded down a step or two; the near half is
the river side (east, right), where the paddles show their edges and the tops and bottoms
show their faces. Eight frames turn the wheel one paddle pitch (30 degrees), a seamless loop;
on the near side the paddles slide down the screen with the current and go into the water at
the foot (row WL), where the splash is; the wake drifts south, one pixel a frame, period 8.

Below the water line the wheel is seen through the river (dithered into water steps).
Winter: the same frames with snow on the plate, the block and the rim's crown, icicles under
the block and the axle; no dirt or leaf ramps (they turn white or brown in winter).

Not polished: the WH2b shape pass follows (docs/agent-workflow.md). After it the PNGs are
the source; set FROZEN = True then and this script refuses to write over them unless --force.

Run from art-source/:
    python3 objects/mill-wheel-v2-seed.py            (writes the 16 PNGs)
    python3 objects/mill-wheel-v2-seed.py --review   (also build/review/wh2-wheel-3x.png, .gif)
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

FROZEN = True  # WH2b has run (mill-wheel-v2-shape-pass.py): the PNGs are the source
FRAMES = 8
W, H = 64, 80
HX, HY = 36.0, 38.0  # the hub (t = 0) on screen
R = 32.0  # paddle tips: a 64 px tall wheel
T = 8.0  # the wheel's width along the axle (rim to rim)
NP = 12  # paddles; one pitch is 30 degrees
WL = 65  # the water line row
RIVER_X = 32  # world 896
T_WALL = -26.0  # the post's east face in t (screen x about 11)
I = px.INDEX_OF
LIGHT = np.array([-0.55, 0.65, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
# local axis -> screen (x, up, near)
AX_T = np.array([0.92, 0.0, -0.38])
AX_Q = np.array([0.38, 0.0, 0.92])
AX_P = np.array([0.0, 1.0, 0.0])


def grid(*ranges):
    """Sample points over a box in local (u, v, w) with the given (lo, hi, step)."""
    axes = [np.arange(lo, hi + 1e-6, st) for lo, hi, st in ranges]
    mesh = np.meshgrid(*axes, indexing="ij")
    return [m.ravel() for m in mesh]


def face_normal(u, v, w, ranges, axes):
    """The normal of the nearest box face for each sample, in screen space."""
    d = []
    for c, (lo, hi, _) in zip((u, v, w), ranges):
        span = max(hi - lo, 1e-6)
        d.append(np.minimum(c - lo, hi - c) / min(span, 3.0))
    d = np.stack(d)
    k = np.argmin(d, 0)
    n = np.zeros((len(u), 3))
    for i, (c, (lo, hi, _)) in enumerate(zip((u, v, w), ranges)):
        sgn = np.where(c - lo < hi - c, -1.0, 1.0)
        sel = k == i
        n[sel] = (axes[i][sel] if axes[i].ndim == 2 else axes[i]) * sgn[sel, None]
    return n


class Buf:
    def __init__(self):
        self.pts = []  # (x, y, near, ramp code, step, part)

    def add(self, t, q, p, ramp, steps, part):
        x = HX + 0.92 * t + 0.38 * q
        y = HY - p
        near = 0.92 * q - 0.38 * t
        if part in ("paddle", "rim", "spoke", "hub"):
            # the far half of the wheel sits in shade, the near half catches the light
            lo, hi = (1, 5) if ramp == "siding" else (0, 4)
            adj = np.where(near > 12, 1, np.where(near < -16, -2, np.where(near < -4, -1, 0)))
            steps = np.clip(steps + adj, lo, hi)
        self.pts.append((x, y, near, np.full(len(t), ramp), steps, np.full(len(t), part)))

    def render(self):
        x = np.concatenate([a[0] for a in self.pts])
        y = np.concatenate([a[1] for a in self.pts])
        near = np.concatenate([a[2] for a in self.pts])
        ramp = np.concatenate([a[3] for a in self.pts])
        step = np.concatenate([a[4] for a in self.pts])
        part = np.concatenate([a[5] for a in self.pts])
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
        xi, yi, near, ramp, step, part = xi[ok], yi[ok], near[ok], ramp[ok], step[ok], part[ok]
        pid = yi * W + xi
        order = np.lexsort((near, pid))
        pid, near, ramp, step, part = pid[order], near[order], ramp[order], step[order], part[order]
        last = np.r_[pid[1:] != pid[:-1], True]
        img = np.zeros(H * W, np.uint8)
        dep = np.full(H * W, -1e9)
        prt = np.full(H * W, "", dtype=object)
        for p_, r_, s_, d_, pt_ in zip(pid[last], ramp[last], step[last], near[last], part[last]):
            img[p_] = I[(r_, int(s_))]
            dep[p_] = d_
            prt[p_] = pt_
        return img.reshape(H, W), dep.reshape(H, W), prt.reshape(H, W)


def shade(n, base, lo, hi, gain=2.0):
    return np.clip(np.round(base + gain * (n @ LIGHT)), lo, hi).astype(int)


def box_part(buf, ranges, axes, to_tqp, ramp, base, lo, hi, part, gain=2.0):
    u, v, w = grid(*ranges)
    n = face_normal(u, v, w, ranges, axes)
    t, q, p = to_tqp(u, v, w)
    buf.add(t, q, p, ramp, shade(n, base, lo, hi, gain), part)


def ident(u, v, w):
    return u, v, w


def fixed_parts(buf):
    axes = [AX_T, AX_Q, AX_P]
    # backing plate on the corner post, then the bearing block on it
    box_part(buf, [(T_WALL - 1.5, T_WALL, 0.25), (-3.5, 3.5, 0.3), (-15, 13, 0.3)], axes, ident,
             "siding", 3, 1, 5, "plate")
    box_part(buf, [(T_WALL, T_WALL + 8, 0.25), (-6, 6, 0.3), (-7, 6, 0.3)], axes, ident,
             "post", 2, 1, 4, "block", 1.6)
    # two iron straps round the block
    for p0 in (-5.5, 3.0):
        box_part(buf, [(T_WALL - 0.2, T_WALL + 8.2, 0.25), (-6.3, 6.3, 0.3), (p0, p0 + 1.5, 0.3)],
                 axes, ident, "stone", 2, 1, 4, "strap", 1.6)
    # the axle: a round iron shaft from the block to past the far rim
    u, a = grid((T_WALL + 8, T + 3.5, 0.25), (0, 2 * math.pi, 0.15))[:2]
    rr = 2.4
    q, p = rr * np.cos(a), rr * np.sin(a)
    n = np.outer(np.cos(a), AX_Q) + np.outer(np.sin(a), AX_P)
    buf.add(u, q, p, "stone", shade(n, 2, 1, 4, 1.6), "axle")


def wheel_parts(buf, phase):
    """phase in degrees; a pixel's angle phi is 0 at the top, 90 at the near (east) side."""
    for i in range(NP):
        phi = math.radians(phase + i * 360.0 / NP)
        er = np.array([math.sin(phi), math.cos(phi)])  # (q, p)
        ef = np.array([math.cos(phi), -math.sin(phi)])
        ax_r = er[0] * AX_Q + er[1] * AX_P
        ax_f = ef[0] * AX_Q + ef[1] * AX_P
        axes = [AX_T, np.tile(ax_r, (1, 1))[0], ax_f]

        def to(u, v, w, er=er, ef=ef):
            return u, v * er[0] + w * ef[0], v * er[1] + w * ef[1]

        box_part(buf, [(-0.3, T + 0.3, 0.25), (22.0, R, 0.25), (-0.7, 0.7, 0.3)], axes, to,
                 "siding", 3, 1, 5, "paddle", 1.8)
    # rims: two rings
    for t0 in (0.0, T - 1.6):
        t, r, a = grid((t0, t0 + 1.6, 0.3), (22.5, 25.5, 0.3), (0, 2 * math.pi, 0.012))
        q, p = r * np.sin(a), r * np.cos(a)
        # normal: outer or inner face radially, else the side face along t
        edge = np.minimum(r - 22.5, 25.5 - r)
        side = np.minimum(t - t0, t0 + 1.6 - t)
        radial = np.where(r > 24.0, 1.0, -1.0)
        nr = np.outer(radial * np.sin(a), AX_Q) + np.outer(radial * np.cos(a), AX_P)
        nt = np.outer(np.where(t - t0 < 0.8, -1.0, 1.0), AX_T)
        n = np.where((edge < side)[:, None], nr, nt)
        buf.add(t, q, p, "post", shade(n, 2, 1, 4, 1.6), "rim")
    # spokes: six a side, between the paddles
    for t0 in (0.0, T - 1.4):
        for j in range(6):
            phi = math.radians(phase + 15.0 + j * 60.0)
            er = np.array([math.sin(phi), math.cos(phi)])
            ef = np.array([math.cos(phi), -math.sin(phi)])
            axes = [AX_T, er[0] * AX_Q + er[1] * AX_P, ef[0] * AX_Q + ef[1] * AX_P]

            def to(u, v, w, er=er, ef=ef):
                return u, v * er[0] + w * ef[0], v * er[1] + w * ef[1]

            box_part(buf, [(t0, t0 + 1.4, 0.25), (4.0, 23.0, 0.3), (-0.8, 0.8, 0.3)], axes, to,
                     "post", 2, 1, 4, "spoke", 1.4)
    # hub: a short drum, an iron cap on the near face
    t, r, a = grid((-1.5, T + 1.5, 0.25), (0, 5.2, 0.3), (0, 2 * math.pi, 0.05))
    q, p = r * np.sin(a), r * np.cos(a)
    cap = (t < -1.2) & (r < 2.8)
    nr = np.outer(np.sin(a), AX_Q) + np.outer(np.cos(a), AX_P)
    n = np.where((r > 4.6)[:, None], nr, np.outer(np.where(t < 4, -1.0, 1.0), AX_T))
    st = shade(n, 3, 1, 4, 1.6)
    buf.add(t[~cap], q[~cap], p[~cap], "post", st[~cap], "hub")
    buf.add(t[cap], q[cap], p[cap], "stone", np.clip(st[cap], 2, 4), "cap")


def depth_lines(img, dep):
    """A dark line on the far side of every depth step, so the near paddles read off the far
    rim and spokes behind them."""
    out = img.copy()
    for y in range(H):
        for x in range(W):
            if not img[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and img[yy, xx] and dep[yy, xx] - dep[y, x] > 6:
                    r = px.RAMP_OF[img[y, x]]
                    out[y, x] = I[("post", 0)] if r != "stone" else I[("stone", 0)]
                    break
    return out


def outline(a):
    add = []
    for y in range(H):
        for x in range(W):
            if a[y, x]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W and 0 <= yy < H and a[yy, xx]:
                    add.append((x, y))
                    break
    for x, y in add:
        a[y, x] = I[("post", 0)]


def put(a, x, y, r, s, over=True):
    if 0 <= x < W and 0 <= y < H and (over or a[y, x] == 0):
        a[y, x] = I[(r, s)]


def submerge(a):
    """Below the water line the wheel is seen through the river."""
    for y in range(WL + 1, H):
        for x in range(W):
            v = a[y, x]
            if not v:
                continue
            s = px.STEP_OF[v]
            deep = min(3, 1 + (y - WL) // 3)
            if px.RAMP_OF[v] == "post" and s == 0:
                a[y, x] = I[("water", 1)]
            elif (x + y) % 2 == 0:
                a[y, x] = I[("water", deep + (1 if s >= 3 else 0))]
            else:
                a[y, x] = I[("siding", 2)] if deep < 3 else I[("water", 2)]


def tip_rows(phase):
    """Screen (x, y, i) of each paddle's near edge tip, t = T."""
    out = []
    for i in range(NP):
        phi = math.radians(phase + i * 360.0 / NP)
        q, p = R * math.sin(phi), R * math.cos(phi)
        out.append((HX + 0.92 * T + 0.38 * q, HY - p, phi))
    return out


def water(a, k, phase):
    rng = np.random.default_rng(1200 + k)
    # the surface line round the wheel: a lit rim where water meets the timber
    for x in range(W):
        if a[WL, x] and rng.random() < 0.75:
            put(a, x, WL, "water", 6)
    # the entry splash on the near side: strongest when a paddle tip is at the water line
    entry = [(x, y) for x, y, phi in tip_rows(phase) if math.sin(phi) > 0 and WL - 6 <= y <= WL + 4]
    power = max([1.0 - abs(y - WL) / 6.0 for _, y in entry] + [0.25])
    for dx in range(-2, 12):
        x = 40 + dx
        for dy, p_, st in ((0, 0.95, 7), (1, 0.75, 6), (2, 0.45, 6), (-1, 0.5 * power, 7)):
            if rng.random() < p_:
                put(a, x, WL + dy, "water", st)
    for _ in range(int(4 + 10 * power)):
        dx = int(rng.integers(0, 14))
        dy = int(rng.integers(1, 3 + int(7 * power)))
        put(a, 40 + dx, WL - dy, "water", 7 if rng.random() < 0.6 else 6, over=(dy < 3))
    # drips on the far side, where the paddles come up out of the water
    for _ in range(4):
        put(a, 29 + int(rng.integers(0, 8)), WL - int(rng.integers(1, 6)), "water", 6, over=False)
    # the wake: foam streaks drifting south one row a frame (period 8, seamless)
    for y in range(WL + 1, H):
        band = (y - k) % 8
        fade = 1.0 - (y - WL) / (H - WL + 4)
        for x in range(30, 58):
            centre = 44 + 0.15 * (y - WL)
            spread = 8 + 0.35 * (y - WL)
            if abs(x - centre) > spread:
                continue
            h = ((x * 37 + band * 11) * 2654435761) % 1000 / 1000.0
            if band in (0, 1) and h < 0.55 * fade:
                put(a, x, y, "water", 7 if band == 0 else 6)
            elif band == 4 and h < 0.25 * fade:
                put(a, x, y, "water", 6)


def winter(a):
    out = a.copy()
    plate_x = round(HX + 0.92 * (T_WALL - 0.75))
    block_x0 = round(HX + 0.92 * T_WALL - 2.3)
    block_x1 = round(HX + 0.92 * (T_WALL + 8) + 2.3)
    # snow on the block's and the plate's tops: the first opaque row in each column, plus a cap
    for x in range(block_x0, block_x1 + 1):
        for y in range(0, H):
            if out[y, x] and px.RAMP_OF[out[y, x]] in ("post", "stone", "siding") and y < HY:
                put(out, x, y, "lawn", 7)
                put(out, x, y - 1, "lawn", 7 if x % 3 else 5, over=False)
                if out[y + 1, x] and px.RAMP_OF[out[y + 1, x]] != "lawn":
                    put(out, x, y + 1, "lawn", 5)
                break
    for x in (plate_x - 1, plate_x, plate_x + 1):
        for y in range(0, H):
            if out[y, x]:
                put(out, x, y - 1, "lawn", 7, over=False)
                break
    # the rim's crown: the top two opaque pixels of each column over the wheel's upper rows
    for x in range(int(HX - 11), int(HX + 21)):
        for y in range(0, 14):
            if out[y, x]:
                put(out, x, y, "lawn", 7)
                if y + 1 < H and out[y + 1, x] and (x % 4):
                    put(out, x, y + 1, "lawn", 5)
                break
    # icicles under the block and the axle
    for x in range(block_x0, int(HX - 8)):
        if x % 2:
            continue
        for y in range(H - 1, 0, -1):
            if out[y, x] and y < WL - 4 and px.RAMP_OF[out[y, x]] in ("post", "stone", "siding"):
                n = 2 + (x * 5) % 4
                for d in range(1, n + 1):
                    if y + d < WL and out[y + d, x] == 0:
                        put(out, x, y + d, "glass", 3 if d == n else 2)
                break
    return out


def build(k):
    phase = k * (360.0 / NP) / FRAMES
    buf = Buf()
    fixed_parts(buf)
    wheel_parts(buf, phase)
    img, dep, _ = buf.render()
    img = depth_lines(img, dep)
    outline(img)
    submerge(img)
    water(img, k, phase)
    return img, winter(img)


def review(sp, wi):
    from PIL import Image
    z = 3
    saw = {v: px.read_indexed(os.path.join(HERE, f)) for v, f in
           (("home", "sawmill.png"), ("home-winter", "sawmill-winter.png"))}
    rows, gif = [], []
    for frames, variant in ((sp, "home"), (wi, "home-winter")):
        pal = px.variant_palette(variant)
        water_c = np.array((*pal[I[("water", 4)]], 255), np.uint8)
        bank = np.array((*pal[I[("grass", 3) if variant == "home" else ("lawn", 5)]], 255), np.uint8)
        back = np.tile(water_c, (H, W, 1))
        back[:, :RIVER_X] = bank
        s = px.to_rgba(saw[variant], pal)[144:208, 192:224]  # world x 864 to 895, y 1152 to 1215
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
        os.path.join(base, "wh2-wheel-3x.png"))
    gif[0].save(os.path.join(base, "wh2-wheel.gif"), save_all=True, append_images=gif[1:],
                duration=143, loop=0)
    print("wrote build/review/wh2-wheel-3x.png and wh2-wheel.gif")


if __name__ == "__main__":
    for k in range(FRAMES):
        for suf in (".png", "-winter.png"):
            p = os.path.join(HERE, f"mill-wheel-{k}{suf}")
            if FROZEN and os.path.exists(p) and "--force" not in sys.argv:
                sys.exit(f"{p} exists; it is the source now (use --force to reseed)")
    sps, wis = [], []
    for k in range(FRAMES):
        sp, wi = build(k)
        sps.append(sp)
        wis.append(wi)
        px.write_indexed(sp, os.path.join(HERE, f"mill-wheel-{k}.png"))
        px.write_indexed(wi, os.path.join(HERE, f"mill-wheel-{k}-winter.png"))
    print("wrote mill-wheel-0..%d and winter, %d by %d" % (FRAMES - 1, W, H))
    if "--review" in sys.argv:
        review(sps, wis)
