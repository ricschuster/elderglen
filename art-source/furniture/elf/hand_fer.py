"""FEr (note 130): the reviewer pass redraws for the elf furniture set.

The seed (`hand_fe.py`) is frozen and the PNGs are the source. This script keeps the reviewer
pass's redraw code in the repo. Every group starts from the FEb shape pass pictures as committed
(`FEB`, read with `git show`), so running a group again gives the same result. It fixes shapes,
silhouettes, values and proportions only; the hand placed texture round comes after.

    python3 art-source/furniture/elf/hand_fer.py GROUP [GROUP ...] [--view] [--view-all] [--review]

Groups: see `GROUPS` and the docstring of each group's function.

`--view` writes 8x crops on the elf floor to `FER_VIEW` (default
`art-source/build/review/fer-crops`); `--view-all` does so for every picture on disk.
`--review` writes `art-source/build/review/fer-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer, the ground shadow under each standing sprite) and
`fer-before-after.png` (3x, FEb above FEr, the changed pictures).
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fe as fe  # noqa: E402
import hand_feb  # noqa: E402,F401  (sets the FEb ash tones on the seed's key)
from hand_fe import px, I  # noqa: E402

ROOT = fe.ROOT
FEB = "b92c9638"  # the commit holding the FEb shape pass pictures
REVIEW_DIR = os.path.join(ROOT, "art-source", "build", "review")
VIEW = os.environ.get("FER_VIEW", os.path.join(REVIEW_DIR, "fer-crops"))


def feb(name):
    """The FEb picture `name` as committed, as palette indices."""
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{FEB}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def K(ch):
    """The palette index of a seed key letter (FEb tones)."""
    return I(*fe.KEY[ch])


# ---------------------------------------------------------------- curved table, both turns
def flood(a, seed):
    """The pixels joined to `seed` without crossing the outline or transparency."""
    O = K("O")
    m = np.zeros(a.shape, bool)
    stack = [seed]
    while stack:
        y, x = stack.pop()
        if not (0 <= y < a.shape[0] and 0 <= x < a.shape[1]) or m[y, x] or a[y, x] in (0, O):
            continue
        m[y, x] = True
        stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    return m


def tables():
    """The curved table's top sat on the floor's own tone (bark 6, the floor boards' base), so
    at 1x the disc held only by its outline. The top becomes pale birch, a step lighter than the
    floor: ash lit and base to limewash 5, highlight to limewash 6, shade to limewash 4, the knot
    and the turned lip to limewash 3. Rings stay where they are for the hand draw round."""
    to = {K("5"): I("limewash", 6), K("4"): I("limewash", 5), K("3"): I("limewash", 5),
          K("2"): I("limewash", 4), K("1"): I("limewash", 3), K("0"): I("limewash", 3)}
    out = {}
    for t in (0, 1):
        a = feb(f"curved-table-{t}").copy()
        ys, xs = np.nonzero(a[:28] == K("3"))
        m = flood(a, (int(np.median(ys)), int(np.median(xs))))
        for k, v in to.items():
            a[m & (a == k)] = v
        out[f"curved-table-{t}"] = a
    return out


# ---------------------------------------------------------------- grown bed, turn 1
def bed():
    """Turn 1 read as a cupboard with green doors: the turned-back sheet was a pale stripe held
    between two outlines, which split the cover into panels down its whole depth, and an outline
    row cut the top from the front fall like a plinth. The stripe goes (the cover runs whole from
    the pillow to the foot) and the cover rolls over the near edge: a lit roll row in place of
    the outline, so the top flows into the fall as cloth."""
    a = feb("grown-bed-1").copy()
    for y in range(12, 37):
        a[y, 14:18] = [K("j"), K("i"), K("i"), K("i")]
    a[12, 14:18] = K("j")
    for y in range(31, 37):       # the cover's shade towards the foot carries across
        a[y, 16:18] = K("h")
    a[37, 7:27] = K("j")
    return {"grown-bed-1": a}


# ---------------------------------------------------------------- grown chair, turn 2
def chair():
    """The back view's branches knotted together where they met the seat, rows 16 to 23, and the
    dark middle branch split the reed seat seen through the back. Redrawn clean: the reed seat
    whole between the two posts, one lit rail across where the back meets the seat, legs as
    they were."""
    a = feb("grown-chair-2").copy()
    rows = {
        16: "..O4O" + "OOOOOO" + "O4O..",
        17: "..O4O" + "988888" + "O4O..",
        18: "..O4O" + "887888" + "O4O..",
        19: "..O2O" + "777776" + "O2O..",
        20: ".OOOOOOOOOOOOOO.",
        21: ".O544444444421O.",
        22: ".O222222222211O.",
        23: ".OOOOOOOOOOOOOO.",
    }
    for y, r in rows.items():
        assert len(r) == 16, (y, r)
        a[y] = [0 if c == "." else K(c) for c in r]
    return {"grown-chair-2": a}


# ---------------------------------------------------------------- window bench, turn 1
def bench():
    """Turn 1 read as a narrow cabinet: the cushions sat in a dark frame, a double outline and a
    shaded rail between the seat and the back down the whole length. The inner outline and the
    rail become a strip of lit reed seat, and the gap between the cushions shows the reed too,
    so the seat reads as a light surface the cushions lie on."""
    a = feb("window-bench-1").copy()
    for y in range(13, 40):
        if a[y, 11] == K("O"):
            a[y, 11] = K("7")
        if a[y, 10] in (K("1"), K("2")):
            a[y, 10] = K("8")
    for y in (25, 26):
        a[y, 2:10] = [K(c) for c in "48888887"]
    return {"window-bench-1": a}


GROUPS = {"table": tables, "bed": bed, "chair": chair, "bench": bench}
CHANGED = ("curved-table-0", "curved-table-1", "grown-bed-1", "grown-chair-2", "window-bench-1")


# ---------------------------------------------------------------- review pictures
def rgba(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def floor(width, height):
    """The elf room's pale ash board floor."""
    pal = px.variant_palette("home")
    col = {k: tuple(pal[K(k)]) for k in "234"}
    out = Image.new("RGBA", (width, height))
    for y in range(height):
        for x in range(width):
            board = y // 5
            seam = y % 5 == 4 or (x + board * 29) % 52 == 0
            c = col["2"] if seam else (col["4"] if y % 5 == 0 else col["3"])
            out.putpixel((x, y), (*c, 255))
    return out


def view(arrs):
    os.makedirs(VIEW, exist_ok=True)
    for n, a in arrs.items():
        im = floor(a.shape[1], a.shape[0])
        im.alpha_composite(rgba(a))
        big(im, 8).save(os.path.join(VIEW, n + ".png"))


def floor_strip(built, names, width):
    """The pictures `names` standing on the elf floor, ground shadow under each, a human and a
    Brimmer at the left for size."""
    import review_shadow as rs
    out = floor(width, 96)
    human = fe.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt",
                                  "boots", "hair-short-front"])
    brim = fe.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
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
    unlit, lit = fe.room(built, False), fe.room(built, True)
    names = list(fe.NAMES)
    half = len(names) // 2 + 1
    rows = [[big(unlit, 3), big(lit, 3)]]
    for part in (names[:half], names[half:]):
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
    out.save(os.path.join(REVIEW_DIR, "fer-room.png"))
    if CHANGED:
        before = {n: feb(n) for n in fe.NAMES}
        wid = sum(before[n].shape[1] + 4 for n in CHANGED) + 50
        strips = [floor_strip(before, list(CHANGED), wid), floor_strip(built, list(CHANGED), wid)]
        ba = Image.new("RGBA", (wid * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
        ba.alpha_composite(big(strips[0], 3), (12, 12))
        ba.alpha_composite(big(strips[1], 3), (12, 24 + 288))
        ba.save(os.path.join(REVIEW_DIR, "fer-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fer-room.png"), "and fer-before-after.png")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        built = GROUPS[grp]()
        for n, a in built.items():
            assert n in fe.NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a.astype(old.dtype), os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(built)
    if "--view-all" in sys.argv:
        view({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fe.NAMES})
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fe.NAMES})


if __name__ == "__main__":
    main()
