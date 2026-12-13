"""FAr (note 130): the reviewer pass redraws for the human country furniture set.

The seeds (`hand_fa1.py`, `hand_fa2.py`) are frozen and the PNGs are the source. This script
keeps the reviewer pass's redraw code in the repo. Every group starts from the pictures as
committed at `FAB` (read with `git show`), so running a group again gives the same result. It
fixes shapes, silhouettes, values and proportions only; the hand placed texture round comes after.

    python3 art-source/furniture/human/hand_far.py GROUP [GROUP ...] [--view] [--view-all] [--review]

Groups: see `GROUPS` and the docstring of each group's function.

`--view` writes 8x crops on the oak plank floor to `FAR_VIEW` (default
`art-source/build/review/far-crops`); `--view-all` does so for every picture on disk.
`--review` writes `art-source/build/review/far-room.png` (the cottage room unlit and lit, then
every piece and turn on the floor with a human and a Brimmer, the ground shadow under each
standing sprite) and `far-before-after.png` (3x, FAB above FAr, the changed pictures).
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fa1 as fa1  # noqa: E402
import hand_fa2 as fa2  # noqa: E402
from hand_fa2 import px, I  # noqa: E402

ROOT = fa2.ROOT
FAB = "664b4bcb"  # the commit holding the FA2b and FA2c shape pass pictures
REVIEW_DIR = os.path.join(ROOT, "art-source", "build", "review")
VIEW = os.environ.get("FAR_VIEW", os.path.join(REVIEW_DIR, "far-crops"))
NAMES = sorted(n[:-4] for n in os.listdir(HERE) if n.endswith(".png"))


def fab(name):
    """The picture `name` as committed at FAB, as palette indices."""
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{FAB}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def K(ch):
    """The palette index of a FA2 seed key letter."""
    return I(*fa2.KEY[ch])


def F(ch):
    """The palette index of a FA1 seed key letter (oak, bed and desk keys)."""
    return I(*{**fa1.DESK, **fa1.BED}[ch])


def rows(text):
    """A list of picture rows as palette indices (FA1 letters, `.` clear)."""
    return [[0 if c == "." else F(c) for c in r] for r in text]


# ---------------------------------------------------------------- table and desk tops
# Oak lifted two steps on a top seen from above: the base reads as scrubbed pale oak, a clear step
# over the plank floor (siding 2 to 4), while the apron and legs keep the mid and dark oak.
LIFT = {"b": "h", "l": "w", "h": "w", "s": "l", "d": "b"}


def lift(a, y0, y1, x0=0, x1=None):
    """Lift the oak tones in rows y0 to y1 (inclusive); paper, glaze and outline stay."""
    sub = a[y0:y1 + 1, x0:x1]
    src = sub.copy()
    for k, v in LIFT.items():
        sub[src == F(k)] = F(v)


def tables():
    """The farmhouse table's top read as a front face: mid oak planks banded by double dark
    seams (a light row then a dark row), like the drawers of a chest. The top is lifted to
    scrubbed pale oak, each seam is one mid oak line with a soft shade under it, and the front
    lip catches the light; the apron, legs and stretcher keep their darker oak. Turn 1's
    planks run the other way and take the same lift."""
    a = fab("farmhouse-table-0").copy()
    for y in (14, 21, 28):          # the seams: one mid line, the dark row under it softened
        a[y, 1:31] = F("b")
        a[y + 1, 1:31] = F("l")
    lift(a, 8, 34)
    for y in (15, 22, 29):
        a[y, 1:31] = F("h")
    b = fab("farmhouse-table-1").copy()
    lift(b, 8, 34)
    return {"farmhouse-table-0": a, "farmhouse-table-1": b}


def desks():
    """The writing desk's top was mid oak, the floor's own tone, so the paper and ink pot sat
    on a surface that read as a front face. The top is lifted to scrubbed pale oak, the drawer
    apron and legs stay mid and dark, so the desk reads as a top you look down on."""
    a = fab("writing-desk-0").copy()
    lift(a, 6, 17)
    b = fab("writing-desk-1").copy()
    lift(b, 3, 35)
    return {"writing-desk-0": a, "writing-desk-1": b}


# ---------------------------------------------------------------- oak bed, turn 1
def bed():
    """Turn 1 read as a tall cabinet: the headboard ran down the left side as a post column and
    the pillows stood in a row of dark cells beside it. Redrawn by the turned bed rule (note
    130): the bed lies top to bottom seen from above, a low headboard across the top, the two
    pillows of turn 0 under it, the turned down sheet, turn 0's madder quilt with its fold and
    woad stripe, a low foot board across the bottom, and one thin rail down the right side.
    Wood, quilt and pillows are turn 0's own tones and pattern."""
    t0 = fab("oak-bed-0")
    a = np.zeros_like(t0)
    hb = [
        ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",
        "OhhhhhhhhhhllllllllllllllllllbbO",
        "OlllllllllllbbbbbbbbbbbbbbbbbssO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "ObbbbsbbbbbbbbbbbbbbbbbbbbsbbbsO",
        "OssssssssssssssssssssssssssssssO",
        "OddddddddddddddddddddddddddddddO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
    ]
    a[8:16] = rows(hb)
    pillow = [".OOOOOOOOOO.", "OEEEEEEEeeeO", "OEEEEeeeeecO", "OEEeeeeeeccO",
              "OeeeeeeecccO", ".OccccccccO."]
    body = []
    for r in pillow:                 # rows 16 to 21: two pillows on the shaded sheet
        r = r.replace(".", "c")
        body.append("c" + r + "c" + r + "c")
    body.append("EEEEEEEEEEEEEEEEeeeeeeeeeee")    # the sheet turned down over the quilt
    body.append("eeeeeeeeeeeeeeeeeeeeeeeeccc")
    body.append("CCCCCCCCCCCCCCCCCCCCCCCCCCC")    # the crease under the fold
    src = [24] + list(range(25, 33)) + [36, 37, 38, 39, 40, 41, 43, 44]
    key = {F(k): k for k in "XxzZVvEeCcO"}
    for y in src:                    # turn 0's quilt, widened by three at the lit left edge
        r = "".join(key[int(v)] for v in t0[y, 4:28])
        body.append(r[0] * 3 + r)
    for i, r in enumerate(body):
        assert len(r) == 27, (i, r)
        a[16 + i] = rows(["O" + r + "OlsO"])[0]
    fb = [
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "OhhhhhhhhhhllllllllllllllllllbbO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
        "ObbbbbbbbbbbbbbbbbbbbbbbbbbbbssO",
        "OddddddddddddddddddddddddddddddO",
        ".OOOOOOOOOOOOOOOOOOOOOOOOOOOOOO.",
    ]
    a[42:48] = rows(fb)
    return {"oak-bed-1": a}


GROUPS = {"table": tables, "desk": desks, "bed": bed}
CHANGED = ("farmhouse-table-0", "farmhouse-table-1", "writing-desk-0", "writing-desk-1",
           "oak-bed-1")


# ---------------------------------------------------------------- review pictures
def rgba(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def floor(width, height):
    """The cottage's oak plank floor, as in the FA2 room."""
    pal = px.variant_palette("home")
    col = {k: tuple(pal[K(k)]) for k in "123"}
    out = Image.new("RGBA", (width, height))
    for y in range(height):
        for x in range(width):
            board = y // 6
            seam = y % 6 == 5 or (x + board * 23) % 48 == 0
            c = col["1"] if seam else (col["3"] if (y % 6) < 2 else col["2"])
            out.putpixel((x, y), (*c, 255))
    return out


def view(arrs):
    os.makedirs(VIEW, exist_ok=True)
    for n, a in arrs.items():
        im = floor(a.shape[1], a.shape[0])
        im.alpha_composite(rgba(a))
        big(im, 8).save(os.path.join(VIEW, n + ".png"))


def people():
    human = fa2.person("human-m", ["hair-short-back", "body", "eyes", "trousers", "shirt",
                                   "boots", "hair-short-front"])
    brim = fa2.person("halfling-m", ["hair-curls-short-back", "body", "eyes", "trousers", "shirt",
                                     "boots", "hair-curls-short-front"])
    return human, brim


def floor_strip(built, names, width):
    """The pictures `names` standing on the floor, ground shadow under each, a human and a
    Brimmer at the left for size."""
    import review_shadow as rs
    out = floor(width, 76)
    human, brim = people()
    x = 6
    for n in ["human", "brimmer"] + names:
        im = human if n == "human" else brim if n == "brimmer" else rgba(built[n])
        flat = "rug" in n or "mat" in n
        wall = n.split("-0")[0] in ("cottage-window", "country-painting", "human-wall-lamp")
        if not flat and not wall:
            size = rs.figure_size() if n in ("human", "brimmer") else rs.prop_size(im.width)
            rs.under(out, x + im.width / 2, 70, size, "dirt", 1)
        out.alpha_composite(im, (x, 70 - im.height if not flat else 72 - im.height))
        x += im.width + 4
    return out


def review(built):
    unlit, lit = fa2.room(built, False), fa2.room(built, True)
    names = [n for n in NAMES if not n.endswith("-lit")]
    half = (len(names) + 1) // 2
    rows = [[big(unlit, 3), big(lit, 3)]]
    for part in (names[:half], names[half:]):
        rows.append([big(floor_strip(built, part, 540), 3)])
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
    out.save(os.path.join(REVIEW_DIR, "far-room.png"))
    if CHANGED:
        before = {n: fab(n) for n in CHANGED}
        wid = sum(before[n].shape[1] + 4 for n in CHANGED) + 50
        strips = [floor_strip(before, list(CHANGED), wid), floor_strip(built, list(CHANGED), wid)]
        ba = Image.new("RGBA", (wid * 3 + 24, 76 * 6 + 36), (50, 46, 44, 255))
        ba.alpha_composite(big(strips[0], 3), (12, 12))
        ba.alpha_composite(big(strips[1], 3), (12, 24 + 76 * 3))
        ba.save(os.path.join(REVIEW_DIR, "far-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "far-room.png"), "and far-before-after.png")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        built = GROUPS[grp]()
        for n, a in built.items():
            assert n in NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a.astype(old.dtype), os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(built)
    if "--view-all" in sys.argv:
        view({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES})
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in NAMES})


if __name__ == "__main__":
    main()
