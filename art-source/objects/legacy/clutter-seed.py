# Clutter seed (note 119 step 10, item 6): the structure pass of the field clutter's
# variants. Four small stones (`stone-a` to `stone-d`, stone with a little leaf moss), one
# more boulder (`boulder`, the second boulder picture beside `rock`) and four weeds
# (`weed-a` to `weed-d`, on the dark steps of `leaf` so they read on the meadow grass,
# which sits on meadow steps 3 to 5). Built from the props seed's lit ball and simple
# leaf shapes, outlined in step 0 of their own ramp. Run once:
#   python3 objects/legacy/clutter-seed.py <outdir>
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


def moss(c, spots):
    for x, y, t in spots:
        if c.get(x, y):
            c.put(x, y, "L", t)


def stone_a():
    """A plain rounded stone."""
    c = Canvas(11, 8)
    c.ball(5.5, 4.4, 5.3, 3.7, "K", [-0.1, 0.4, 0.8])
    c.outline()
    return c


def stone_b():
    """A flat, wide stone with a lump on its back."""
    c = Canvas(13, 8)
    c.ball(6.5, 5.0, 6.3, 3.0, "K", [-0.1, 0.42, 0.8])
    c.ball(5.0, 3.6, 3.6, 2.8, "K", [0.0, 0.45, 0.82])
    c.outline()
    return c


def stone_c():
    """A taller stone with moss on its crown."""
    c = Canvas(11, 10)
    c.ball(5.5, 5.4, 5.0, 4.6, "K", [-0.05, 0.4, 0.78])
    c.outline()
    moss(c, [(3, 2, 3), (4, 1, 3), (5, 1, 4), (6, 1, 3), (4, 2, 4), (5, 2, 3), (3, 3, 2)])
    return c


def stone_d():
    """A stone with a pebble in front of it."""
    c = Canvas(14, 9)
    c.ball(5.5, 4.8, 5.2, 4.0, "K", [-0.1, 0.4, 0.8])
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - 10.5) / 3.2, (y + 0.5 - 6.4) / 2.4
            if nx * nx + ny * ny <= 1.0:
                c.g[y][x] = None
    c.ball(10.5, 6.4, 3.2, 2.4, "K", [0.0, 0.45, 0.82])
    # the seam where the pebble sits against the stone
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - 10.5) / 3.2, (y + 0.5 - 6.4) / 2.4
            d = nx * nx + ny * ny
            if 0.7 < d <= 1.0 and x < 10 and y < 6 and c.get(x, y):
                c.put(x, y, "K", 1)
    c.outline()
    return c


def boulder():
    """A big boulder: a crown lump, a side lump, a crack and moss."""
    c = Canvas(22, 17)
    c.ball(10, 9.5, 9.6, 7.2, "K", [-0.05, 0.4, 0.78])
    c.ball(16.5, 11.5, 5.2, 5.0, "K", [0.0, 0.45, 0.8])
    c.ball(5.5, 12.5, 4.8, 4.0, "K", [-0.1, 0.4, 0.8])
    for y in range(c.h):
        for x in range(c.w):
            for cx, cy, rx, ry in ((16.5, 11.5, 5.2, 5.0), (5.5, 12.5, 4.8, 4.0)):
                nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
                d = nx * nx + ny * ny
                if 0.8 < d <= 1.15 and y < cy and c.get(x, y) and abs(x + 0.5 - cx) < rx * 0.8:
                    c.put(x, y, "K", 1)
    # a crack down the face
    for x, y in [(9, 6), (9, 7), (10, 8), (10, 9), (9, 10), (9, 11)]:
        c.put(x, y, "K", 1)
    c.outline()
    moss(c, [(5, 3, 3), (6, 3, 4), (7, 2, 4), (8, 2, 4), (9, 2, 3), (10, 2, 3), (6, 4, 3),
             (7, 3, 5), (8, 3, 4), (9, 3, 3), (4, 4, 3), (5, 4, 4), (11, 3, 2), (7, 4, 3),
             (15, 7, 3), (16, 7, 4), (17, 7, 3), (16, 8, 3), (3, 10, 3), (4, 9, 3)])
    return c


def leaf(c, bx, by, angle, length, width, ramp="L", lit=3, body=2, dark=1, rib=None):
    """A pointed leaf from its base at (bx, by) along `angle` (degrees, 0 is right, 90 is
    up): the side facing the top left light on `lit`, the other on `body`, the tip third
    of the shaded side on `dark`, a midrib on `rib` if given."""
    a = math.radians(angle)
    ux, uy = math.cos(a), -math.sin(a)
    vx, vy = -uy, ux  # across, to the leaf's left
    for y in range(c.h):
        for x in range(c.w):
            px_, py_ = x + 0.5 - bx, y + 0.5 - by
            u = px_ * ux + py_ * uy
            v = px_ * vx + py_ * vy
            if u < 0 or u > length:
                continue
            half = width * math.sin(math.pi * min(1.0, u / length * 1.15 + 0.05)) / 2
            if abs(v) > half + 0.15:
                continue
            # which side faces the light: the side whose normal points up and left
            nx, ny = (vx, vy) if v >= 0 else (-vx, -vy)
            facing = nx * -0.6 + ny * -0.8
            step = lit if facing > 0 else body
            if facing <= 0 and u > length * 0.6:
                step = dark
            if rib is not None and abs(v) < 0.5 and u < length * 0.85:
                step = rib
            c.put(x, y, ramp, step)


def weed_a():
    """A dock: a rosette of broad dark leaves lying flat, two standing up."""
    c = Canvas(16, 12)
    for ang, ln, wd in [(170, 7.5, 5.0), (10, 7.5, 5.0), (200, 6, 4.0), (-20, 6, 4.0)]:
        leaf(c, 8, 10, ang, ln, wd, lit=2, body=1, dark=1, rib=3)
    for ang, ln, wd in [(125, 9, 5.2), (60, 9.5, 5.2)]:
        leaf(c, 8, 11, ang, ln, wd, lit=3, body=2, dark=1, rib=4)
    c.outline()
    return c


def weed_b():
    """A thistle: a stiff stem with spiky leaves and a purple bud (cloth)."""
    c = Canvas(13, 16)
    for ang, ln, wd, y in [(170, 6.5, 4.0, 14), (10, 6.5, 4.0, 14), (155, 5.5, 3.6, 11),
                           (25, 5.5, 3.6, 10), (140, 4.5, 3.0, 8)]:
        leaf(c, 6.5, y, ang, ln, wd, lit=3, body=2, dark=1, rib=1)
    for y in range(4, 16):
        c.put(6, y, "L", 2 if y > 8 else 3)
    # spines on the leaf edges
    for x, y in [(1, 11), (12, 11), (2, 8), (11, 7), (2, 5)]:
        c.put(x, y, "L", 0)
    c.ball(6.5, 3.2, 2.4, 2.4, "L", [0.1, 0.6], top=3)
    for x, y, s in [(5, 1, 3), (6, 0, 4), (7, 1, 3), (5, 0, 2), (8, 1, 2), (6, 1, 4)]:
        c.put(x, y, "c", s)
    c.outline()
    return c


def weed_c():
    """A clump of dark, coarse blades with a seed head (bark)."""
    c = Canvas(13, 14)
    blades = [(6, 12, 0), (2, 9, -1), (10, 10, 1), (4, 11, -1), (8, 13, 0), (12, 7, 1),
              (1, 6, -1)]
    for rx, h, lean in blades:
        for i in range(h):
            y = 13 - i
            off = lean * ((1 if i > h * 0.45 else 0) + (1 if i > h * 0.8 else 0))
            x = rx + off
            step = 1 if i < 3 else 2 if i < h * 0.7 else 3
            c.put(x, y, "L", step)
            if i < h - 1:
                c.put(x + 1, y, "L", max(1, step - 1))
    for x, y in [(8, 0), (8, 1), (9, 1), (8, 2)]:
        c.put(x, y, "B", 4 if y < 2 else 3)
    c.outline()
    return c


def weed_d():
    """A low creeping clump of round leaves (bindweed), a few pale flowers (linen)."""
    c = Canvas(15, 9)
    for cx, cy, r in [(3.5, 5.5, 2.6), (7.5, 4.5, 2.9), (11.5, 5.5, 2.6), (5.5, 6.5, 2.4),
                      (9.5, 6.6, 2.5), (7.5, 2.8, 2.0)]:
        c.ball(cx, cy, r, r * 0.85, "L", [0.0, 0.55], top=3)
    for x, y in [(5, 4), (10, 5), (7, 7)]:
        c.put(x, y, "L", 1)
    c.outline()
    for x, y in [(4, 3), (11, 3), (8, 6)]:
        c.put(x, y, "n", 4)
    return c


PIECES = {
    "stone-a": stone_a,
    "stone-b": stone_b,
    "stone-c": stone_c,
    "stone-d": stone_d,
    "boulder": boulder,
    "weed-a": weed_a,
    "weed-b": weed_b,
    "weed-c": weed_c,
    "weed-d": weed_d,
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
