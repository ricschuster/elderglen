#!/usr/bin/env python3
"""acc-seed: the nine face items of note 121 (package A1), drawn once on the human male.

Writes art-source/people/walk/human-m/acc-<id>.png: 64 by 108, the same sheet layout as the
body (four walk frames by the rows down, right and up; left is the right row mirrored by the
game), fixed colours on the palette ramps (the game does not recolour them).
acc-derive.py writes the eleven other bodies from these sheets.

How an item is drawn: ITEMS below gives each view's idle cell on the human male's head as
lines of one character a pixel (`.` empty, a letter from the item's legend), from a first
row. Frames 1 and 3 drop a row (the walk's bob, as the head and hair-short). An item that
does not show from behind has no up view (glasses, monocle, freckles, blush, scar).

Side: the one sided items (monocle, eyepatch, flower, scar) sit on the wearer's right, so
they show in the side view (the right row; the left row is its mirror, so walking left they
change sides, as every side drawing does), at the left of the screen in the down row and at
the right in the up row.

Layer order (FACE_ITEMS in src/scenes/art-body.ts): freckles, blush and scar under the hair
front layer; glasses, monocle, eyepatch, earring and flower over it.

Seed rule (art-source/README.md): a shape pass (package A1b) follows; after it the human
male's PNGs are the source and the ids go into FROZEN, which this seed never writes, not
even with --force. It refuses existing files without --force. `--review` writes the review
images (acc-face-4x.png, acc-face-walk.gif, eyes-4x.png) from the sheets on disk.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

W, H = 16, 36
WALK = os.path.join(HERE, "walk")
REVIEW = os.path.join(HERE, "..", "build", "review")
REF = "human-m"
BOB = [0, 1, 0, 1]
DOWN, RIGHT, UP = 0, 1, 2
# Items the shape pass (A1b) has finished: never written again (all nine).
FROZEN: set[str] = {"freckles", "blush", "glasses-round", "glasses-square", "monocle", "earring",
                    "flower", "scar", "eyepatch"}

# id: (legend {char: palette token}, {view: (first row, lines)}). Rows and columns are the
# human male idle cell: eyes on rows 14 and 15 (whites at columns 5 and 10, irises at 6 and
# 9 from the front; white 10, iris 11 from the side), ears at columns 2 and 13 (rows 14 and
# 15) from the front and columns 6 and 7 from the side, hair-short's fringe down to row 13.
ITEMS = {
    "freckles": ({"f": "a2"}, {
        DOWN: (15, ["....f...f...f...",
                    ".....f.f..f.....",
                    "......f....f...."]),
        RIGHT: (15, ["........f.......",
                     ".......f..f.f...",
                     ".........f......"]),
    }),
    "blush": ({"b": "A4"}, {
        DOWN: (16, ["....bb....bb...."]),
        RIGHT: (16, ["..........bb...."]),
    }),
    # The rings stop short of each other: a one pixel bridge at the lens top row.
    "glasses-round": ({"x": "B1"}, {
        DOWN: (13, [".....xx..xx.....",
                    "...xx..xx..xx...",
                    "....x......x....",
                    ".....xx..xx....."]),
        RIGHT: (13, [".......xxxxx....",
                     "............x...",
                     "............x...",
                     "..........xx...."]),
    }),
    # Square frames: three wide bars with the inner corners cut, so the lenses are open
    # boxes joined only by the bridge.
    "glasses-square": ({"x": "v1"}, {
        DOWN: (13, ["....xxx..xxx....",
                    "...xx..xx..xx...",
                    "....x......x....",
                    "....xxx..xxx...."]),
        RIGHT: (13, [".......xxxxxx...",
                     "............x...",
                     "............x...",
                     "..........xxx..."]),
    }),
    "monocle": ({"g": "g2", "c": "g1"}, {
        DOWN: (13, [".....gg.........",
                    "....g..g........",
                    "....g..g........",
                    ".....gg.........",
                    "....c...........",
                    "....c...........",
                    "....c...........",
                    ".....c..........",
                    ".....c..........",
                    "......c........."]),
        RIGHT: (13, ["..........gg....",
                     ".........g..g...",
                     ".........g..g...",
                     "..........gg....",
                     ".........c......",
                     ".........c......",
                     ".........c......",
                     "..........c.....",
                     "..........c.....",
                     "...........c...."]),
    }),
    # A gold wire and a bead that hangs clear of the jaw.
    "earring": ({"e": "g3", "E": "g1"}, {
        DOWN: (16, ["..E..........E..",
                    ".ee.........ee..",
                    ".eE.........eE.."]),
        RIGHT: (16, ["......E.........",
                     "......ee........",
                     "......eE........"]),
        UP: (16, ["..E..........E..",
                  ".ee.........ee..",
                  ".eE.........eE.."]),
    }),
    # A bloom of five petals round a heart, with a short stem.
    "flower": ({"o": "Z5", "O": "Z4", "y": "y1"}, {
        DOWN: (10, [".o.o............",
                    "ooyoo...........",
                    ".oOo............",
                    "..O............."]),
        RIGHT: (10, ["....o.o.........",
                     "...ooyoo........",
                     "....oOo.........",
                     ".....O.........."]),
        UP: (10, ["..........o.o...",
                  ".........ooyoo..",
                  "..........oOo...",
                  "...........O...."]),
    }),
    "scar": ({"r": "A3"}, {
        DOWN: (15, ["....r...........",
                    "....r...........",
                    ".....r..........",
                    ".....r.........."]),
        RIGHT: (15, [".........r......",
                     ".........r......",
                     "..........r.....",
                     "..........r....."]),
    }),
    # The strap is one tilted band, low on the wearer's right (above the ear), high on the
    # left: it climbs from the patch across the forehead, runs back flat above the ear
    # (side view), and from the back of the right side climbs across the nape to the left.
    "eyepatch": ({"p": "o0", "P": "o1", "t": "o1"}, {
        DOWN: (9, [".............t..",
                   "...........tt...",
                   ".........tt.....",
                   ".......tt.......",
                   "..tttPp.........",
                   "....pppp........",
                   "....pppp........",
                   ".....pp........."]),
        RIGHT: (12, ["..tt............",
                     "....ttttttPp....",
                     ".........pppp...",
                     ".........pppp...",
                     "..........pp...."]),
        UP: (9, ["..tt............",
                 "....ttt.........",
                 ".......tt.......",
                 ".........ttt....",
                 "............tt.."]),
    }),
}
ORDER = list(ITEMS)
# Where each item sits against the hair front layer (mirrors FACE_ITEMS in art-body.ts).
UNDER_HAIR = {"freckles", "blush", "scar"}


def cells(a):
    return {(r, f): a[r * H:(r + 1) * H, f * W:(f + 1) * W] for r in range(3) for f in range(4)}


def sheet(cs):
    a = np.zeros((3 * H, 4 * W), np.uint8)
    for (r, f), c in cs.items():
        a[r * H:(r + 1) * H, f * W:(f + 1) * W] = c
    return a


def shift(c, dy, dx, what=""):
    out = np.zeros_like(c)
    ys, xs = np.nonzero(c)
    ny, nx = ys + dy, xs + dx
    if len(ys) and (ny.min() < 0 or ny.max() >= H or nx.min() < 0 or nx.max() >= W):
        raise SystemExit(f"{what}: moved by {dy},{dx} the item leaves the 16 by 36 cell")
    out[ny, nx] = c[ys, xs]
    return out


def layer(name, body, root=WALK):
    return px.read_indexed(os.path.join(root, body, f"{name}.png"))


def draw(item):
    legend, views = ITEMS[item]
    out = {}
    for r in range(3):
        idle = np.zeros((H, W), np.uint8)
        if r in views:
            top, lines = views[r]
            for i, line in enumerate(lines):
                if len(line) != W:
                    raise SystemExit(f"{item} view {r} line {top + i} is {len(line)} wide")
                for x, ch in enumerate(line):
                    if ch != ".":
                        idle[top + i, x] = px.TOKEN_INDEX[legend[ch]]
        for f in range(4):
            out[(r, f)] = shift(idle, BOB[f], 0, f"{item} row {r} frame {f}")
    return out


def check_bob():
    """The human male's head bobs as BOB in every row (hair-short and the eyes)."""
    hair = cells(layer("hair-short-front", REF))
    for r in range(3):
        for f in range(4):
            if not np.array_equal(shift(hair[(r, 0)], BOB[f], 0), hair[(r, f)]):
                raise SystemExit(f"hair-short row {r} frame {f} does not bob as {BOB}")


def write(force):
    check_bob()
    todo = []
    for item in ORDER:
        if item in FROZEN:
            continue
        path = os.path.join(WALK, REF, f"acc-{item}.png")
        if os.path.exists(path) and not force:
            raise SystemExit(f"{path} exists; --force to rewrite (a shape pass would be lost)")
        todo.append((path, sheet(draw(item))))
    for path, a in todo:
        px.write_indexed(a, path)
    print(f"wrote {len(todo)} face items on {REF} (acc-derive.py writes the other bodies)")


# Review ----------------------------------------------------------------------------------

REVIEW_BODIES = ["human-m", "human-f", "elf-f", "dwarf-m", "halfling-m", "halfling-child-m"]
BG = np.array([214, 206, 184, 255], np.float32)
LOOK = {"body": "#f0c8a0", "hair": "#6a4426", "shirt": "#3f6fb8", "trousers": "#5a4a3a",
        "boots": "#4a3a2a", "eyes": "#3a5a8a"}
RAMPS = {"body": "skin", "hair": "hair", "eyes": "hair", "shirt": "cloth", "trousers": "wool",
         "boots": "wool"}


def tone(hexc, f):
    n = int(hexc[1:], 16)
    c = [(n >> 16) & 255, (n >> 8) & 255, n & 255]
    to = (255, 250, 235) if f > 0 else (26, 16, 32)
    return [round(v + (to[i] - v) * abs(f)) for i, v in enumerate(c)]


RAMP_MIX = [-0.72, -0.45, -0.22, 0.0, 0.22, 0.42]


def recolour(a, kind, hexc):
    """An indexed cell as RGBA, the ramp `kind` recoloured to `hexc` as the game does (the
    skin is left on the palette: the review is about placement, not the skin mix)."""
    rgba = px.to_rgba(a).astype(np.float32)
    if kind in ("eyes", "hair", "shirt", "trousers", "boots"):
        ramp = RAMPS[kind]
        for s in range(6):
            m = a == px.INDEX_OF[(ramp, s)]
            rgba[m, :3] = tone(hexc, RAMP_MIX[s])
    return rgba


def over(dst, src):
    return np.where(src[..., 3:4] > 0, src, dst)


def figure(body, item, row, frame, eyes=LOOK["eyes"]):
    names = ["hair-short-back", "body", "eyes", "boots", "trousers", "shirt"]
    if item and item in UNDER_HAIR:
        names.append(f"acc-{item}")
    names.append("hair-short-front")
    if item and item not in UNDER_HAIR:
        names.append(f"acc-{item}")
    c = np.zeros((H, W, 4), np.float32)
    for n in names:
        a = layer(n, body)[row * H:(row + 1) * H, frame * W:(frame + 1) * W]
        kind = "hair" if n.startswith("hair-") else n
        col = eyes if n == "eyes" else LOOK.get(kind)
        c = over(c, recolour(a, kind if not n.startswith("acc-") else "acc", col or "#000000"))
    return c


def head_dy(body):
    """Rows the body's head sits below the human male's (from the eye layer)."""
    e = layer("eyes", body)[:H]
    return int(np.nonzero(e)[0].min()) - 14


def save(img, name, z=4):
    big = np.kron(img, np.ones((z, z, 1))).astype(np.uint8)
    Image.fromarray(big, "RGBA").save(os.path.join(REVIEW, name))
    return big.shape[1], big.shape[0]


def review():
    os.makedirs(REVIEW, exist_ok=True)
    gap, top, rows = 1, 4, 22  # the head and shoulders, from the hair top (by head offset)
    # acc-face-4x: an item per line; per body the down and side idle cells.
    img = np.zeros((len(ORDER) * (rows + gap), len(REVIEW_BODIES) * (2 * W + 3 * gap), 4),
                   np.float32) + BG
    for i, item in enumerate(ORDER):
        for j, body in enumerate(REVIEW_BODIES):
            for v, row in enumerate((DOWN, RIGHT)):
                y, x = i * (rows + gap), j * (2 * W + 3 * gap) + v * (W + gap)
                t = top + head_dy(body)
                c = figure(body, item, row, 0)[t:t + rows]
                img[y:y + rows, x:x + W] = over(img[y:y + rows, x:x + W], c)
    print("review: acc-face-4x.png", save(img, "acc-face-4x.png"))
    # eyes-4x: blue, brown, green on four bodies, down and side, the face only (rows 8 to 27).
    eyes = ["#3a5a8a", "#5a3a22", "#4a6a3a"]
    bodies = ["human-m", "elf-f", "dwarf-m", "halfling-child-f"]
    top, rows = 8, 13
    img = np.zeros((len(eyes) * (rows + gap), len(bodies) * (2 * W + 3 * gap), 4), np.float32) + BG
    for i, e in enumerate(eyes):
        for j, body in enumerate(bodies):
            for v, row in enumerate((DOWN, RIGHT)):
                y, x = i * (rows + gap), j * (2 * W + 3 * gap) + v * (W + gap)
                t = top + head_dy(body)
                c = figure(body, None, row, 0, e)[t:t + rows]
                img[y:y + rows, x:x + W] = over(img[y:y + rows, x:x + W], c)
    print("review: eyes-4x.png", save(img, "eyes-4x.png"))
    # acc-face-walk: glasses-round and the flower walking, on the elf female and the dwarf
    # male, down, right and up rows.
    frames = []
    pairs = [("glasses-round", "elf-f"), ("flower", "dwarf-m"), ("flower", "elf-f"),
             ("glasses-round", "dwarf-m")]
    for f in range(4):
        fr = np.zeros((H + 2, len(pairs) * 3 * (W + gap), 4), np.float32) + BG
        for i, (item, body) in enumerate(pairs):
            for v, row in enumerate((DOWN, RIGHT, UP)):
                x = (3 * i + v) * (W + gap)
                fr[1:1 + H, x:x + W] = over(fr[1:1 + H, x:x + W], figure(body, item, row, f))
        frames.append(Image.fromarray(np.kron(fr, np.ones((4, 4, 1))).astype(np.uint8), "RGBA")
                      .convert("RGB"))
    frames[0].save(os.path.join(REVIEW, "acc-face-walk.gif"), save_all=True,
                   append_images=frames[1:], duration=160, loop=0)
    print("review: acc-face-walk.gif", frames[0].size)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="rewrite items not frozen")
    ap.add_argument("--review", action="store_true", help="only write the review images")
    a = ap.parse_args()
    if a.review:
        review()
    else:
        write(a.force)


if __name__ == "__main__":
    main()
