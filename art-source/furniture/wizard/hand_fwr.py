"""FWr (note 130): the reviewer pass redraws for the wizard furniture set.

The seeds (`hand_fw.py`, and `hand_fwb.py` with the shape pass redraws) are frozen and the PNGs
are the source. This script keeps the reviewer pass's redraw code in the repo. Every group
starts from the FWb pictures as committed (`FWB`, read with `git show`), so running a group again
gives the same result. It fixes shapes, silhouettes, values and proportions only; the hand
placed texture round comes after.

    python3 art-source/furniture/wizard/hand_fwr.py GROUP [GROUP ...] [--view] [--review]

Groups: see `GROUPS` below.

`--view` writes 8x crops to `FWR_VIEW` (default `art-source/build/review/fwr-crops`).
`--review` writes `art-source/build/review/fwr-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer) and `fwr-before-after.png` (3x, FWb above FWr).
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fw as fw  # noqa: E402
import hand_fwb as fwb  # noqa: E402,F401  (sets the FWb colours on the shared shader)
from hand_fw import fb, px, I  # noqa: E402

ROOT = fw.ROOT
FWB = "ef68684d"  # a commit holding the FWb shape pass pictures
REVIEW_DIR = os.path.join(ROOT, "art-source", "build", "review")
VIEW = os.environ.get("FWR_VIEW", os.path.join(REVIEW_DIR, "fwr-crops"))


def fwbpic(name):
    """The FWb picture `name` as committed, as palette indices."""
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{FWB}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


# ---------------------------------------------------------------- walnut table, 32x48
def _stamp(rows, x, y, w=32, h=48):
    """A letter stamp from the FWb seed (open book, astrolabe) as palette indices."""
    g = fw.canvas(w, h)
    fwb.stamp(g, rows, x, y)
    return fwb.shade(fw.text(g))


def table(turn):
    """Painted straight in palette steps. The FWb table was a walnut block on a walnut floor:
    its top read as a cabinet front. Now a lighter walnut top seen from above with a light rim,
    an overhanging edge over a set back apron, two turned front legs with brass feet and open
    floor between, and a dusky indigo cloth laid corner-on whose front corner falls over the
    edge in folds to a brass tassel."""
    O = I("timber", 0)
    wd = [I("post", 0), I("post", 1), I("post", 2), I("post", 3), I("siding", 4)]
    az = [I("limewash", 0), I("azure", 0), I("azure", 1), I("azure", 2)]
    br = [I("gold", k) for k in range(5)]
    a = np.zeros((48, 32), np.uint8)
    # the top face, rows 13 to 31: outline with clipped corners, a light rim on the back, the
    # left and the front lip, the field a step darker, the right edge in shade
    a[13, 1:31] = O
    a[14:34, 0] = O
    a[14:34, 31] = O
    a[14:31, 1:31] = wd[3]
    a[14, 1:31] = wd[4]
    a[15:31, 1] = wd[4]
    a[15:31, 30] = wd[2]
    a[15, 2:30] = wd[3]
    a[16:30, 2] = wd[3]
    a[30, 1:31] = wd[4]           # the front lip catching the light
    # the edge's thickness, rows 31 to 33
    a[31, 1:31] = wd[2]
    a[32, 1:31] = wd[1]
    a[31:33, 1] = wd[3]
    a[33, 1:31] = O
    a[13, 0] = a[13, 31] = 0
    # the apron, set back under the overhang
    a[34:37, 3] = O
    a[34:37, 28] = O
    a[34:36, 4:28] = wd[1]
    a[34, 4:28] = wd[0]           # in the top's shadow
    a[36, 4:28] = O
    # two turned front legs: (row, interior half width) down from the apron
    prof = [(37, 1), (38, 0), (39, 1), (40, 1), (41, 1), (42, 0), (43, 0), (44, 1), (45, 0)]
    for cx in (6, 25):
        a[34:37, cx - 2] = O
        a[34:37, cx + 2] = O
        a[34:36, cx - 1:cx + 2] = [wd[4], wd[3], wd[2]]
        for y, hw in prof:
            a[y, cx - hw - 1] = O
            a[y, cx + hw + 1] = O
            a[y, cx - hw:cx + hw + 1] = wd[3]
            if hw:
                a[y, cx - 1] = wd[4]
                a[y, cx + 1] = wd[2]
        a[46, cx - 2:cx + 3] = [O, br[3], br[2], br[1], O]     # a brass foot
        a[47, cx - 2:cx + 3] = O
        a[46, cx - 2] = a[46, cx + 2] = O
    # the cloth: a runner laid from the back rim to the front, bulging over the lit front lip
    # and hanging to a point with a brass tassel
    cx = 19 if turn == 0 else 12
    cm = np.zeros((48, 32), bool)
    cm[14:31, cx - 6:cx + 7] = True
    cm[30:39, cx - 7:cx + 8] = True
    for y in range(39, 43):
        k = 7 - (y - 38) * 2
        cm[y, cx - k:cx + k + 1] = True
    for y in range(48):
        for x in range(32):
            if not cm[y, x]:
                continue
            edge = any(not (0 <= y + dy < 48 and 0 <= x + dx < 32 and cm[y + dy, x + dx])
                       for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge and y > 13:
                a[y, x] = O
            elif y < 30:
                a[y, x] = az[2]
            elif y < 33:
                a[y, x] = az[3]       # the cloth rounding over the lit front lip
            else:
                a[y, x] = az[1]
    a[14:30, cx - 5] = az[3]          # its lit left edge lying on the top
    a[14:30, cx + 5] = az[1]
    a[13, cx - 6:cx + 7] = O
    for fx, top in ((cx - 4, 34), (cx + 3, 34), (cx - 1, 35)):   # folds in the hanging part
        for y in range(top, 41):
            if cm[y, fx] and a[y, fx] == az[1]:
                a[y, fx] = az[0]
                if a[y, fx - 1] == az[1]:
                    a[y, fx - 1] = az[2]
    for x in range(32):               # a brass hem along the hanging edge
        ys = [y for y in range(33, 42) if cm[y, x] and a[y, x] != O]
        if ys:
            a[max(ys), x] = br[2]
    a[42, cx] = O                      # the tassel
    a[42:44, cx - 1:cx + 2] = [[O, br[3], O], [O, br[2], O]]
    a[44, cx - 1:cx + 2] = [0, O, 0]
    for x, y in ((cx - 3, 26), (cx + 2, 22), (cx + 2, 36)):   # a few twinkles kept
        a[y, x] = I("cream", 4)
        a[y, x + 1] = br[2]
    # the things on it, from the FWb seed stamps
    if turn == 0:
        stamps = [(fwb.OPEN_BOOK, 2, 16), (fwb.ASTROLABE, cx - 3, 15)]
    else:
        stamps = [(fwb.ASTROLABE, cx - 3, 15), (fwb.OPEN_BOOK, 20, 17)]
    for rows, x, y in stamps:
        s = _stamp(rows, x, y)
        a[s > 0] = s[s > 0]
    if turn == 0:                     # a closed book on the bare walnut
        a[26:29, 3:10] = O
        a[27, 4:9] = I("crop", 3)
        a[26, 4:9] = I("crop", 4)
        a[28, 4:9] = I("crop", 1)
    return a


def tables():
    return {f"brass-table-{t}": table(t) for t in (0, 1)}


# ---------------------------------------------------------------- chairs, walnut
def chairs():
    """The chairs' walnut was the floor's own ramp, so their legs and rails vanished into the
    boards. Moved to the table's lighter, greyer walnut, step for step."""
    step = {I("soil", 1): I("post", 1), I("soil", 2): I("post", 2), I("soil", 3): I("post", 3),
            I("soil", 4): I("siding", 4)}
    out = {}
    for t in range(3):
        a = fwbpic(f"starry-chair-{t}").copy()
        b = a.copy()
        for k, v in step.items():
            b[a == k] = v
        out[f"starry-chair-{t}"] = b
    return out


GROUPS = {"table": tables, "chairs": chairs}
CHANGED = ("brass-table-0", "brass-table-1", "starry-chair-0", "starry-chair-1",
           "starry-chair-2")


# ---------------------------------------------------------------- review pictures
def rgba(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def floor_tile(out, width, height):
    """The wizard room's walnut board floor."""
    pal = px.variant_palette("home")
    for y in range(height):
        for x in range(width):
            seam = y % 8 == 7
            k = 1 if seam else (2 if (x // 32 + y // 8) % 2 else 3)
            out.putpixel((x, y), (*pal[I("soil", k)][:3], 255))


def view(arrs):
    os.makedirs(VIEW, exist_ok=True)
    for n, a in arrs.items():
        im = Image.new("RGBA", (a.shape[1], a.shape[0]))
        floor_tile(im, a.shape[1], a.shape[0])
        im.alpha_composite(rgba(a))
        big(im, 8).save(os.path.join(VIEW, n + ".png"))


def floor_strip(built, names, width):
    """The pictures `names` standing on the wizard floor, ground shadow under each, a human and
    a Brimmer at the left for size."""
    import review_shadow as rs
    out = Image.new("RGBA", (width, 96))
    floor_tile(out, width, 96)
    human = fb.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt",
                                  "boots", "hair-short-front"])
    brim = fb.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                    "boots", "hair-curls-short-front"])
    x = 6
    for n in ["human", "brimmer"] + names:
        im = human if n == "human" else brim if n == "brimmer" else rgba(built[n])
        flat = "rug" in n
        if not flat:
            size = rs.figure_size() if n in ("human", "brimmer") else rs.prop_size(im.width)
            rs.under(out, x + im.width / 2, 90, size, "dirt", 1)
        out.alpha_composite(im, (x, 90 - im.height if not flat else 92 - im.height))
        x += im.width + 4
    return out


def review(built):
    unlit, lit = fw.room(built, False), fw.room(built, True)
    stand = list(fw.NAMES)
    half = len(stand) // 2 + 1
    rows = [[big(unlit, 3), big(lit, 3)]]
    for part in (stand[:half], stand[half:]):
        rows.append([big(floor_strip(built, part, 420), 3)])
    pad = 12
    W = max(sum(p.width + pad for p in r) + pad for r in rows)
    H = sum(max(p.height for p in r) + pad for r in rows) + pad
    out = Image.new("RGBA", (W, H), (50, 46, 44, 255))
    y = pad
    for r in rows:
        x = pad
        for p in r:
            out.alpha_composite(p, (x, y))
            x += p.width + pad
        y += max(p.height for p in r) + pad
    os.makedirs(REVIEW_DIR, exist_ok=True)
    out.save(os.path.join(REVIEW_DIR, "fwr-room.png"))
    if CHANGED:
        before = {n: fwbpic(n) for n in fw.NAMES}
        wid = sum(before[n].shape[1] + 4 for n in CHANGED) + 50
        strips = [floor_strip(before, list(CHANGED), wid), floor_strip(built, list(CHANGED), wid)]
        ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
        ba.alpha_composite(big(strips[0], 3), (12, 12))
        ba.alpha_composite(big(strips[1], 3), (12, 24 + 288))
        ba.save(os.path.join(REVIEW_DIR, "fwr-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fwr-room.png"), "and fwr-before-after.png")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        built = GROUPS[grp]()
        for n, a in built.items():
            assert n in fw.NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a.astype(old.dtype), os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(built)
    if "--view-all" in sys.argv:
        view({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fw.NAMES})
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fw.NAMES})


if __name__ == "__main__":
    main()
