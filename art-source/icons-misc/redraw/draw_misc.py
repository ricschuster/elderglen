"""IR11: the misc sheet (`art/items/items-misc.png`, 23 icons) redrawn by the icon drawing rules
(note 115): a solid object seen a little from above, lit from the top left in four bands of its
own ramp, outlined in the darkest step of its own hue, filling 13 to 16 px, one bold shape and one
telling detail.

What each item is (content data): frostveil and hush lantern are Night Market pier fish
(`market-pier.json`), drawn on the fish kit; whirligig is a lure and cracked locket a tackle find
(`tackle.json`); cracked jar, sodden rope, bent spoon and old boot are pot junk (`pots.json`);
pocket coin, warm ember and old tools drop from mine creatures (`creature-goods.json`); bouquet
and promise token are courtship items; the rest are bundle rewards and keep items.

Built on the IR5 shape kit (`art-source/icons-fish-goods/redraw/draw_goods.py`), the IR4 fish
kit (`art-source/icons-fish/redraw/fishkit.py`) and small hand role maps.

FROZEN since the shape pass (IR11b, 2026-12-08): the PNGs (the 23 `icon-<key>.png` and their
cells in `items-misc.png`) are the source, edited with px; --write refuses. The script stays as
the record of how they were built (it holds the IR11b redraws too). Before the freeze, --write
wrote art-source/icons-misc/icon-<key>.png for all 23 and pasted the cells into
art/items/items-misc.png in place (items-misc.json is never changed).

    python3 art-source/icons-misc/redraw/draw_misc.py [--write]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-fish-goods", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-artisan", "redraw"))
sys.path.insert(0, os.path.join(ROOT, "art-source", "icons-dishes", "redraw"))
import draw_goods as dg  # noqa: E402
import fishkit as fk  # noqa: E402
from draw_artisan import ell  # noqa: E402
from draw_dishes import P, R, poly, put, tube  # noqa: E402
from draw_goods import I, px  # noqa: E402
from maps_fish import dot  # noqa: E402

SHEET = os.path.join(ROOT, "art", "items", "items-misc.png")
SHEET_JSON = os.path.join(ROOT, "art", "items", "items-misc.json")


# ---- helpers ----

def shapes(*parts, lines=()):
    return dg.draw_shapes(dict(parts=list(parts), lines=list(lines)))


def box(x0, y0, w, h, d, ramp, top=3, front=2, side=1, **kw):
    """A block seen a little from above: a top face, a front face and a right side face, each a
    flat step of one ramp (the top lit, the side in shadow), sheared up and right by `d`."""
    name = ramp[0]
    o = ramp[1] if len(ramp) > 1 else 0
    r = (name, o, 0, 0, 0, 0)
    return [
        P(poly((x0, y0 + d), (x0 + d, y0), (x0 + w + d, y0), (x0 + w, y0 + d)), r, flat=top, seam=False, **kw),
        P(poly((x0, y0 + d), (x0 + w, y0 + d), (x0 + w, y0 + d + h), (x0, y0 + d + h)), r, flat=front, seam=False, **kw),
        P(poly((x0 + w, y0 + d), (x0 + w + d, y0), (x0 + w + d, y0 + h), (x0 + w, y0 + d + h)), r, flat=side, seam=False, **kw),
    ]


def grid(rows, key, a=None):
    """A hand role map: 16 rows of 16, '.' keeps what is under it, each letter a (ramp, step)."""
    a = np.zeros((16, 16), np.uint8) if a is None else a
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                a[y, x] = 0 if key[ch] is None else I(*key[ch])
    return a


def lines_on(a, lines):
    """Thin pixel lines over a drawn icon, one (ramp, step) each."""
    for pts, c in lines:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(n + 1):
                a[round(y0 + (y1 - y0) * i / n), round(x0 + (x1 - x0) * i / n)] = I(*c)
    return a


def steps_of(a, ramp):
    """{index: step} for one ramp, to recolour a drawn part by its step."""
    return {I(ramp, s): s for s in range(8) if (ramp, s) in px.INDEX_OF}


def ramp_key(name, o=0, d=1, m=2, l=3, s=4):
    return {"O": (name, o), "D": (name, d), "M": (name, m), "L": (name, l), "S": (name, s)}


# ---- the 23 ----

def blue_ribbon_melon():
    """A big striped green melon with a blue prize rosette pinned at its shoulder."""
    cx, cy, rx, ry = 7.0, 9.8, 6.7, 5.6
    a = shapes(
        P(ell(cx, cy, rx, ry), R("lawn", 0, 2, 3, 5, 7)),
        P(tube((7.4, 4.6, 0.8), (8.6, 2.4, 0.7)), R("bark", 1, 2, 3, 4, 4)),
        P(poly((10.6, 5.8), (12.4, 5.8), (11.6, 11.0), (10.0, 10.2)), R("azure", 0, 1, 2, 3, 4)),
        P(poly((12.6, 5.8), (14.4, 5.8), (15.4, 10.6), (13.6, 10.8)), R("azure", 0, 2, 3, 4, 4)),
        P(ell(12.4, 4.2, 3.4, 3.4), R("azure", 0, 2, 3, 4, 4)),
        P(ell(12.4, 4.2, 1.5, 1.5), R("gold", 1, 2, 3, 4, 4), seam=False),
    )
    lawn = steps_of(a, "lawn")
    for y in range(16):
        for x in range(16):
            i = a[y, x]
            if i not in lawn or lawn[i] == 0:
                continue
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            w = math.sqrt(max(1 - v * v, 0.05))
            for k in (-0.62, -0.2, 0.22, 0.62):
                if abs(u - k * w) * rx < 0.55:
                    a[y, x] = I("crop", 1 if lawn[i] <= 3 else 2)
    return put(a, [(11, 2), (10, 3)], ("azure", 4))


def battery_pack():
    """A navy block seen from above with two short flat silver posts on its top face and a gold
    bolt on its front."""
    a = shapes(
        *box(1, 4, 11, 9, 3, ("azure", 0), top=3, front=2, side=1),
        P(poly((7.2, 8.4), (4.2, 12.2), (6.2, 12.2), (5.0, 15.2), (9.0, 11.0), (7.0, 11.0), (8.8, 8.4)),
          R("gold", 1, 2, 3, 4, 4), seam=False),
    )
    put(a, [(1, y) for y in range(8, 15)], ("azure", 3))  # the lit left edge of the front
    for x0 in (4, 9):  # the posts: a lit cap over a short shaded collar
        put(a, [(x0, 4), (x0 + 1, 4)], ("silver", 5))
        put(a, [(x0 + 2, 4)], ("silver", 3))
        put(a, [(x0, 5), (x0 + 1, 5)], ("silver", 2))
        put(a, [(x0 + 2, 5)], ("silver", 1))
        put(a, [(x0, 3), (x0 + 1, 3), (x0 + 2, 3)], ("silver", 0))
    return put(a, [(2, 7), (3, 6)], ("azure", 4))


def bent_spoon():
    """A silver spoon on the diagonal, the bowl at the top right, the handle kinked in the middle."""
    a = shapes(
        P(tube((1.4, 14.6, 1.3), (5.0, 11.0, 1.3), (5.4, 8.0, 1.2), (8.6, 6.6, 1.1)), R("silver", 1, 3, 4, 4, 5), bands=(0.6, 0.0, -0.5)),
        P(ell(11.2, 4.6, 4.2, 3.1, -40), R("silver", 1, 3, 4, 4, 5), bands=(0.6, 0.0, -0.5)),
        P(ell(11.6, 4.2, 2.6, 1.5, -40), R("silver", 2, 3, 3, 3, 3), outline=False),
    )
    put(a, [(12, 6), (13, 5)], ("silver", 5))  # the light caught on the far inner wall
    return put(a, [(2, 13), (3, 12), (9, 3)], ("silver", 5))


BOUQUET = [
    ".........eee....",
    "........efgge...",
    "....aaa.eg2ge...",
    "...abccaegghe...",
    "...ac1caWeeeW...",
    "...accdammmWiii.",
    "....aaamnppijkki",
    "..VWXWVmp4pik3ki",
    "..VWWXWmppqikkli",
    "...OCWWXmmmWiii.",
    "..OCMCWWXWV.....",
    "..OCMMCWWV......",
    ".OZMMMDCV.......",
    ".OMZMDDDCO......",
    "OMDDZDOOO.......",
    "ODOOOzz.........",
]


def bouquet():
    """A posy on the diagonal: a cream paper cone, its tip at the bottom left, tied with a red
    ribbon; green stems from its mouth to four flower heads in four colours (red, yellow, blue,
    pink), each lit at the top left with a bright heart."""
    key = {
        "a": ("cloth", 0), "b": ("cloth", 4), "c": ("cloth", 3), "d": ("cloth", 2), "1": ("bloom", 2),
        "e": ("gold", 1), "f": ("gold", 4), "g": ("gold", 3), "h": ("gold", 2), "2": ("amber", 2),
        "i": ("azure", 0), "j": ("azure", 4), "k": ("azure", 3), "l": ("azure", 2), "3": ("cream", 4),
        "m": ("linen", 0), "n": ("linen", 4), "p": ("linen", 3), "q": ("linen", 2), "4": ("gold", 4),
        "V": ("lawn", 0), "W": ("lawn", 2), "X": ("lawn", 4),
        "O": ("cream", 0), "C": ("cream", 4), "M": ("cream", 3), "D": ("cream", 2),
        "Z": ("cloth", 3), "z": ("cloth", 1),
    }
    return grid(BOUQUET, key)


def candle():
    """A cream pillar candle on a brass dish, seen from above: its top with the wick, the flame."""
    a = shapes(
        P(ell(8.0, 13.4, 6.8, 2.3), R("gold", 0, 1, 2, 3, 4)),
        P(ell(8.0, 13.0, 4.8, 1.2), R("gold", 0, 1, 1, 2, 2), seam=False),
        P(tube((8.0, 6.6, 3.0), (8.0, 12.2, 3.0)), R("cream", 0, 1, 2, 3, 4), bands=(0.85, 0.35, -0.25)),
        P(ell(8.0, 6.4, 2.9, 1.2), R("cream", 0, 3, 3, 4, 4), seam=False),
        P(ell(8.0, 2.8, 1.5, 2.5), R("amber", 2, 3, 4, 4, 4)),
    )
    put(a, [(5, 8), (5, 9), (5, 10)], ("cream", 4))  # a wax drip down the lit side
    put(a, [(8, 2), (8, 3)], ("cream", 4))  # the flame's hot core
    put(a, [(8, 5)], ("bark", 1))  # the wick
    return a


def coop_heater():
    """A small iron stove block seen from above, a stovepipe on top, a glowing grill on its face."""
    a = shapes(
        P(tube((10.6, 5.2, 1.3), (10.6, 0.8, 1.3)), R("stone", 0, 1, 2, 3, 4)),
        *box(1, 4, 11, 9, 3, ("stone", 0), top=3, front=2, side=1),
    )
    # the pipe over the top face, drawn after the box
    b = shapes(P(tube((10.6, 5.6, 1.3), (10.6, 0.8, 1.3)), R("stone", 0, 1, 2, 3, 4)))
    a[b > 0] = b[b > 0]
    put(a, [(1, y) for y in range(8, 15)], ("stone", 3))
    for y in (9, 11, 13):
        put(a, [(x, y) for x in range(3, 10)], ("amber", 3))
        put(a, [(x, y) for x in range(5, 8)], ("gold", 4))
        put(a, [(x, y + 1) for x in range(3, 10) if y < 13], ("stone", 0))
    put(a, [(2, 15), (3, 15), (10, 15), (11, 15)], ("stone", 0))  # feet
    return put(a, [(3, 6), (4, 5), (5, 4), (10, 1)], ("stone", 4))


def cracked_jar():
    """A round clay crock, its wide open mouth seen from above (a lit rim round a dark inside), a
    crack down the body."""
    clay = R("dirt", 0, 1, 2, 3, 4)
    a = shapes(
        P(ell(8.0, 9.8, 6.6, 5.8), clay),
        P(ell(8.0, 4.2, 5.0, 2.3), R("dirt", 0, 2, 3, 4, 4)),
        P(ell(8.2, 4.0, 3.4, 1.2), R("dirt", 0, 0, 0, 1, 1), seam=False, outline=False),
    )
    for x, y in [(10, 7), (9, 8), (9, 9), (10, 10), (10, 11), (11, 12), (10, 13), (10, 14)]:
        a[y, x] = I("dirt", 0)
    put(a, [(10, 9), (11, 11), (11, 13)], ("dirt", 4))  # the lit lip of the crack
    return put(a, [(4, 8), (3, 9), (4, 9), (4, 3)], ("dirt", 4))


def cracked_locket():
    """An oval silver locket on a fine chain loop, the lid's seam round its edge, a hinge knuckle
    at the left and a crack across the lid."""
    cx, cy, rx, ry = 8.0, 9.6, 5.2, 5.8
    a = shapes(P(ell(cx, cy, rx, ry), R("silver", 0, 2, 3, 4, 5), bands=(0.7, 0.1, -0.4)))
    s = steps_of(a, "silver")
    for y in range(16):
        for x in range(16):
            if s.get(a[y, x], 0) == 0:
                continue
            r = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if 0.66 <= r < 0.82:
                a[y, x] = I("silver", 1)  # the seam between lid and case
    put(a, [(8, 1), (7, 2), (9, 2), (8, 3)], ("silver", 3))  # the chain loop
    put(a, [(6, 1), (5, 0), (10, 1), (11, 0)], ("silver", 2))  # the chain running off
    put(a, [(2, 8), (2, 10)], ("silver", 3))  # the hinge knuckles
    put(a, [(2, 9)], ("silver", 1))
    for x, y in [(10, 6), (9, 7), (9, 8), (8, 9), (8, 10), (7, 11), (6, 12)]:
        a[y, x] = I("silver", 0)  # the crack
    put(a, [(10, 7), (9, 9), (8, 11)], ("silver", 5))  # its lit lip
    return put(a, [(5, 6), (6, 5)], ("silver", 5))


def deepmark_key():
    """A heavy blue iron key on the diagonal: a big bow with a glowing deep mark, the bit top right."""
    iron = R("shoal", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((5.8, 10.2, 1.3), (13.6, 2.4, 1.3)), iron),
        P(poly((10.6, 5.6), (12.8, 7.8), (14.6, 6.0), (12.4, 3.8)), iron),
        P(poly((8.0, 8.2), (9.8, 10.0), (11.2, 8.6), (9.4, 6.8)), iron),
        P(ell(7.0, 9.0, 1.4, 2.4, 45), iron),
        P(ell(4.2, 11.8, 3.8, 3.8), iron),
        P(ell(4.2, 11.8, 1.6, 1.6), R("azure", 1, 2, 3, 4, 4), bands=(0.6, 0.0, -0.6)),
    )
    put(a, [(4, 11)], ("cream", 4))
    return put(a, [(2, 10), (3, 9), (12, 2)], ("shoal", 4))


def elf_letter():
    """A cream envelope seen a little from above, its flap folded down to a green leaf seal."""
    a = shapes(*box(1, 3, 13, 10, 2, ("cream", 0), top=4, front=3, side=1))
    for x, y in [(2, 5), (3, 6), (4, 6), (5, 7), (6, 8), (13, 5), (12, 6), (11, 6), (10, 7), (9, 8)]:
        a[y, x] = I("cream", 1)
    put(a, [(x, 13) for x in range(2, 14)], ("cream", 2))
    put(a, [(1, y) for y in range(6, 13)], ("cream", 4))
    seal = shapes(P(ell(7.6, 9.4, 2.4, 2.2), R("lawn", 0, 2, 3, 5, 7)))
    a[seal > 0] = seal[seal > 0]
    return put(a, [(7, 9), (8, 8)], ("lawn", 7))


def frostveil():
    """An ice blue night fish: a darker blue back, a pale belly, a big eye, white veil fins
    trailing behind."""
    return dg.draw(dict(
        body=fk.preset(fk.TORPEDO, L=10.4, hb=2.8, hl=2.6), size=14,
        back=fk.R("azure", 0, 1, 2, 3, 4), belly=fk.R("limewash", 2, 4, 5, 6, 6),
        fin=fk.R("limewash", 2, 4, 5, 6, 6), tail=("fan", 3.8, 3.4), fins=["dorsal", "anal"], fingrow=1.6,
        eye=(0.84, 0.3, "big"), glints=[(3, 3)], glintcol=("azure", 4),
    ))


def homeward_pin():
    """A long silver stick pin on the diagonal, its head a gold disc set with a green elf stone."""
    a = shapes(
        P(tube((1.2, 14.8, 0.6), (3.0, 13.0, 1.0), (9.6, 6.4, 1.0)), R("silver", 0, 1, 3, 4, 5)),
        P(ell(11.0, 5.0, 4.4, 4.4), R("gold", 0, 1, 2, 3, 4)),
        P(ell(11.0, 5.0, 2.4, 2.4), R("crop", 0, 1, 3, 4, 5)),
    )
    put(a, [(10, 4)], ("cream", 4))
    return put(a, [(8, 2), (9, 1)], ("gold", 4))


def hush_lantern():
    """A deep, round night fish in slate blue, a lit back and a row of glowing gold lamps along its
    flank."""
    def lamps(f, cv):
        for t in (0.24, 0.46):
            dot(f, cv, t * f.L, -0.05 * f.hl(t), I("gold", 4), 2)
            dot(f, cv, t * f.L, -0.05 * f.hl(t), I("bloom", 2), 1)
    return dg.draw(dict(
        body=fk.preset(fk.DEEP, L=10.0, hb=3.8, hl=3.6, nose=2.4), size=15,
        back=fk.R("shoal", 0, 1, 2, 3, 4), belly=fk.R("shoal", 0, 2, 3, 4, 4),
        fin=fk.R("shoal", 0, 1, 2, 2, 3), tail=("round", 2.6, 2.4), fins=["dorsal_low", "anal"],
        eye=(0.8, 0.35, "glow"), after=lamps,
    ))


OLD_BOOT = [
    "................",
    ".........OOOOOO.",
    "........OkkkkkDO",
    "........OSLLLMDO",
    "........OLLLMMDO",
    "........OLLMMMDO",
    "........OSLMMMDO",
    "....OOOOOLLMMMDO",
    "..OOSLLLLLLMMMDO",
    ".OSLLLLLLLMMMMDO",
    ".OLLLLLMMMMMMDDO",
    ".OMMMMMMMMMMDDDO",
    ".OOOOOOOOOOOOOOO",
    "..ooo.osssssssso",
    "...........oooo.",
    "................",
]


def old_boot():
    """A worn leather boot, its shaft opening seen from above, the sole flapping loose at the toe."""
    key = ramp_key("bark", 0, 2, 3, 4, 5)
    key.update({"k": ("bark", 0), "o": ("post", 0), "s": ("post", 2)})
    a = grid(OLD_BOOT, key)
    return put(a, [(2, 9), (3, 8)], ("bark", 6))


def old_tools():
    """A rusty hammer and a rusty spanner crossed."""
    wood = R("timber", 0, 1, 2, 3, 4)
    rust = R("dirt", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((13.8, 14.6, 1.1), (5.0, 5.8, 1.1)), rust),
        P(ell(3.6, 4.4, 3.2, 3.2), rust),
        P(ell(2.4, 3.2, 1.4, 1.6, 45), rust, cut=True),
        P(tube((1.8, 14.6, 1.1), (11.0, 5.4, 1.1)), wood),
        P(poly((15.2, 5.6), (13.0, 7.8), (8.4, 3.2), (10.6, 1.0)), R("stone", 0, 1, 2, 3, 4)),
    )
    put(a, [(3, 12), (12, 2)], ("timber", 4))
    return put(a, [(12, 12), (4, 6), (11, 3)], ("amber", 1))  # rust flecks


def paper_lantern():
    """A round red paper lantern on a hanging loop, dark caps, ribbed paper glowing warm inside."""
    a = shapes(
        P(ell(8.0, 8.6, 6.6, 5.4), R("cloth", 0, 1, 3, 4, 5)),
        P(ell(8.0, 3.4, 4.0, 1.6), R("bark", 0, 1, 2, 3, 4)),
        P(ell(8.0, 13.8, 3.6, 1.6), R("bark", 0, 1, 2, 3, 4)),
    )
    put(a, [(8, 0), (8, 1), (7, 1)], ("bark", 1))
    cloth = steps_of(a, "cloth")
    for y in range(16):
        for x in range(16):
            s = cloth.get(a[y, x])
            if not s or s <= 1:
                continue
            u, v = (x + 0.5 - 8.0) / 6.6, (y + 0.5 - 8.6) / 5.4
            w = math.sqrt(max(1 - v * v, 0.05))
            if any(abs(u - k * w) * 6.6 < 0.5 for k in (-0.66, 0.0, 0.66)):
                a[y, x] = I("cloth", s - 1)
    put(a, [(7, 7), (8, 7), (7, 8), (8, 8)], ("gold", 4))  # the glow inside the paper
    put(a, [(6, 7), (9, 8), (7, 10), (8, 10)], ("fruit", 4))
    return put(a, [(3, 6), (4, 5)], ("fruit", 4))


def pocket_coin():
    """A thick flat gold coin seen a little from above: a flat face in a rim ring lit at the top
    left, a square hole, the edge band showing below."""
    cx, cy, rx, ry = 8.0, 7.2, 7.3, 4.4
    a = shapes(
        P(ell(cx, cy + 2.2, rx, ry), ("gold", 0, 0, 0, 0, 0), flat=1, seam=False),
        P(ell(cx, cy, rx, ry), ("gold", 0, 0, 0, 0, 0), flat=2, seam=False),
    )
    g = steps_of(a, "gold")
    for y in range(16):
        for x in range(16):
            s = g.get(a[y, x], 0)
            if s == 0:
                continue
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            r = math.hypot(u, v)
            if s == 1 and x < cx - 2:
                a[y, x] = I("gold", 2)  # the edge band, lit on the left
            elif s == 2 and r >= 0.66:
                a[y, x] = I("gold", 3 if u + v < 0.2 else 1)  # the rim ring
            elif s == 2 and 0.5 <= r < 0.66 and u + v >= 0:
                a[y, x] = I("gold", 3)  # the inner wall of the rim catching the light
    put(a, [(7, 6), (8, 6), (7, 7), (8, 7)], ("gold", 0))  # the square hole
    put(a, [(9, 7), (7, 8), (8, 8)], ("gold", 3))
    return put(a, [(2, 6), (3, 5), (4, 4), (5, 4)], ("gold", 4))


def promise_token():
    """A rose red heart pendant on a gold bail, a bright glint on its lit lobe."""
    pts = []
    for k in range(40):
        t = 2 * math.pi * k / 40
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((8.0 + 0.44 * x, 8.8 - 0.44 * y))
    a = shapes(
        P(ell(8.0, 2.2, 1.9, 1.9), R("gold", 0, 1, 2, 3, 4)),
        P(poly(*pts), R("fruit", 0, 1, 2, 3, 4), bands=(0.7, 0.3, -0.2)),
    )
    a[2, 8] = 0  # the bail's hole
    return put(a, [(4, 6), (5, 5)], ("cream", 4))


def rolling_pin():
    """A wooden rolling pin on the diagonal: a fat pale barrel, two darker turned handles."""
    handle = R("bark", 1, 2, 3, 4, 5)
    a = shapes(
        P(tube((1.2, 14.8, 1.2), (4.4, 11.6, 1.2)), handle),
        P(tube((11.6, 4.4, 1.2), (14.8, 1.2, 1.2)), handle),
        P(tube((4.2, 11.8, 3.0), (11.8, 4.2, 3.0)), R("thatch", 2, 3, 4, 5, 7)),
    )
    return put(a, [(4, 9), (5, 8), (6, 7), (7, 6), (8, 5)], ("thatch", 7))


def sodden_rope():
    """A wet coil of rope seen from above: two turns with diagonal strand marks, a loose end
    trailing off, a wet sheen and a drop of water under it."""
    cx, cy, rx, ry = 7.2, 8.0, 6.8, 5.2
    rope = R("thatch", 1, 2, 3, 4, 5)
    a = shapes(
        P(tube((11.4, 10.6, 1.3), (13.4, 12.6, 1.2), (15.2, 12.8, 1.1)), rope),
        P(ell(cx, cy, rx, ry), rope),
    )
    t = steps_of(a, "thatch")
    for y in range(16):
        for x in range(16):
            s = t.get(a[y, x])
            if not s or s <= 1:
                continue
            r = math.hypot((x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry)
            if r < 0.24:
                a[y, x] = I("thatch", 0)  # the hole in the middle
            elif 0.52 <= r < 0.66:
                a[y, x] = I("thatch", 1)  # the groove between the turns
            elif (x + y) % 3 == 0 and s >= 3:
                a[y, x] = I("thatch", s - 1)  # the twist of the strands
    drop = shapes(P(ell(2.4, 14.0, 1.2, 1.7), R("azure", 1, 2, 3, 4, 4)))
    a[drop > 0] = drop[drop > 0]
    return put(a, [(3, 5), (4, 4), (2, 7), (8, 6), (2, 13)], ("azure", 4))  # the wet sheen


def warm_ember():
    """A lump of charcoal glowing from inside: a dark crust lit at the top left, bright amber cracks
    running through it, a hot gold heart and two sparks."""
    a = shapes(
        P(poly((1.6, 10.4), (3.6, 5.4), (8.0, 3.0), (12.6, 4.0), (14.6, 9.0), (12.2, 14.4), (5.2, 14.8)),
          R("stone", 0, 1, 2, 3, 4)),
    )
    a = lines_on(a, [
        ([(3, 11), (6, 9), (9, 10), (12, 8), (13, 9)], ("amber", 3)),
        ([(6, 9), (6, 6), (8, 5)], ("amber", 3)),
        ([(9, 10), (10, 13)], ("amber", 3)),
    ])
    put(a, [(6, 9), (9, 10), (7, 9), (8, 10)], ("gold", 4))  # the hot heart where the cracks meet
    put(a, [(6, 13), (7, 13), (8, 13), (11, 12)], ("amber", 1))  # glow seeping at the foot
    return put(a, [(13, 1), (15, 3), (11, 0)], ("gold", 4))


def warp_totem_beach():
    """A carved wooden post on a sand mound in three stacked sections: the blue sea stone set in the
    top, a shell carved on the middle, a wave band on the foot."""
    a = shapes(
        P(ell(8.0, 14.2, 7.0, 1.8), R("thatch", 3, 4, 5, 6, 7)),
        *box(4, 0, 7, 13, 2, ("timber", 0), top=3, front=2, side=1),
    )
    put(a, [(4, y) for y in range(3, 15)], ("timber", 3))  # the lit left edge
    for y in (5, 10):  # the carved grooves between the sections, a lit lip under each
        put(a, [(x, y) for x in range(4, 11)], ("timber", 0))
        put(a, [(x, y - 1) for x in range(11, 13)], ("timber", 0))
        put(a, [(x, y + 1) for x in range(5, 11)], ("timber", 3))
    for x, y in [(4, 5), (4, 10), (12, 3), (12, 8)]:
        a[y, x] = 0  # notches cut into the outline at the grooves
    put(a, [(5, 5), (5, 10)], ("timber", 0))
    put(a, [(6, 2), (7, 2), (8, 2), (6, 3), (7, 3), (8, 3)], ("azure", 2))  # the sea stone
    put(a, [(6, 2), (7, 2)], ("azure", 3))
    put(a, [(6, 2)], ("cream", 4))
    put(a, [(6, 4), (7, 4), (8, 4)], ("azure", 0))
    put(a, [(6, 7), (7, 7), (8, 7), (5, 8), (9, 8), (6, 9), (8, 9), (7, 9)], ("cream", 3))  # the shell
    put(a, [(7, 6)], ("cream", 4))
    put(a, [(6, 8), (8, 8)], ("cream", 1))
    put(a, [(7, 8)], ("cream", 2))
    return put(a, [(5, 13), (6, 12), (7, 13), (8, 12), (9, 13)], ("azure", 3))  # the wave band


def whirligig():
    """A spinner lure on the diagonal: a short silver body with a red bead, a brass propeller of
    two blades spread wide at its nose, a hook at its tail."""
    metal = R("silver", 0, 2, 3, 4, 5)
    brass = R("gold", 0, 1, 2, 3, 4)
    a = shapes(
        P(tube((7.6, 8.4, 0.7), (12.8, 3.2, 0.7)), metal),
        P(ell(5.8, 10.2, 3.6, 2.4, -45), metal),
        P(ell(8.4, 3.4, 3.8, 2.2, 30), brass),
        P(ell(12.6, 8.2, 3.8, 1.6, 60), brass),
        P(ell(10.6, 5.6, 1.1, 1.1), R("cloth", 0, 2, 3, 4, 5)),
    )
    a = lines_on(a, [([(3, 13), (2, 14), (1, 15), (0, 14), (0, 12)], ("silver", 1))])  # the hook
    put(a, [(2, 13), (1, 14)], ("silver", 3))
    put(a, [(1, 12)], ("silver", 3))  # its barb
    put(a, [(10, 5)], ("cream", 4))
    put(a, [(6, 11), (7, 10)], ("cloth", 3))  # a red band round the body
    return put(a, [(4, 9), (5, 8), (6, 7), (7, 2), (12, 6)], ("silver", 5))

DRAW = {
    "icon-blue-ribbon-melon": blue_ribbon_melon,
    "icon-good-battery-pack": battery_pack,
    "icon-good-bent-spoon": bent_spoon,
    "icon-good-bouquet": bouquet,
    "icon-good-candle": candle,
    "icon-good-coop-heater": coop_heater,
    "icon-good-cracked-jar": cracked_jar,
    "icon-good-cracked-locket": cracked_locket,
    "icon-good-deepmark-key": deepmark_key,
    "icon-good-elf-letter": elf_letter,
    "icon-good-frostveil": frostveil,
    "icon-good-homeward-pin": homeward_pin,
    "icon-good-hush-lantern": hush_lantern,
    "icon-good-old-boot": old_boot,
    "icon-good-old-tools": old_tools,
    "icon-good-paper-lantern": paper_lantern,
    "icon-good-pocket-coin": pocket_coin,
    "icon-good-promise-token": promise_token,
    "icon-good-rolling-pin": rolling_pin,
    "icon-good-sodden-rope": sodden_rope,
    "icon-good-warm-ember": warm_ember,
    "icon-good-warp-totem-beach": warp_totem_beach,
    "icon-good-whirligig": whirligig,
}


def build():
    return {n: np.asarray(f(), np.uint8) for n, f in DRAW.items()}


def paste(built):
    """Write the built cells into art/items/items-misc.png in place on the `home` palette."""
    with open(SHEET_JSON) as f:
        names = json.load(f)["names"]
    pal = px.variant_palette("home")
    sheet = np.array(Image.open(SHEET).convert("RGBA"))
    cols = sheet.shape[1] // 16
    for n, a in built.items():
        k = names.index(n)
        x, y = (k % cols) * 16, (k // cols) * 16
        sheet[y:y + 16, x:x + 16] = px.to_rgba(a, pal)
    Image.fromarray(sheet, "RGBA").save(SHEET, optimize=False)


if __name__ == "__main__":
    built = build()
    assert len(built) == 23, len(built)
    if "--write" in sys.argv:
        # FROZEN since the shape pass (IR11b, 2026-12-08): the PNGs carry it; no --force.
        sys.exit("draw_misc is FROZEN: the misc PNGs carry the shape pass (IR11b) and are edited with px")
        for n, a in built.items():
            px.write_indexed(a, os.path.join(OUT, n + ".png"))
        paste(built)
        print("wrote", len(built), "icons; pasted into items-misc.png")
    else:
        print("built", len(built), "(no --write)")
