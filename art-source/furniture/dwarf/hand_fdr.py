"""FDr (note 130): the reviewer pass redraws for the dwarf furniture set.

The seed (`hand_fd.py`) is frozen and the PNGs are the source. This script keeps the reviewer
pass's redraw code in the repo. Every group starts from the FDb shape pass pictures as committed
(`FDB`, read with `git show`), so running a group again gives the same result. It fixes shapes,
silhouettes, values and proportions only; the hand placed texture round comes after.

    python3 art-source/furniture/dwarf/hand_fdr.py GROUP [GROUP ...] [--view] [--review]

Groups:

- table: the slab table, both turns, redrawn as a table: a thick lit stone slab seen from
  above, a slate front edge with an iron band, squat square legs with open floor between and
  short back legs behind (it read as a chest of drawers and as a wardrobe);
- lamp: the wall lamp's unlit lantern gets a dark glass pane with a candle stub inside (its
  solid iron body read as a hanging blade).

`--view` writes 8x crops to `FDR_VIEW` (default `art-source/build/review/fdr-crops`).
`--review` writes `art-source/build/review/fdr-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer) and `fdr-before-after.png` (3x, FDb above FDr).
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fd as fd  # noqa: E402  (sets the dwarf materials on the shared shader)
from hand_fd import px, I, canvas, text, shade, box, fill, slab, rune  # noqa: E402

fb = fd.fb
ROOT = fd.ROOT
FDB = "5152365a"  # the commit holding the FDb shape pass pictures
REVIEW_DIR = os.path.join(ROOT, "art-source", "build", "review")
VIEW = os.environ.get("FDR_VIEW", os.path.join(REVIEW_DIR, "fdr-crops"))


def fdb(name):
    """The FDb picture `name` as committed, as palette indices."""
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{FDB}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


# ---------------------------------------------------------------- slab table, 32x48
def table(turn):
    """Painted straight in palette steps: the seed shader darkens a big flat part in its
    middle, and the top face has to stay the lightest thing on the table."""
    O = I("timber", 0)
    st = [I("stone", k) for k in range(5)]
    a = np.zeros((48, 32), np.uint8)
    # the slab's top face, rows 15 to 32: plain and lit, the light edge at the top left and the
    # front lip catching the light where the top turns down into the front face
    a[15, 1:31] = O
    a[16:33, 0] = O
    a[16:33, 31] = O
    a[16:32, 1:31] = st[3]
    a[16, 1:31] = st[4]
    a[16:32, 1] = st[4]
    a[17:32, 30] = st[2]
    a[32, 1:31] = st[4]
    # the thick front face, rows 33 to 37, in shade
    a[33:38, 0] = O
    a[33:38, 31] = O
    a[33:37, 1:31] = st[2]
    a[33:37, 1] = st[3]
    a[37, 1:31] = st[1]
    a[38, 0:32] = O
    a[38, 0] = a[38, 31] = 0
    a[37, 0] = a[37, 31] = O
    iron = [I("silver", k) for k in range(5)]
    if turn == 0:                 # a rune plate in the front face's middle
        a[33:38, 12:20] = O
        a[34:37, 13:19] = iron[2]
        a[34, 13:19] = iron[3]
        a[34:37, 15] = I("timber", 1)
        a[35, 16] = I("timber", 1)
        a[36, 17] = I("timber", 1)
        a[35, 13] = a[35, 18] = I("gold", 3)
    else:                         # turned: iron corner straps over the slab's two front corners
        for x0 in (1, 27):
            a[33:38, x0:x0 + 4] = iron[2]
            a[33, x0:x0 + 4] = iron[3]
            a[37, x0:x0 + 4] = iron[1]
            a[35, x0 + 1] = I("gold", 3)
    # the back legs, short and in shade, seen through the open space under the slab
    for x0 in (8, 21):
        a[39:43, x0] = O
        a[39:43, x0 + 2] = O
        a[39:42, x0 + 1] = st[1]
        a[42, x0 + 1] = st[0]
        a[43, x0:x0 + 3] = O
    # the front legs: square stone posts with an iron foot band
    for x0 in (2, 25):
        a[39:47, x0] = O
        a[39:47, x0 + 4] = O
        a[47, x0:x0 + 5] = O
        a[39:44, x0 + 1] = st[3]
        a[39:44, x0 + 2] = st[2]
        a[39:44, x0 + 3] = st[1]
        a[44:47, x0 + 1:x0 + 4] = iron[2]
        a[44, x0 + 1:x0 + 4] = iron[3]
        a[46, x0 + 1:x0 + 4] = iron[1]
        a[45, x0 + 2] = I("gold", 3)
    return a


def tables():
    return {f"slab-table-{t}": table(t) for t in (0, 1)}


# ---------------------------------------------------------------- wall lamp, unlit
def lamp():
    a = fdb("dwarf-wall-lamp-0").copy()
    dark, edge = I("glass", 0), I("glass", 1)
    for y in range(3, 11):        # the lantern's pane: dark glass, lit down its left side
        a[y, 7] = edge
        a[y, 8] = dark
    a[3, 7] = I("glass", 2)
    a[7, 7:9] = I("timber", 1)    # the wick
    for y in (8, 9, 10):          # a cream candle stub standing in the lantern
        a[y, 7] = I("cream", 4)
        a[y, 8] = I("cream", 3)
    return {"dwarf-wall-lamp-0": a}


GROUPS = {"table": tables, "lamp": lamp}
CHANGED = ("slab-table-0", "slab-table-1", "dwarf-wall-lamp-0")


# ---------------------------------------------------------------- review pictures
def rgba(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def view(arrs):
    os.makedirs(VIEW, exist_ok=True)
    pal = px.variant_palette("home")
    for n, a in arrs.items():
        im = Image.new("RGBA", (a.shape[1], a.shape[0]), (*pal[I("wool", 3)][:3], 255))
        im.alpha_composite(rgba(a))
        big(im, 8).save(os.path.join(VIEW, n + ".png"))


def floor_strip(built, names, width):
    """The pictures `names` standing on the dwarf room's floor, ground shadow under each, a human
    and a Brimmer at the left for size."""
    import review_shadow as rs
    pal = px.variant_palette("home")
    out = Image.new("RGBA", (width, 96))
    for y in range(96):  # the seed room's floor
        for x in range(width):
            seam = y % 16 == 15 or x % 16 == 15
            c = pal[I("wool", 2 if seam else 3)]
            if not seam and (x + y) % 11 == 0:
                c = pal[I("wool", 4)]
            out.putpixel((x, y), (*c[:3], 255))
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
    unlit, lit = fd.room(built, False), fd.room(built, True)
    stand = list(fd.NAMES)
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
    out.save(os.path.join(REVIEW_DIR, "fdr-room.png"))
    if CHANGED:
        before = {n: fdb(n) for n in fd.NAMES}
        wid = sum(before[n].shape[1] + 4 for n in CHANGED) + 50
        strips = [floor_strip(before, list(CHANGED), wid), floor_strip(built, list(CHANGED), wid)]
        ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
        ba.alpha_composite(big(strips[0], 3), (12, 12))
        ba.alpha_composite(big(strips[1], 3), (12, 24 + 288))
        ba.save(os.path.join(REVIEW_DIR, "fdr-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fdr-room.png"), "and fdr-before-after.png")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        built = GROUPS[grp]()
        for n, a in built.items():
            assert n in fd.NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a.astype(old.dtype), os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(built)
    if "--view-all" in sys.argv:
        view({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fd.NAMES})
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fd.NAMES})


if __name__ == "__main__":
    main()
