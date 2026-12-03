# Small fixes seed (note 119 step 11.8a): the structure pass of the big boulders, the
# twigs and the mailbox. Two boulders (`boulder-big-a`, `-b`, 26 and 27 by 21, so a boulder
# reads clearly bigger than the 11 to 14 px stones), four twigs
# (`twig-a` to `twig-d`, on `bark`, flat enough to walk over) and the farm mailbox
# (`mailbox`, 12 by 20, a timber post box on a post: `siding` box and post like the bin,
# a `stone` iron band and slot, a `paint` red flag; `mailbox-flag` the same with the flag
# up). Built from the props seed's lit ball and simple strokes, outlined in step 0 of
# their own ramp. Run once:
#   python3 objects/legacy/fixes-seed.py <outdir>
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


def seam(c, cx, cy, rx, ry):
    """The shadowed rim where a front lump meets the body behind it."""
    for y in range(c.h):
        for x in range(c.w):
            nx, ny = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            d = nx * nx + ny * ny
            if 0.82 < d <= 1.12 and y < cy and c.get(x, y) and abs(x + 0.5 - cx) < rx * 0.8:
                c.put(x, y, "K", 1)


# The boulders are drawn at K of the 2 by 2 block's size: a boulder is still one stone
# tile in the rules (step 10.6), so a full 32 px picture would hide the stones round it;
# at 26 by 21 it spills about 5 px onto each neighbour and is twice a stone's width.
K = 0.86


def sk(*v):
    return [x * K for x in v]


def boulder_a():
    """A big rounded boulder: a broad crown, two front lumps, a crack and moss."""
    c = Canvas(26, 21)
    c.ball(*sk(14.5, 12.5, 13.6, 11.0), "K", [-0.1, 0.3, 0.6])
    c.ball(*sk(22.0, 17.0, 7.6, 7.2), "K", [-0.05, 0.35, 0.65])
    c.ball(*sk(7.0, 18.0, 6.8, 6.0), "K", [-0.1, 0.32, 0.62])
    seam(c, *sk(22.0, 17.0, 7.6, 7.2))
    seam(c, *sk(7.0, 18.0, 6.8, 6.0))
    for x, y in [(11, 6), (11, 7), (12, 8), (12, 9), (11, 10), (11, 11)]:
        c.put(x, y, "K", 1)
    c.outline()
    moss(c, [(7, 3, 3), (8, 3, 4), (9, 2, 4), (10, 2, 3), (11, 2, 3), (8, 4, 3), (9, 3, 5),
             (10, 3, 4), (6, 4, 3), (18, 9, 3), (19, 9, 4), (20, 9, 3), (3, 12, 3),
             (4, 11, 3), (5, 11, 4)])
    return c


def boulder_b():
    """A wide boulder: a tall back stone with a flat stone leaning against its front."""
    c = Canvas(27, 21)
    c.ball(*sk(12.0, 11.0, 10.5, 10.0), "K", [-0.1, 0.3, 0.6])
    c.ball(*sk(21.5, 13.5, 8.8, 8.6), "K", [-0.08, 0.32, 0.62])
    c.ball(*sk(15.5, 19.0, 10.0, 4.6), "K", [-0.05, 0.36, 0.66])
    seam(c, *sk(21.5, 13.5, 8.8, 8.6))
    seam(c, *sk(15.5, 19.0, 10.0, 4.6))
    for x, y in [(7, 5), (8, 6), (8, 7), (7, 8)]:
        c.put(x, y, "K", 1)
    c.outline()
    moss(c, [(6, 2, 3), (7, 2, 4), (8, 1, 3), (9, 1, 4), (7, 3, 4), (8, 2, 5), (9, 2, 4),
             (5, 3, 3), (16, 5, 3), (17, 4, 4), (18, 4, 3), (17, 5, 3), (10, 14, 3)])
    return c


def stick(c, pts, lit=5, body=3):
    """A twig along a polyline, two pixels thick: a lit pixel over a body pixel, and a dark
    underside (step 1) where nothing lies under it. No outline: a stick is too thin."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n)
            y = round(y0 + (y1 - y0) * i / n)
            c.put(x, y, "B", lit if (x * 3 + y) % 5 else lit - 1)
            if c.get(x, y + 1) is None or c.get(x, y + 1)[1] < 2:
                c.put(x, y + 1, "B", body)
            if c.get(x, y + 2) is None:
                c.put(x, y + 2, "B", 1)


def twig_a():
    """A straight stick lying across with a short fork."""
    c = Canvas(13, 7)
    stick(c, [(1, 4), (6, 3), (11, 2)])
    stick(c, [(7, 3), (9, 1)], lit=6, body=4)
    return c


def twig_b():
    """Two sticks crossed."""
    c = Canvas(12, 9)
    stick(c, [(1, 2), (10, 5)])
    stick(c, [(2, 6), (10, 1)], lit=6, body=4)
    return c


def twig_c():
    """A bent stick with a dry leaf (bark, light step) on it."""
    c = Canvas(11, 8)
    stick(c, [(1, 3), (5, 4), (9, 2)])
    for x, y, s in [(5, 1, 6), (6, 1, 5), (6, 2, 5), (7, 2, 4)]:
        c.put(x, y, "B", s)
    return c


def twig_d():
    """A small bundle of three thin sticks lying side by side."""
    c = Canvas(13, 10)
    stick(c, [(1, 1), (11, 3)], lit=6, body=4)
    stick(c, [(1, 5), (11, 4)])
    stick(c, [(3, 7), (8, 6), (10, 7)], lit=6, body=4)
    return c


def mailbox(flag_up):
    """A timber post box on a post (siding, as the bin), an iron band (stone) round it
    with a dark slot, and the red flag (paint) on its east side, up or down."""
    c = Canvas(15, 22)
    # the post, lit on its west face
    for y in range(10, 22):
        for x, s in ((5, 4), (6, 4), (7, 3), (8, 2)):
            c.put(x, y, "H", s)
    # the box: a roof board with its lit lip, the front face, the shaded underside
    for x in range(1, 13):
        c.put(x, 2, "H", 6)
        c.put(x, 3, "H", 5)
    for y in range(4, 10):
        for x in range(1, 13):
            c.put(x, y, "H", 4 if x < 8 else 3)
    for x in range(1, 13):
        c.put(x, 10, "H", 2)
    # the shadow under the roof board, board joints and the iron band
    for x in range(2, 12):
        c.put(x, 4, "H", 3)
    for y in range(2, 11):
        c.put(9, y, "K", 2 if y > 3 else 3)
    for x in range(3, 7):
        c.put(x, 6, "H", 0)
    c.put(4, 8, "H", 3)
    c.put(6, 9, "H", 3)
    c.outline()
    # the flag on its arm, east of the box, outlined on its own
    if flag_up:
        for y in range(1, 8):
            c.put(13, y, "K", 3)
        for x, y in [(13, 0), (14, 0), (14, 1), (14, 2), (13, 1)]:
            c.put(x, y, "A", 5 if y == 0 else 4)
    else:
        for x, y in [(13, 6), (14, 6), (13, 7), (14, 7), (14, 8)]:
            c.put(x, y, "A", 5 if y == 6 else 4)
    return c


PIECES = {
    "boulder-big-a": boulder_a,
    "boulder-big-b": boulder_b,
    "twig-a": twig_a,
    "twig-b": twig_b,
    "twig-c": twig_c,
    "twig-d": twig_d,
    "mailbox": lambda: mailbox(False),
    "mailbox-flag": lambda: mailbox(True),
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
