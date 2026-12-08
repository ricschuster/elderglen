"""IR6: the roe and aged roe base forms redrawn by the icon drawing rules (note 115), and every
`icon-roe-<fish>.png` and `icon-aged-roe-<fish>.png` re-tinted from them.

Tint contract (unchanged from `roe-seed.py`, whose `tint` and `TINT` are imported, not copied):
only the `silver` ramp of a base is egg colour. Silver 0 is the egg heap's outline, 1 the dark
seam between eggs, 2 the egg shadow, 3 the mid tone, 4 the light face, 5 a second light pixel;
`tint` maps those steps onto each fish's own ramp (`STEPMAP` by the ramp's length). Everything
else stays as drawn: the wooden dish, the jar glass, its outline, lid and label, and the near
white shine dot on each egg (`cream` 4, fixed so it survives short ramps where steps 4 and 5
merge).

- roe: a heap of nine glossy round eggs in a shallow wooden dish, a shine dot on each egg;
- aged roe: a tall sealed jar (a wooden lid, a linen label band with a cord mark), the eggs seen
  through the glass, a step darker than fresh roe, a glass streak down the lit side.

Writes the two bases and the 124 tinted icons only with --write; always renders the review
`art-source/build/review/ir6-roe-3x.png` (with the IR6 marsh clam from `draw_goods.py`).

    python3 art-source/icons-roe/redraw/draw_roe.py [--write]
"""
import importlib.util
import io
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RDIR = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
import draw_goods as dg  # noqa: E402
from draw_goods import I, px  # noqa: E402

_spec = importlib.util.spec_from_file_location("roe_seed", os.path.join(RDIR, "roe-seed.py"))
seed = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(seed)  # module level only; its main() is the frozen guard, never called

EGG = ("silver", 1, 2, 3, 4, 4)  # seam, shadow, mid, light, light (shine is a fixed cream dot)
SHINE = ("cream", 4)


def ell(cx, cy, rx, ry, ang=0.0):
    return ("ell", cx, cy, rx, ry, ang)


def outline_silhouette(a):
    """Egg pixels on the outer edge of the picture take silver 0 (the heap's outline)."""
    s1 = I("silver", 1)
    out = a.copy()
    for y in range(16):
        for x in range(16):
            if a[y, x] != s1:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < 16 and 0 <= yy < 16) or a[yy, xx] == 0:
                    out[y, x] = I("silver", 0)
                    break
    return out


def shine(a, eggs, dx=-0.8, dy=-0.8):
    for cx, cy, r in eggs:
        x, y = int(cx + dx * r * 0.6), int(cy + dy * r * 0.6)
        if a[y, x] in {I("silver", s) for s in (2, 3, 4)}:
            a[y, x] = I(*SHINE)


# ---- roe: nine eggs in a heap (back row first) on a shallow wooden dish ----
ROE_EGGS = [(6.3, 4.9, 2.1), (9.9, 4.9, 2.1),
            (4.2, 7.6, 2.1), (8.1, 7.5, 2.1), (12.0, 7.6, 2.1),
            (2.6, 10.3, 2.1), (6.3, 10.4, 2.1), (9.9, 10.4, 2.1), (13.5, 10.3, 2.1)]


def draw_roe():
    dish = ell(8, 11.8, 7.8, 3.7)
    parts = [
        # the dish: a wide shallow wooden bowl seen a little from above, its dark inside behind the eggs
        dict(shape=dish, ramp=("timber", 0, 1, 2, 3, 4)),
        dict(shape=ell(8, 10.6, 6.6, 2.2), ramp=("timber", 0, 0, 1, 1, 1), seam=False, outline=False),
    ]
    parts += [dict(shape=ell(cx, cy, r, r), ramp=EGG, bands=(0.75, 0.35, -0.15)) for cx, cy, r in ROE_EGGS]
    # the front face of the dish, over the bottom of the front eggs, a light rim along its top
    parts.append(dict(shape=dish, clip=(0, 12.0, 16, 16), ramp=("timber", 0, 1, 2, 2, 3), bands=(0.5, 0.0, -0.5)))
    a = dg.draw_shapes(dict(parts=parts))
    for x in range(1, 15):
        if a[12, x] == I("timber", 0) and a[13, x] != 0:
            a[12, x] = I("timber", 3) if x < 9 else I("timber", 2)
    a = outline_silhouette(a)
    shine(a, ROE_EGGS)
    return a


# ---- aged roe: a sealed jar ----
JAR = [
    "....oooooooo....",
    "...oslllllmmo...",
    "...oddddddddo...",
    "....GGGGGGGG....",
    "...G........G...",
    "..G..........G..",
    "..G..........G..",
    "..G..........G..",
    "..G1111111111G..",
    "..G1222222223G..",
    "..G1111111111G..",
    "..G..........G..",
    "..G..........G..",
    "..G..........G..",
    "...G........G...",
    "....GGGGGGGG....",
]
JAR_LEG = {"o": ("bark", 0), "d": ("bark", 2), "m": ("bark", 3), "l": ("bark", 4), "s": ("bark", 5),
           "G": ("water", 0), "1": ("linen", 1), "2": ("linen", 3), "3": ("linen", 2)}
# eggs through the glass: above the label and below it, a step darker than fresh roe
AGED_EGG = ("silver", 1, 1, 2, 3, 4)
AGED_EGGS = [(5.0, 5.6, 1.8), (8.4, 5.4, 1.8), (11.6, 6.0, 1.6),
             (4.6, 12.6, 1.8), (8.0, 12.8, 1.8), (11.4, 12.6, 1.8)]


def draw_aged():
    a = np.zeros((16, 16), np.uint8)
    # glass fill first (pale behind the eggs), then eggs, then the jar map on top
    glass = dg.draw_shapes(dict(parts=[dict(shape=("poly", [(3, 4), (13, 4), (14, 5.5), (14, 14), (13, 15), (3, 15),
                                                            (2, 14), (2, 5.5)]),
                                             ramp=("glass", 0, 1, 2, 2, 3), outline=False)]))
    a[glass > 0] = glass[glass > 0]
    eggs = dg.draw_shapes(dict(parts=[dict(shape=ell(cx, cy, r, r), ramp=AGED_EGG, bands=(0.75, 0.3, -0.2))
                                      for cx, cy, r in AGED_EGGS]))
    a[eggs > 0] = eggs[eggs > 0]
    for y, row in enumerate(JAR):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = I(*JAR_LEG[ch])
    # clear outside the glass outline
    for y, row in enumerate(JAR):
        xs = [x for x, ch in enumerate(row) if ch == "G"]
        if xs and y >= 3:
            a[y, :min(xs)] = 0
            a[y, max(xs) + 1:] = 0
    shine(a, [e for e in AGED_EGGS if e[2] > 1.5])
    # glass streak down the lit left side and a glint at the shoulder; a cord mark on the label
    for y in (5, 6, 11, 12):
        a[y, 3] = I("glass", 3)
    a[4, 4] = I(*SHINE)
    a[9, 5] = I("linen", 1)
    a[9, 7] = I("linen", 1)
    a[9, 8] = I("linen", 1)
    return a


def write_all(bases):
    for k, b in bases.items():
        px.write_indexed(b, os.path.join(RDIR, f"base-{k}.png"))
    n = 0
    for k, b in bases.items():
        for f, ramp in seed.TINT.items():
            px.write_indexed(seed.tint(b, ramp), os.path.join(RDIR, f"icon-{k}-{f}.png"))
            n += 1
    print("wrote 2 bases and", n, "tinted icons")


def at_rev(rev, path):
    raw = subprocess.check_output(["git", "-C", ROOT, "show", f"{rev}:{path}"])
    return px.read_indexed(io.BytesIO(raw))


def review(bases):
    from PIL import Image
    from iconmap import REVIEW, SLOT, rgba

    def put(im, a, x, y, s):
        g = rgba(a)
        im.alpha_composite(g.resize((16 * s, 16 * s), Image.NEAREST) if s > 1 else g, (x, y))

    sample = ["arctic-char", "carp", "cod", "crab", "deepglow", "fernfin", "herring", "marsh-clam",
              "salmon", "bullhead", "velvet-koi", "dusk-opal"]
    goods = dg.build()
    W = 16 * 30
    im = Image.new("RGBA", (W, 400), SLOT)
    # row 1: bases before (origin/main) and after at 3x
    x = 6
    for k in ("roe", "aged-roe"):
        put(im, at_rev("origin/main", f"art-source/icons-roe/base-{k}.png"), x, 6, 3)
        put(im, bases[k], x + 54, 6, 3)
        x += 120
    # clam before (HEAD) and after at 3x
    put(im, at_rev("HEAD", "art-source/icons-fish-goods/icon-shell-marsh-clam.png"), x + 20, 6, 3)
    put(im, goods["shell-marsh-clam"], x + 74, 6, 3)
    # rows 2 to 5: twelve tinted roe and aged roe at 1x and 2x
    y = 70
    for k in ("roe", "aged-roe"):
        for j, f in enumerate(sample):
            t = seed.tint(bases[k], seed.TINT[f])
            put(im, t, 6 + j * 38, y, 1)
            put(im, t, 6 + j * 38, y + 20, 2)
        y += 62
    # the 18 fish goods at 1x and 2x
    for j, (n, a) in enumerate(goods.items()):
        put(im, a, 6 + j * 26, y + 4, 1)
        put(im, a, 6 + j * 26 if j < 9 else 6 + (j - 9) * 38, y + 26 + (0 if j < 9 else 38), 2)
    im = im.crop((0, 0, W, y + 106))
    os.makedirs(REVIEW, exist_ok=True)
    im.save(os.path.join(REVIEW, "ir6-roe-3x.png"))
    print("review", os.path.join(REVIEW, "ir6-roe-3x.png"))


if __name__ == "__main__":
    bases = {"roe": draw_roe(), "aged-roe": draw_aged()}
    if "--write" in sys.argv:
        write_all(bases)
    review(bases)
