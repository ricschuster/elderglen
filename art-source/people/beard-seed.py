#!/usr/bin/env python3
"""beard-seed: the six facial hair items of note 121 (package A2), drawn once on the human male.

Writes art-source/people/walk/human-m/acc-<id>.png for stubble, moustache, beard-short,
beard-long, beard-braided and sideburns: 64 by 108, the same sheet layout as the face items
(acc-seed.py), but drawn on the hair ramp (digits 0 to 5 in ITEMS are hair steps 0 to 5), so
the game recolours them to the hair colour as it does a hairstyle. beard-derive.py writes the
eleven other bodies.

Facial hair is its own slot, separate from the face item (ruling 14). Layer order
(`bodyLayers` in src/scenes/art-body.ts): over the shirt (a long beard lies on the chest) and
over the under-hair face items, under the hair front layer (sideburns join the hair).

Views: down and the right side. No up view: a beard does not show from behind. Frames 1 and
3 drop a row, as the head (the walk's bob). Step 3 is the body of the hair, 4 the light, 2
and 1 the shade at the ends and under the chin.

Seed rule (art-source/README.md): a shape pass (package A2b) follows; after it the human
male's PNGs are the source and the ids go into FROZEN, which this seed never writes. It
refuses existing files without --force. `--review` writes a2-facial-hair-4x.png and
a2-facial-hair-walk.gif from the sheets on disk.
"""
import argparse
import importlib.util
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


acc = _load("acc_seed", "acc-seed.py")
px = acc.px
W, H, WALK, REF, BOB = acc.W, acc.H, acc.WALK, acc.REF, acc.BOB
DOWN, RIGHT, UP = acc.DOWN, acc.RIGHT, acc.UP
# Shape pass done (package A2b, 2026-12-05): the human male's PNGs are the source, the grids
# below are only the first fill and are never written again.
FROZEN: set[str] = {"stubble", "moustache", "beard-short", "beard-long", "beard-braided",
                    "sideburns"}

# id: {view: (first row, lines)}. Rows and columns are the human male idle cell: the jaw is
# columns 4 to 11 on rows 16 and 17 (outline at 3 and 12), the chin row 18, the shirt from
# row 19; from the side the face runs to column 12 (outline 13) and the chin is columns 6 to
# 11 on row 18.
ITEMS = {
    "stubble": {
        DOWN: (16, [".....2....2.....",
                    "....2.2..2.2....",
                    ".....2.2.2.2...."]),
        RIGHT: (16, [".......2..2.2...",
                     "......2..2.2....",
                     ".......2.2.2...."]),
    },
    "moustache": {
        DOWN: (17, [".....233332.....",
                    ".....2....2....."]),
        RIGHT: (17, ["..........3432..",
                     "............2..."]),
    },
    "beard-short": {
        DOWN: (15, ["...2........2...",
                    "...33......33...",
                    "...3334..4333...",
                    "....34444443....",
                    ".....222222....."]),
        RIGHT: (15, ["........3.......",
                     "........344443..",
                     "......34444443..",
                     ".....34444443...",
                     "......222222...."]),
    },
    "beard-long": {
        DOWN: (15, ["...2........2...",
                    "...33......33...",
                    "...3334..4333...",
                    "...3344444433...",
                    "....34444443....",
                    "....34444443....",
                    ".....344443.....",
                    ".....344443.....",
                    "......3443......",
                    "......2332......"]),
        RIGHT: (15, ["........3.......",
                     "........344443..",
                     "......34444443..",
                     ".....34444443...",
                     "......344443....",
                     "......344443....",
                     ".......3443.....",
                     ".......3443.....",
                     "........33......",
                     "........22......"]),
    },
    "beard-braided": {
        DOWN: (15, ["...2........2...",
                    "...33......33...",
                    "...3334..4333...",
                    "....34444443....",
                    ".....344443.....",
                    "......3443......",
                    ".......34.......",
                    ".......43.......",
                    ".......34.......",
                    ".......43.......",
                    ".......11......."]),
        RIGHT: (15, ["........3.......",
                     "........344443..",
                     "......34444443..",
                     ".....34444443...",
                     "......344443....",
                     "........34......",
                     "........43......",
                     "........34......",
                     "........43......",
                     "........11......"]),
    },
    "sideburns": {
        DOWN: (14, ["...33......33...",
                    "...33......33...",
                    "....3......3....",
                    "....2......2...."]),
        RIGHT: (14, ["........3.......",
                     "........33......",
                     "........3.......",
                     "........2......."]),
    },
}
ORDER = list(ITEMS)


def draw(item):
    out = {}
    for r in range(3):
        idle = np.zeros((H, W), np.uint8)
        if r in ITEMS[item]:
            top, lines = ITEMS[item][r]
            for i, line in enumerate(lines):
                if len(line) != W:
                    raise SystemExit(f"{item} view {r} line {top + i} is {len(line)} wide")
                for x, ch in enumerate(line):
                    if ch != ".":
                        idle[top + i, x] = px.TOKEN_INDEX["h" + ch]
        for f in range(4):
            out[(r, f)] = acc.shift(idle, BOB[f], 0, f"{item} row {r} frame {f}")
    return out


def write(force):
    acc.check_bob()
    todo = []
    for item in ORDER:
        if item in FROZEN:
            continue
        path = os.path.join(WALK, REF, f"acc-{item}.png")
        if os.path.exists(path) and not force:
            raise SystemExit(f"{path} exists; --force to rewrite (a shape pass would be lost)")
        todo.append((path, acc.sheet(draw(item))))
    for path, a in todo:
        px.write_indexed(a, path)
    print(f"wrote {len(todo)} facial hair items on {REF} (beard-derive.py writes the others)")


# Review ----------------------------------------------------------------------------------

BODIES = ["human-m", "wizard-m", "dwarf-m", "elf-f"]
HAIRS = ["#6a4426", "#c9c4b6"]
gap = 1


def figure(body, item, row, frame, hair):
    names = ["hair-short-back", "body", "eyes", "boots", "trousers", "shirt", f"acc-{item}",
             "hair-short-front"]
    c = np.zeros((H, W, 4), np.float32)
    for n in names:
        a = acc.layer(n, body)[row * H:(row + 1) * H, frame * W:(frame + 1) * W]
        kind = "hair" if n.startswith(("hair-", "acc-")) else n
        col = acc.LOOK["eyes"] if n == "eyes" else (hair if kind == "hair" else acc.LOOK.get(kind))
        c = acc.over(c, acc.recolour(a, kind, col or "#000000"))
    return c


def review():
    os.makedirs(acc.REVIEW, exist_ok=True)
    top, rows = 4, 27
    cw = 3 * (W + gap) + 2
    img = np.zeros((len(ORDER) * (rows + gap), len(BODIES) * len(HAIRS) * cw, 4), np.float32)
    img += acc.BG
    for i, item in enumerate(ORDER):
        for j, body in enumerate(BODIES):
            for k, hair in enumerate(HAIRS):
                for v, row in enumerate((DOWN, RIGHT, UP)):
                    y = i * (rows + gap)
                    x = (j * len(HAIRS) + k) * cw + v * (W + gap)
                    t = top + acc.head_dy(body)
                    c = figure(body, item, row, 0, hair)[t:t + rows]
                    img[y:y + rows, x:x + W] = acc.over(img[y:y + rows, x:x + W], c)
    print("review: a2-facial-hair-4x.png", acc.save(img, "a2-facial-hair-4x.png"))
    pairs = [("beard-long", "wizard-m"), ("beard-braided", "dwarf-m"),
             ("beard-short", "human-m"), ("moustache", "elf-f"), ("sideburns", "halfling-m")]
    frames = []
    for f in range(4):
        fr = np.zeros((H + 2, len(pairs) * 3 * (W + gap), 4), np.float32) + acc.BG
        for i, (item, body) in enumerate(pairs):
            for v, row in enumerate((DOWN, RIGHT, UP)):
                x = (3 * i + v) * (W + gap)
                fr[1:1 + H, x:x + W] = acc.over(fr[1:1 + H, x:x + W],
                                                figure(body, item, row, f, HAIRS[0]))
        frames.append(Image.fromarray(np.kron(fr, np.ones((4, 4, 1))).astype(np.uint8), "RGBA")
                      .convert("RGB"))
    frames[0].save(os.path.join(acc.REVIEW, "a2-facial-hair-walk.gif"), save_all=True,
                   append_images=frames[1:], duration=160, loop=0)
    print("review: a2-facial-hair-walk.gif", frames[0].size)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="rewrite items not frozen")
    ap.add_argument("--review", action="store_true", help="only write the review images")
    a = ap.parse_args()
    review() if a.review else write(a.force)


if __name__ == "__main__":
    main()
