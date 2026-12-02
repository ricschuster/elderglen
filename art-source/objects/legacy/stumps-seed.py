# Stumps seed (note 119 step 10, item 7): the structure pass of the three wood clutter
# pictures, as Stardew's three kinds. `stump-felled` (16 by 14) is the 1 tile stump a
# felled tree leaves: a short cut trunk with ringed top, a splinter left standing at the
# back and two root flares. `stump-large` (32 by 28) is the large solid stump on a 2 by 2
# block: a wide trunk with a broad ringed top, a crack, bark grooves, four roots spreading
# over the ground and a patch of moss. `log-hollow` (32 by 24) is the hollow log on a 2 by 2
# block: a fallen trunk lying across, its open end to the left showing the dark hollow
# inside a ring of cut wood, a broken branch stub and moss on its back. All on `bark` (B),
# moss on `leaf` (L), outlined in step 0 of their ramp. Built from the props seed's
# canvas. Run once:
#   python3 objects/legacy/stumps-seed.py <outdir>
# then `px png <outdir>/<name>.txt objects/<name>.png` for each. The PNGs are the source
# from then on and are not rewritten from here.
import importlib.util
import math
import os
import sys

_spec = importlib.util.spec_from_file_location(
    "props_seed", os.path.join(os.path.dirname(__file__), "props-seed.py"))
_props = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_props)
Canvas = _props.Canvas
band = _props.band


def wobble(x, y):
    """A small stable hash in 0..1 for bark breaks."""
    h = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return (h & 0xFFFF) / 0xFFFF


def trunk(c, cx, y0, y1, half_at, groove=3):
    """An upright cylinder of bark from row y0 to y1, its half width by row."""
    for y in range(y0, y1):
        half = half_at(y)
        for x in range(int(math.floor(cx - half)), int(math.ceil(cx + half))):
            u = (x + 0.5 - cx) / half
            if abs(u) > 1:
                continue
            t = 1 + band(u)
            col = x - cx + (1 if y % 5 == 0 else 0)
            if col % groove == 1 and t > 1 and wobble(x, y) > 0.2:
                t -= 1  # grooves, broken here and there
            c.put(x, y, "B", t)


def top(c, cx, cy, rx, ry, rings, rim=0.78):
    """The cut top: a light ellipse of wood with rings, a dark bark rim at the edge."""
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1:
                continue
            if d > rim:
                t = 3 if (nx < 0 and ny < 0.3) else 2  # the bark lip
            else:
                t = 6 if (nx < -0.1 and ny < -0.1) else 5
                for r in rings:
                    if abs(d - r) < 0.07:
                        t = 4
                if d < 0.1:
                    t = 3
            c.put(x, y, "B", t)


def moss(c, spots):
    for x, y, t in spots:
        if c.get(x, y):
            c.put(x, y, "L", t)


def stump_felled():
    c = Canvas(16, 14)
    cx = 8
    c.ball(2.6, 12.0, 2.6, 1.8, "B", [0.1, 0.5])
    c.ball(13.4, 12.2, 2.6, 1.6, "B", [0.0, 0.4])
    trunk(c, cx, 5, 13, lambda y: 5.2 + (0.6 if y >= 10 else 0) + (0.6 if y >= 12 else 0))
    top(c, cx, 5.0, 5.4, 2.7, [0.45])
    # a splinter left standing at the back right, where the tree tore as it fell
    for x, y, t in [(10, 1, 4), (10, 2, 4), (11, 2, 3), (9, 3, 5), (10, 3, 4), (11, 3, 3),
                    (12, 3, 2)]:
        c.put(x, y, "B", t)
    c.outline()
    moss(c, [(3, 9, 3), (3, 10, 2), (4, 10, 3)])
    return c


def stump_large():
    c = Canvas(32, 28)
    cx = 16
    # roots: two out to the sides, two forward over the ground, in shade under the flare
    c.ball(4.2, 24.2, 4.2, 3.0, "B", [0.1, 0.5], top=3)
    c.ball(27.8, 24.4, 4.2, 2.8, "B", [0.05, 0.45], top=3)
    c.ball(10.2, 25.6, 4.0, 2.4, "B", [0.1, 0.5], top=3)
    c.ball(22.2, 25.8, 3.8, 2.2, "B", [0.05, 0.45], top=3)
    trunk(c, cx, 8, 26,
          lambda y: 11.0 + (0.5 if y >= 18 else 0) + max(0, y - 20) * 0.45)
    top(c, cx, 8.0, 11.4, 5.4, [0.3, 0.55, 0.75])
    # a darker ring in the middle years, so the rings read at 1x
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - cx) / 11.4, (y + 0.5 - 8.0) / 5.4
            if abs(math.sqrt(nx * nx + ny * ny) - 0.42) < 0.06:
                c.put(x, y, "B", 3)
    # a crack from the heart out to the front right, and on down the bark
    for x, y in [(17, 8), (18, 9), (19, 9), (20, 10), (21, 11), (22, 12), (22, 13),
                 (23, 14), (23, 15), (22, 16)]:
        c.put(x, y, "B", 1)
    # notches in the rim, so the top is not a perfect lid
    for x, y in [(8, 3), (9, 3), (24, 4)]:
        c.g[y][x] = None
    c.outline()
    moss(c, [(6, 13, 3), (6, 14, 4), (7, 14, 3), (6, 15, 3), (7, 15, 2), (6, 16, 2),
             (7, 13, 4), (5, 22, 3), (4, 22, 4), (3, 23, 3), (5, 23, 2)])
    return c


def log_hollow():
    c = Canvas(32, 24)
    cy, ry = 13.5, 7.5
    # the body: a cylinder lying across, lit from above, from the open end to the
    # far end's rounded cap
    for y in range(c.h):
        v = (y + 0.5 - cy) / ry
        if abs(v) > 1:
            continue
        if v < -0.82:
            t = 2
        elif v < -0.35:
            t = 4
        elif v < 0.1:
            t = 3
        elif v < 0.6:
            t = 2
        else:
            t = 1
        for x in range(6, 30):
            s = t
            if y % 3 == 1 and s > 1 and wobble(x // 2, y) > 0.3:
                s -= 1  # grain along the log
            c.put(x, y, "B", s)
    c.ball(29.0, cy, 2.6, ry, "B", [0.15, 0.5, 0.85], top=3)
    # the open end: a ring of cut wood round the dark hollow
    for y in range(c.h):
        for x in range(0, 12):
            nx, ny = (x + 0.5 - 6.0) / 5.2, (y + 0.5 - cy) / ry
            d = math.sqrt(nx * nx + ny * ny)
            if d > 1:
                continue
            if d > 0.88:
                t = 3  # bark round the cut
            elif d > 0.62:
                t = 6 if ny < 0 else 5
            else:
                t = 1 if (ny < -0.2 or nx > 0.25) else 0
            c.put(x, y, "B", t)
    # a broken branch stub on its back
    for x, y, t in [(19, 4, 3), (20, 4, 4), (19, 5, 3), (20, 5, 4), (21, 5, 3),
                    (20, 3, 5), (19, 3, 4)]:
        c.put(x, y, "B", t)
    c.outline()
    # a step of bark above the hollow's top so the lip reads, then moss along the back
    moss(c, [(12, 7, 4), (13, 7, 5), (14, 7, 4), (13, 6, 3), (15, 7, 3), (24, 7, 4),
             (25, 7, 3), (25, 6, 4), (26, 7, 4), (27, 7, 3), (12, 8, 3), (25, 8, 3)])
    return c


PIECES = {
    "stump-felled": stump_felled,
    "stump-large": stump_large,
    "log-hollow": log_hollow,
}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, make in PIECES.items():
        with open(os.path.join(out, name + ".txt"), "w") as f:
            f.write(make().text())
        print(f"wrote {name}.txt")


if __name__ == "__main__":
    main()
