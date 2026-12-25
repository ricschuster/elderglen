"""More drawing parts for the wild areas' scenery (note 147, package A4), beside scenery_lib.py:
beams, cut blocks, carved marks and falling water. All on the shared palette, light from the
upper left, step 0 of a ramp as the outline.
"""
import numpy as np
from PIL import Image, ImageDraw

from scenery_lib import c, h2


def poly(pic, pts, colour):
    im = Image.new("L", (pic.shape[1], pic.shape[0]))
    ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=1, outline=1)
    pic[np.array(im) > 0] = colour
    return pic


def rect(pic, x, y, w, h, colour):
    H, W = pic.shape
    pic[max(0, y):max(0, min(H, y + h)), max(0, x):max(0, min(W, x + w))] = colour
    return pic


def dot(pic, x, y, colour):
    if 0 <= y < pic.shape[0] and 0 <= x < pic.shape[1]:
        pic[y, x] = colour


def line(pic, x0, y0, x1, y1, colour, only=None):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(int(n) + 1):
        x, y = int(round(x0 + (x1 - x0) * k / n)), int(round(y0 + (y1 - y0) * k / n))
        if 0 <= y < pic.shape[0] and 0 <= x < pic.shape[1] and (only is None or pic[y, x] in only):
            pic[y, x] = colour
    return pic


def beam(pic, p0, p1, tones, ramp="siding", rim=True, grain=0):
    """A squared timber from p0 to p1. `tones` run across it from its upper or left edge to the
    lower or right one; a step 0 rim goes round it. `grain` seeds a few darker flecks."""
    h, w = pic.shape
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    ln = np.hypot(*d)
    d /= ln
    nx, ny = -d[1], d[0]
    if nx + ny < 0 or (abs(nx) > abs(ny) and nx < 0):
        nx, ny = -nx, -ny
    yy, xx = np.mgrid[0:h, 0:w]
    along = (xx + 0.5 - p0[0]) * d[0] + (yy + 0.5 - p0[1]) * d[1]
    cross = (xx + 0.5 - p0[0]) * nx + (yy + 0.5 - p0[1]) * ny + len(tones) / 2
    m = (along >= 0) & (along <= ln) & (cross >= 0) & (cross < len(tones))
    if rim:
        r = np.zeros_like(m)
        r[1:] |= m[:-1]
        r[:-1] |= m[1:]
        r[:, 1:] |= m[:, :-1]
        r[:, :-1] |= m[:, 1:]
        pic[r & ~m] = c(ramp, 0)
    for y, x in zip(*np.nonzero(m)):
        t = tones[int(cross[y, x])]
        if grain and h2(int(along[y, x]) // 4, int(cross[y, x]), grain) > 0.82:
            t = max(1, t - 1)
        pic[y, x] = c(ramp, t)
    return pic


def block(pic, x, y, w, h, top=4, seed=0, tone=3, ramp="stone", rough=False):
    """A cut block: lit top of `top` rows, front with a lit left edge, a shaded right edge and
    foot, tooled with a few short chisel strokes, outlined."""
    rect(pic, x, y, w, h, c(ramp, 0))
    rect(pic, x + 1, y + 1, w - 2, top, c(ramp, min(4, tone + 1)))
    rect(pic, x + 1, y + 1 + top, w - 2, h - 2 - top, c(ramp, tone))
    rect(pic, x + 1, y + 1 + top, w - 2, 1, c(ramp, tone - 1))
    rect(pic, x + w - 3, y + 2 + top, 2, h - 3 - top, c(ramp, tone - 1))
    rect(pic, x + 1, y + h - 2, w - 2, 1, c(ramp, tone - 1))
    for k in range(max(1, (w - 6) * (h - top - 5) // 26)):
        cx = x + 3 + int(h2(k, 1, seed) * max(1, w - 9))
        cy = y + top + 3 + int(h2(k, 2, seed) * max(1, h - top - 6))
        dot(pic, cx, cy, c(ramp, tone - 1))
        dot(pic, cx + 1, cy - 1, c(ramp, tone - 1))
        dot(pic, cx + 1, cy, c(ramp, min(4, tone + 1)))
    if rough:
        for k in range(w):
            if h2(k, 5, seed) > 0.72:
                dot(pic, x + k, y, 0)
    # worn corners
    for qx, qy in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        dot(pic, qx, qy, 0)
    return pic


def pebbles(pic, spots, ramp="stone"):
    """Loose bits at a foot: (x, size 1 to 3) on the bottom rows."""
    h = pic.shape[0]
    for x, s in spots:
        y = h - 1
        if s == 1:
            continue                                       # a single px reads as a fleck, not a stone
        else:
            rect(pic, x, y - s, s + 2, s + 1, c(ramp, 0))
            rect(pic, x + 1, y - s, s, s, c(ramp, 3))
            rect(pic, x + 1, y - s, s - 1, 1, c(ramp, 4))
            dot(pic, x + s, y - 1, c(ramp, 2))
            dot(pic, x, y - s, 0), dot(pic, x + s + 1, y - s, 0)
    return pic


def ripple(pic, x0, x1, y, winter=False):
    """The light water line where a thing stands in the water."""
    for x in range(x0, x1 + 1):
        if h2(x // 3, y, 9) > 0.2:
            dot(pic, x, y, c("water", 7 if winter else 6))
    return pic


def rooted(pic, ramp="bark"):
    """Take the drawn line off a trunk's foot: roots end in the ground, not on a black bar."""
    h = pic.shape[0]
    dark = c(ramp, 0)
    for y in (h - 1, h - 2):
        for x in range(pic.shape[1]):
            if pic[y, x] == dark and (pic[y - 1, x] in (0, dark) or h2(x // 2, y, 5) > 0.45):
                pic[y, x] = 0
    return pic
