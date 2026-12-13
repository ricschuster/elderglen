"""FBr (note 130): the reviewer pass redraws for the Brimmer furniture set.

The seed (`hand_fb.py`) is frozen and the PNGs are the source. This script keeps the reviewer
pass's redraw code in the repo. Every group starts from the FBb shape pass pictures as committed
(`FBB`, read with `git show`), so running a group again gives the same result. It fixes shapes,
silhouettes, values and proportions only; the hand placed texture round comes after.

    python3 art-source/furniture/brimmer/hand_fbr.py GROUP [GROUP ...] [--view] [--review]

Groups:

- armchair: the wingback, all three turns, redrawn low, round and stuffed in mustard cloth with
  rounded wings, rolled arms and a plump madder seat cushion (it read as a dark coffin);
- tables: the two burrow table turns sit 3 px lower (Brimmer height, the top was at chest);
- pedestal: the walnut pedestal table's top one step lighter (it sank into the brick floor),
  its black under mass cut to a rim, a centred turned column on a round foot;
- bed: the side turn's headboard is one low rounded board (no post and knob) and the walnut rail
  on the far side is the quilt's fall; the front turn's quilt falls over the footboard (both
  read as cabinets).

`--view` writes 8x crops to `FBR_VIEW` (default `art-source/build/review/fbr-crops`).
`--review` writes `art-source/build/review/fbr-room.png` (every piece and turn on the floor,
unlit and lit, a human and a Brimmer) and `fbr-before-after.png` (3x, FBb above FBr).
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_fb as fb  # noqa: E402
from hand_fb import px, I, shade, fit, canvas, ellipse, text  # noqa: E402

ROOT = fb.ROOT
FBB = "15583995"  # the commit holding the FBb shape pass pictures
REVIEW_DIR = os.path.join(ROOT, "art-source", "build", "review")
VIEW = os.environ.get("FBR_VIEW", os.path.join(REVIEW_DIR, "fbr-crops"))


def fbb(name):
    """The FBb picture `name` as committed, as palette indices."""
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{FBB}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)))


def step_of(a):
    inv = {v: k for k, v in px.INDEX_OF.items()}
    return lambda i: inv.get(int(i), (None, None))


# ---------------------------------------------------------------- armchair, 16x32
ARM_0 = [  # front: a domed back, rounded wings with their inner faces in shade, rolled arms
    "....OOOO|OOOO....",
    "..OOMMMM|MMMMOO..",
    ".OMMMMMM|MMMMMMO.",
    "OMMMMMMM|MMMMMMMO",
    "OMMmMMMM|MMMMmMMO",
    "OMMmmMMM|MMMmmMMO",
    "OMMmmMMM|MMMmmMMO",
    "OMMmmMMM|MMMmmMMO",
    "OMMmmMMM|MMMmmMMO",
    "OMMmmmmm|mmmmmMMO",
    "OMMOOOOO|OOOOOMMO",  # the seat's back edge
    "OOOOORRR|RRROOOOO",  # the arm rolls' tops, the plump cushion's round corners
    "OMMORRRR|RRRROMMO",
    "OMmORRRR|RRRROmMO",
    "OmmOrrrr|rrrrOmmO",  # the cushion's front roll
    "OOOOOOOO|OOOOOOOO",
    "OMMMMMMM|MMMMMMMO",  # the skirt
    "OmMMMMMM|MMMMMMmO",
    "OOOOOOOO|OOOOOOOO",
    ".ONNO...|...ONNO.",  # walnut bun feet
    "..OO....|....OO..",
]
ARM_1 = [  # facing left: the back at the right, the near wing, the cushion behind the arm
    "........|.OOOO...",
    "........|OMMMMO..",
    "......OO|OMMMMMO.",
    ".....OMM|MOMMMMO.",
    "....OMMM|MOMMMMO.",
    "....OMMM|MOMMMmO.",
    "....OMMM|MOMMMmO.",
    "....OMMM|MOMMMmO.",
    "....OmMM|mOMMMmO.",
    "..OOOOmm|mOMMMmO.",
    ".ORRRRRR|ROMMMmO.",  # the cushion's top behind the near arm
    "OOOOOOOO|OOMMMmO.",  # the near arm's roll
    "OMMMMMMM|MMOMMmO.",
    "OMmMMMMM|MMOMmmO.",
    "OmmmmmmM|mmOmmmO.",
    "OOOOOOOO|OOOOOOO.",
    "OMMMMMMM|MMMMMMO.",  # the skirt
    "OmMMMMMM|MMMMMmO.",
    "OOOOOOOO|OOOOOOO.",
    ".ONNO...|.ONNO...",
    "..OO....|..OO....",
]
ARM_2 = [  # facing up: the round back, the wings' backs, the arm rolls showing at the sides
    "....OOOO|OOOO....",
    "..OOMMMM|MMMMOO..",
    ".OMMMMMM|MMMMMMO.",
    "OMMMMMMM|MMMMMMMO",
    "OMMOMMMM|MMMMOMmO",
    "OMMOMMMM|MMMMOMmO",
    "OMMOMMMM|MMMMOMmO",
    "OMMOMMMM|MMMMOMmO",
    "OMMOMMMM|MMMMOMmO",
    "OMMOMMMM|MMMMOmmO",
    "OOOOMMMM|MMMmOOOO",
    "OMMOMMMM|MMMmOMMO",  # the arm rolls at the sides
    "OMmOMMMM|MMmmOMmO",
    "OmmOmmmm|mmmmOmmO",
    "OOOOOOOO|OOOOOOOO",
    "OMMMMMMM|MMMMMMMO",  # the skirt
    "OMMMMMMM|MMMMMMmO",
    "OmMMMMMM|MMMMMmmO",
    "OOOOOOOO|OOOOOOOO",
    ".ONNO...|...ONNO.",
    "..OO....|....OO..",
]


def armchair():
    return {f"armchair-{t}": shade(fit(g, 16, 32)) for t, g in enumerate((ARM_0, ARM_1, ARM_2))}


# ---------------------------------------------------------------- burrow tables, 32x48
def lower(a, cut, n=3):
    """Drop the part above row `cut` by `n` rows, taking `n` rows out of the legs there."""
    return np.concatenate([np.zeros((n, a.shape[1]), a.dtype), a[:cut], a[cut + n:]])


def tables():
    return {f"round-burrow-table-{t}": lower(fbb(f"round-burrow-table-{t}"), 38)
            for t in (0, 1)}


# ---------------------------------------------------------------- walnut pedestal table
def pedestal():
    a = fbb("round-table-0")
    of = step_of(a)
    out = np.zeros_like(a)
    # the top, rows 13 to 31: walnut one step lighter, so it holds against the brick floor
    for y in range(13, 32):
        for x in range(a.shape[1]):
            r, s = of(a[y, x])
            if r == "soil":
                out[y, x] = I("soil", s + 1) if s < 4 else I("siding", 4)
            elif r is not None:
                out[y, x] = a[y, x]
    top = out != 0
    # the rim, the column and the foot, drawn in walnut letters and shaded by the seed's shader
    g = canvas(32, 48)
    ellipse(g, 15.5, 24.5, 15.5, 9.5, "D")
    for y in range(31, 44):
        w = 2 if y < 40 else 3
        for x in range(16 - w - 1, 16 + w + 1):
            g[y][x] = "O" if x in (16 - w - 1, 16 + w) else "N"
    ellipse(g, 15.5, 44.5, 8.5, 2.5, "N")
    for x in range(12, 20):
        g[43][x] = "N"
    low = shade(text(g))
    out[~top] = low[~top]
    # a one pixel outline wherever the top meets the transparent ground or the rim
    for y in range(13, 32):
        for x in range(32):
            if top[y, x] and (y == 31 or not top[y + 1, x]) and of(out[y, x])[0] == "soil":
                out[y, x] = I("timber", 0)
    return {"round-table-0": lower(out, 36)}


# ---------------------------------------------------------------- quilt bed
def bed():
    O = I("timber", 0)
    # turn 1 (32x64): one low rounded headboard on the left, the quilt falling on the right
    b = fbb("quilt-bed-1")
    head = np.zeros((64, 6), b.dtype)
    for y in range(13, 62):  # the board's top: outer face in shade, inner edge lit
        head[y, :] = [O, I("hair", 3), I("hair", 4), I("hair", 4), I("hair", 5), O]
    head[12, :] = [0, O, O, O, O, 0]
    head[13, 1:5] = [I("hair", 4), I("hair", 5), I("hair", 5), I("hair", 5)]
    head[55, 1:5] = O  # the near end's face below its top
    for y in range(56, 61):
        head[y, 1:5] = [I("hair", 2), I("hair", 3), I("hair", 3), I("hair", 2)]
    head[61, :] = O
    for y in (62, 63):
        head[y, :] = b[y, :6]
    b1 = b.copy()
    b1[:, :6] = head
    # the far side: the walnut rail becomes the quilt's madder fall, starting at the bed's top
    for y in range(0, 64):
        if y < 14:
            b1[y, 28:] = 0
            continue
        if y > 60:
            continue
        if y == 14:
            b1[y, 29:31] = O
            b1[y, 31] = 0
            continue
        b1[y, 29] = I("fruit", 2 if y < 40 else 1)
        b1[y, 30] = I("fruit", 1)
        b1[y, 31] = O
    b1[14, 30] = 0
    b1[15, 31] = 0
    b1[15, 30] = O
    b1[61, 31] = 0
    b1[60, 31] = O
    for y in (62, 63):
        b1[y, 28:] = 0
    b1[62, 26:30] = [O, I("soil", 4), I("soil", 4), O]
    b1[63, 26:30] = [O, O, O, O]
    # turn 0 (48x48): the quilt's madder border falls over the footboard, corners rounded
    a = fbb("quilt-bed-0")
    a0 = a.copy()
    for x in range(1, 47):
        a0[43, x] = I("fruit", 2 if x < 24 else 1)
        a0[44, x] = I("fruit", 1 if x < 30 else 0)
    a0[43, 1] = a0[44, 1] = O
    a0[43, 46] = a0[44, 46] = O
    a0[45, 1:47] = O
    a0[45, 0] = a0[45, 47] = 0
    a0[44, 0] = a0[44, 47] = 0
    a0[44, 1] = a0[44, 46] = O
    a0[45, 1] = a0[45, 46] = 0
    a0[45, 2] = a0[45, 45] = O
    return {"quilt-bed-0": a0, "quilt-bed-1": b1}


GROUPS = {"armchair": armchair, "tables": tables, "pedestal": pedestal, "bed": bed}
CHANGED = ("armchair-0", "armchair-1", "armchair-2", "round-burrow-table-0",
           "round-burrow-table-1", "round-table-0", "quilt-bed-0", "quilt-bed-1")


# ---------------------------------------------------------------- review pictures
def rgba(a):
    return Image.fromarray(px.to_rgba(a, px.variant_palette("home")), "RGBA")


def big(im, z):
    return im.resize((im.width * z, im.height * z), Image.NEAREST)


def view(arrs):
    os.makedirs(VIEW, exist_ok=True)
    for n, a in arrs.items():
        im = Image.new("RGBA", (a.shape[1], a.shape[0]), (120, 40, 34, 255))
        im.alpha_composite(rgba(a))
        big(im, 8).save(os.path.join(VIEW, n + ".png"))


def floor_strip(built, names, width):
    """The pictures `names` standing on the brick floor, ground shadow under each, a human and
    a Brimmer at the left for size."""
    import review_shadow as rs
    pal = px.variant_palette("home")
    out = Image.new("RGBA", (width, 96))
    for y in range(96):  # the seed room's brick floor
        for x in range(width):
            fx = x + (y // 16 % 2) * 8
            seam = y % 16 == 15 or fx % 16 == 15
            r, s = ("roof", 1) if seam else ("roof", 2)
            if not seam and (y % 16 == 0 or fx % 16 == 0) and (fx + y) % 3:
                r, s = "roof", 3
            out.putpixel((x, y), (*pal[I(r, s)][:3], 255))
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
    unlit, lit = fb.room(built, False), fb.room(built, True)
    stand = list(fb.NAMES)
    half = len(stand) // 2 + 1
    rows = [[big(unlit, 3), big(lit, 3)]]
    for part in (stand[:half], stand[half:]):
        rows.append([big(floor_strip(built, part, 448), 3)])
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
    out.save(os.path.join(REVIEW_DIR, "fbr-room.png"))
    before = {n: fbb(n) for n in fb.NAMES}
    strips = [floor_strip(before, list(CHANGED), 360), floor_strip(built, list(CHANGED), 360)]
    ba = Image.new("RGBA", (360 * 3 + 24, 96 * 6 + 36), (50, 46, 44, 255))
    ba.alpha_composite(big(strips[0], 3), (12, 12))
    ba.alpha_composite(big(strips[1], 3), (12, 24 + 288))
    ba.save(os.path.join(REVIEW_DIR, "fbr-before-after.png"))
    print("review", os.path.join(REVIEW_DIR, "fbr-room.png"), "and fbr-before-after.png")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for grp in args:
        built = GROUPS[grp]()
        for n, a in built.items():
            assert n in fb.NAMES, n
            old = px.read_indexed(os.path.join(HERE, n + ".png"))
            assert old.shape == a.shape, (n, old.shape, a.shape)
            px.write_indexed(a.astype(old.dtype), os.path.join(HERE, n + ".png"))
        print("wrote", grp, len(built))
        if "--view" in sys.argv:
            view(built)
    if "--review" in sys.argv:
        review({n: px.read_indexed(os.path.join(HERE, n + ".png")) for n in fb.NAMES})


if __name__ == "__main__":
    main()
