"""IR15a4 style match (note 115): the 25 placed machines given the redrawn item icons' finish.
Reads each PNG as it stood at BASE (the IR15a3 commit, so a rerun gives the same result), then:

1. moves each machine's ramps onto the icons' clean ramps and lifts the lit faces (RAMPS, with
   per machine overrides in OVERRIDE): wood onto `hair` (the tool handles' orange brown), frames
   onto `hair`, iron onto the brighter `silver` steps, brick onto `fruit`, wicker onto `hair`;
2. rounds the silhouette's hard box corners (an outer corner pixel of a block 3 px or more each
   way is cleared);
3. adds a rim light: a face pixel just inside the outline on the top or left silhouette edge goes
   one step up its ramp;
4. applies the hand edits in HAND (named (ramp, step) values at named (x, y) pixels; None clears):
   one crisp cream shine per machine, and the busy machines merged into one bold shape and one
   detail.

It writes art-source/placed-machines/<name>.png in place, pastes all 25 cells into
art/placed/placed-machines.png (index 0 transparent) and renders the review
art-source/build/review/ir15a4-machines-3x.png. The PNGs stay the source (draw_machines.py is
FROZEN).

    python3 art-source/placed-machines/redraw/hand_ir15a4.py
"""
import io
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import draw_machines as dm  # noqa: E402

px, I = dm.px, dm.I
NAME = {v: k for k, v in px.INDEX_OF.items()}
BASE = "3715668d"
REVIEW = os.path.join(dm.ROOT, "art-source", "build", "review", "ir15a4-machines-3x.png")
GRASS = (120, 140, 70, 255)

# (ramp, step) -> (ramp, step) for every machine unless overridden
RAMPS = {
    **{("siding", s): ("hair", t) for s, t in
       {0: 0, 1: 0, 2: 2, 3: 3, 4: 4, 5: 5, 6: 5, 7: 5}.items()},
    **{("post", s): ("hair", t) for s, t in {0: 0, 1: 1, 2: 2, 3: 4, 4: 5}.items()},
    **{("silver", s): ("silver", t) for s, t in {0: 0, 1: 1, 2: 2, 3: 4, 4: 5}.items()},
    **{("stone", s): ("stone", t) for s, t in {0: 0, 1: 1, 2: 2, 3: 3, 4: 4}.items()},
    **{("roof", s): ("fruit", t) for s, t in {0: 0, 1: 1, 2: 2, 3: 3, 4: 4}.items()},
    **{("thatch", s): ("hair", t) for s, t in
       {0: 0, 1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5}.items()},
    **{("sage", s): ("sage", t) for s, t in {0: 0, 1: 1, 2: 2, 3: 3, 4: 4}.items()},
}
# per machine: extra (ramp, step) maps, applied over RAMPS
OVERRIDE = {
    # the pale hive stays pale: a light wood on the cream steps
    "machine-bee-house": {("siding", 2): ("hair", 3), ("siding", 3): ("hair", 4),
                          ("siding", 4): ("cream", 2), ("siding", 5): ("cream", 3),
                          ("siding", 6): ("cream", 4)},
    # brick mortar a clear step darker than the brick face
    "machine-furnace": {("roof", 2): ("fruit", 1)},
    # the recycler's dark iron bin lifted a step so its lit face reads
    "machine-recycler": {("silver", 1): ("silver", 2), ("silver", 2): ("silver", 3),
                         ("silver", 3): ("silver", 4), ("silver", 4): ("silver", 5)},
}
TOP = {r: max(s for rr, s in px.INDEX_OF if rr == r) for r, _ in px.INDEX_OF}
NO_RIM = {"machine-ready"}

def row(y, x0, x1):
    return [(x, y) for x in range(x0, x1 + 1)]


def col(x, y0, y1):
    return [(x, y) for y in range(y0, y1 + 1)]


# hand edits per machine: list of ((ramp, step) or None, [(x, y), ...])
HAND = {
    # one crisp cream shine on each main shape's lit corner, and small form fixes
    "garden-pot-placed": [(("cream", 4), [(4, 7)]), (("amber", 4), [(4, 9), (5, 12)])],
    "machine-bee-house": [(("cream", 4), [(7, 2)]), (("hair", 4), col(2, 8, 12)),
                          (("hair", 2), col(13, 8, 12))],
    "machine-cask": [(("cream", 4), [(3, 5), (2, 6)])],
    "machine-cheese-press": [
        (("cream", 4), [(2, 4), (3, 4)]),
        (("silver", 0), [(4, 0), (11, 0), (4, 1), (11, 1)]),
        (("silver", 5), row(0, 5, 10)), (("silver", 2), row(1, 5, 10)),
        (("silver", 4), col(7, 2, 7)), (("silver", 1), col(8, 2, 7))],
    "machine-dye-vat": [(("cream", 4), [(2, 6)])],
    "machine-furnace": [(("cream", 4), [(3, 3), (4, 3)])],
    "machine-mayonnaise-machine": [(("cream", 4), [(5, 4)])],
    "machine-recycler": [(("cream", 4), [(2, 4), (3, 4)])],
    "machine-seed-maker": [(("cream", 4), [(4, 4)])],
    "sprinkler-quality-sprinkler": [(("cream", 4), [(3, 6)])],
    "sprinkler-sprinkler": [(("cream", 4), [(6, 7)]), (("amber", 3), col(7, 6, 13)),
                            (("amber", 1), col(8, 6, 13))],
    "tapper-on-tree-heavy": [(("cream", 4), [(7, 4)])],
    "machine-crystalarium": [(("silver", 5), [(3, 12)]), (("silver", 4), row(12, 4, 12)),
                             (("silver", 3), row(13, 4, 12))],
    # busy machines merged: one bold shape and one detail
    "machine-geode-crusher": [
        (("cream", 4), [(2, 2)]),
        (("silver", 0), row(12, 4, 10) + [(5, 11), (7, 11), (9, 11)]),
        (("silver", 5), [(4, 11), (6, 11), (8, 11), (10, 11)])],
    "machine-loom": [
        (("cream", 4), [(2, 2)]),
        (("hair", 4), col(3, 4, 6)), (("hair", 2), col(12, 4, 6))],
    "machine-worm-bin": [
        (None, row(7, 4, 11)), (None, [(4, 8)]),
        (("soil", 0), row(8, 4, 12) + row(7, 6, 10)), (("soil", 3), row(8, 5, 6)),
        (("soil", 2), row(8, 10, 11) + [(7, 7)]),
        (("cloth", 5), [(5, 8), (8, 7)]), (("cloth", 4), [(6, 8), (9, 7)]),
        (("cloth", 3), [(7, 8), (10, 8)]),
        (("cream", 4), [(2, 10), (3, 10)])],
}
# machines cleared and redrawn whole: name -> function returning a 16 by 16 index array
WHOLE = {}


def shade(mask, ramp, cx, cy, cuts, k=1.0, steps=(4, 3, 2, 1)):
    """Fill mask with ramp steps lit from the top left (d below each cut picks the next step),
    outlined in the ramp's step 0 where the mask meets empty."""
    a = np.zeros((16, 16), np.uint8)
    for x, y in mask:
        d = (x - cx) + (y - cy) * k
        a[y, x] = I(ramp, next((st for st, c in zip(steps, cuts) if d < c), steps[-1]))
    for x, y in mask:
        if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = I(ramp, 0)
    return a


def ellipse(cx, cy, rx, ry):
    return {(x, y) for x in range(16) for y in range(16)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def base(name):
    raw = subprocess.check_output(
        ["git", "-C", dm.ROOT, "show",
         f"{BASE}:art-source/placed-machines/{name}.png"])
    return np.array(Image.open(io.BytesIO(raw)), np.uint8)


def remap(a, name):
    m = {**RAMPS, **OVERRIDE.get(name, {})}
    out = a.copy()
    for y in range(16):
        for x in range(16):
            if a[y, x]:
                k = NAME[a[y, x]]
                if k in m:
                    out[y, x] = I(*m[k])
    return out


def round_corners(a):
    """Clear an outer corner pixel of a block at least 3 px each way."""
    o = a > 0
    out = a.copy()

    def on(x, y):
        return 0 <= x < 16 and 0 <= y < 16 and o[y, x]

    for y in range(16):
        for x in range(16):
            if not o[y, x]:
                continue
            for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                if on(x - dx, y) or on(x, y - dy) or on(x - dx, y - dy):
                    continue
                if all(on(x + dx * i, y) and on(x, y + dy * i) for i in (1, 2)) and \
                        on(x + dx, y + dy):
                    out[y, x] = 0
    return out


def rim(a):
    """A face pixel just inside the outline on a top or left silhouette edge goes one step up."""
    o = a > 0
    out = a.copy()

    def empty(x, y):
        return not (0 <= x < 16 and 0 <= y < 16) or not o[y, x]

    for y in range(16):
        for x in range(16):
            if not o[y, x]:
                continue
            r, s = NAME[a[y, x]]
            if s == 0:
                continue
            for dx, dy in ((-1, 0), (0, -1)):
                nx, ny = x + dx, y + dy
                if empty(nx, ny) or not empty(nx + dx, ny + dy):
                    continue
                nr, ns = NAME[a[ny, nx]]
                if ns == 0 and s < TOP[r] and s >= 2:
                    out[y, x] = I(r, s + 1)
                    break
    return out


def hand(a, edits):
    for c, pts in edits:
        for x, y in pts:
            a[y, x] = 0 if c is None else I(*c)
    return a


def cells(im, n):
    cols = im.size[0] // 16
    return [im.crop(((k % cols) * 16, (k // cols) * 16, (k % cols) * 16 + 16,
                     (k // cols) * 16 + 16)) for k in range(n)]


def sheet_cells(path_or_bytes, js):
    with open(os.path.join(dm.ROOT, js)) as f:
        names = json.load(f)["names"]
    im = Image.open(path_or_bytes).convert("RGBA")
    return dict(zip(names, cells(im, len(names))))


ICON_ROW = (("art/items/items-tools.png", 10), ("art/items/items-artifacts.png", 6))
MACHINE_ROW = ("machine-cask", "machine-charcoal-kiln", "machine-cheese-press",
               "machine-crystalarium", "machine-furnace", "machine-keg", "machine-loom",
               "machine-preserves-jar", "machine-recycler", "sprinkler-quality-sprinkler",
               "machine-bee-house", "garden-pot-placed", "machine-oil-maker", "machine-dye-vat",
               "shellfish-pot", "tapper-on-tree-heavy")


def review(order):
    icons = []
    for sheet, k in ICON_ROW:
        icons += list(sheet_cells(os.path.join(dm.ROOT, sheet), sheet[:-4] + ".json").values())[:k]
    new = sheet_cells(dm.SHEET, "art/placed/placed-machines.json")
    raw = subprocess.check_output(["git", "-C", dm.ROOT, "show",
                                   "HEAD:art/placed/placed-machines.png"])
    old = sheet_cells(io.BytesIO(raw), "art/placed/placed-machines.json")
    n = len(order)
    W = max(6 + 16 * 100, 6 + n * 52)
    H = 6 + 2 * 100 + 2 * 52 + 30
    im = Image.new("RGBA", (W, H), GRASS)
    for i, c in enumerate(icons):
        im.alpha_composite(c.resize((96, 96), Image.NEAREST), (6 + i * 100, 6))
    for i, name in enumerate(MACHINE_ROW):
        im.alpha_composite(new[name].resize((96, 96), Image.NEAREST), (6 + i * 100, 106))
    y = 6 + 200
    for k, name in enumerate(order):
        im.alpha_composite(old[name].resize((48, 48), Image.NEAREST), (6 + k * 52, y))
        im.alpha_composite(new[name].resize((48, 48), Image.NEAREST), (6 + k * 52, y + 52))
    y += 104 + 7
    for k, name in enumerate(order):
        im.alpha_composite(new[name], (6 + k * 20, y))
    for i, c in enumerate(icons):
        im.alpha_composite(c, (6 + (n + 1) * 20 + i * 20, y))
    im.save(REVIEW)
    print("review", REVIEW)


def put(a, edits):
    return hand(a, edits)


def charcoal_kiln():
    """One smooth dark stone dome (lit top left, a soft gradient), a short vent on top, one
    arched mouth of glowing coals; one cream shine on the dome's lit shoulder."""
    dome = {(x, y) for x, y in ellipse(7.5, 12.5, 7.0, 9.0) if 3 <= y <= 15}
    a = shade(dome, "stone", 7.5, 12.5, (-7, -3, 2), k=0.9, steps=(3, 2, 2, 1))
    vent = rect(6, 1, 9, 3)
    for x, y in vent:
        a[y, x] = I("stone", 0 if x in (6, 9) or y == 1 else 3 if x == 7 else 2)
    put(a, [(("stone", 4), [(7, 1), (8, 1)]), (("stone", 0), [(6, 1), (9, 1)]),
            (None, [(6, 0), (9, 0)])])
    mouth = rect(5, 10, 10, 15) - {(5, 10), (10, 10)}
    for x, y in mouth:
        edge = x in (5, 10) or y == 10 or (x, y) in ((6, 10), (9, 10))
        a[y, x] = I("wall", 0) if edge else I("wall", 2 if y == 11 else 4 if 7 <= x <= 8 and
                                               y >= 13 else 3)
    put(a, [(("wall", 5), [(7, 14), (8, 14)]), (("wall", 0), row(15, 5, 10)),
            (("cream", 4), [(4, 5), (3, 6)]), (("stone", 4), [(5, 4), (2, 7)])])
    return a


def oil_maker():
    """The IR15a3 shape (a round millstone over a low wooden base, a gold drip into a cream cup),
    bolder: a bigger stone, a lit base, a cup clear of the base with a lit rim."""
    a = np.zeros((16, 16), np.uint8)
    cx, cy = 5.5, 6.0
    top = ellipse(cx, cy, 6.0, 3.8)
    side = ellipse(cx, cy + 2, 6.0, 3.8) - top
    stone = {(x, y) for x, y in top | side if y <= 11}
    for x, y in top:
        d = (x - cx) + (y - cy) * 1.4
        a[y, x] = I("stone", 4 if d < -3 else 3 if d < 2 else 2)
    for x, y in side:
        a[y, x] = I("stone", 2 if x < cx - 1 else 1)
    for x, y in stone:
        if any((x + dx, y + dy) not in stone for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = I("stone", 0)
    put(a, [
        (("stone", 0), [(5, 6), (6, 6)]), (("stone", 4), [(5, 7), (6, 7)]),
        (("cream", 4), [(2, 4), (3, 3)]),
        # base x 0 to 10, rows 11 to 15
        (("hair", 0), col(0, 12, 14) + col(10, 12, 14) + row(15, 1, 9) + row(11, 1, 9)),
        (("hair", 5), row(12, 1, 9)), (("hair", 4), row(13, 1, 8)), (("hair", 3), row(14, 1, 8)),
        (("hair", 2), [(9, 13), (9, 14)]),
        # gold drip from the base's right edge into the cup
        (("gold", 4), [(11, 11), (12, 11)]), (("gold", 2), [(12, 12)]),
        # cup x 11 to 15, rows 12 to 15
        (("cream", 0), [(11, 13), (11, 14), (15, 13), (15, 14), (12, 15), (13, 15), (14, 15),
                        (13, 12), (14, 12)]),
        (("gold", 3), [(13, 13), (14, 13)]), (("gold", 4), [(12, 13)]),
        (("cream", 4), [(12, 14)]), (("cream", 3), [(13, 14)]), (("cream", 2), [(14, 14)]),
    ])
    return a


def dehydrator():
    """A tall wooden cabinet (lit top and left, shaded right) with one dark window holding four
    big fruit slices, two orange and two red; one shine on the top's front left corner."""
    a = np.zeros((16, 16), np.uint8)
    for x, y in rect(1, 1, 14, 15) - {(1, 1), (14, 1), (1, 15), (14, 15)}:
        a[y, x] = I("hair", 0 if x in (1, 14) or y in (1, 15) else 5 if y == 2 else
                    4 if y == 3 or x == 2 else 2 if x == 13 else 3)
    put(a, [(("hair", 0), row(4, 2, 13)), (("hair", 5), [(2, 4)]), (("hair", 3), [(13, 4)])])
    for x, y in rect(3, 6, 12, 13):
        a[y, x] = I("hair", 0 if y in (6, 13) or x in (3, 12) else 1)
    for (x0, y0), r in (((4, 7), "amber"), ((8, 7), "fruit"), ((4, 10), "fruit"),
                        ((8, 10), "amber")):
        put(a, [((r, 4), [(x0, y0), (x0 + 1, y0)]), ((r, 3), [(x0, y0 + 1), (x0 + 2, y0)]),
                ((r, 2), [(x0 + 1, y0 + 1), (x0 + 2, y0 + 1)])])
    put(a, [(("cream", 4), [(2, 2), (3, 2)]), (("hair", 2), row(14, 3, 12))])
    return a


def keg():
    """An upright barrel that bulges (13 px at the ends, 15 at the middle) with close vertical
    staves (alternating light and mid columns over a soft left to right gradient), a lit oval
    lid, two iron bands lit on the left, a copper tap on the front and one cream shine."""
    a = np.zeros((16, 16), np.uint8)
    half = {2: 5.5, 3: 6, 4: 6.5, 5: 6.5, 6: 7, 7: 7, 8: 7, 9: 7, 10: 7, 11: 6.5, 12: 6.5, 13: 6,
            14: 5.5}
    body = {(x, y) for y, h in half.items() for x in range(16) if abs(x + 0.5 - 8) <= h}
    grad = (5, 5, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 2, 1)
    for x, y in body:
        x0 = min(xx for xx, yy in body if yy == y)
        x1 = max(xx for xx, yy in body if yy == y)
        t = (x - x0) / max(1, x1 - x0)
        st = grad[min(len(grad) - 1, int(t * len(grad)))]
        if x % 2 == 0 and st >= 4:
            st -= 1  # the stave seams, on the lit half only
        a[y, x] = I("hair", st)
    for x, y in body:
        if any((x + dx, y + dy) not in body for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            a[y, x] = I("hair", 0)
    # the lid: an oval in rows 1 to 3, lit on the left
    put(a, [(None, [(3, 2), (12, 2)]),
            (("hair", 0), row(1, 5, 10) + [(4, 2), (11, 2), (3, 3), (12, 3)]),
            (("hair", 5), row(2, 5, 8) + [(4, 3)]), (("hair", 4), row(2, 9, 10) + row(3, 5, 9)),
            (("hair", 3), row(3, 10, 11)), (("hair", 0), row(4, 4, 11))])
    for y in (5, 12):  # two iron bands across the body
        xs = sorted(x for x, yy in body if yy == y)
        for x in xs[1:-1]:
            t = (x - xs[0]) / (xs[-1] - xs[0])
            a[y, x] = I("silver", 5 if t < 0.25 else 4 if t < 0.55 else 2 if t < 0.8 else 1)
    # the copper tap on the front, with a downturned spout
    put(a, [(("gold", 4), [(6, 8)]), (("gold", 3), [(7, 8)]), (("gold", 2), [(8, 8)]),
            (("hair", 0), [(9, 8), (6, 9), (8, 9), (7, 11)]),
            (("gold", 2), [(7, 9)]), (("gold", 1), [(7, 10)]),
            (("cream", 4), [(3, 6), (3, 7)])])
    return a


WHOLE.update({"machine-keg": keg, "machine-charcoal-kiln": charcoal_kiln,
              "machine-oil-maker": oil_maker, "machine-dehydrator": dehydrator})


def main():
    with open(dm.SHEET_JSON) as f:
        order = json.load(f)["names"]
    built = {}
    for name in order:
        if name in WHOLE:
            a = WHOLE[name]()
        else:
            a = remap(base(name), name)
        if name not in NO_RIM and name not in WHOLE:
            a = rim(round_corners(a))
        a = hand(a, HAND.get(name, []))
        px.write_indexed(a, os.path.join(dm.OUT, name + ".png"))
        built[name] = a
    dm.paste(built)
    print("restyled and pasted", len(built), "machines into placed-machines.png")
    review(order)


if __name__ == "__main__":
    sys.exit("record only: since IR15b1 the 17 machines live in placed-machines-tall.png and "
             "placed-machines.png holds 8 cells; this script would break both")
    main()
