#!/usr/bin/env python3
"""wildcliff-soft: the pieces that let the wild cliffs bend (note 147 E5), made once from A1's own pixels.

- The tall faces lose their ledge: a broken seam between the dark and the light bed stands there.
- `ledge-a` to `-d` are that ledge by itself, and `ledge-l`, `ledge-r` its thin ends, so the game can
  start, stop and slant it.
- `back-l` and `back-r` turn on a rounder corner.
- `scree-a` to `-c` are fallen stones for the foot of a cliff.

It refuses to run twice (the ledge is gone after the first run): the PNGs are the source.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

STONE = [px.INDEX_OF[("stone", i)] for i in range(5)]
MEADOW = [px.INDEX_OF[("meadow", i)] for i in range(8)]
GREY = {STONE[0]: STONE[0], STONE[1]: STONE[2], STONE[2]: STONE[3], STONE[3]: STONE[4], STONE[4]: STONE[4]}
EMPTY = 0
LEDGE = (39, 55)  # the rows of a tall face the ledge lies in

# Fallen stones: 0 to 4 rock tones, M moss or snow, _ empty.
SCREE = {
    "scree-a": ["________________", "______0000______", "_____034430_____", "____03443320____", "____03433220____",
                "_00_03332210_00_", "0330022221100330", "0332003311003321", "_00000000_000000"],
    "scree-b": ["________________", "________________", "________________", "___000__________", "__03440_________",
                "_0344320__000___", "_0333221_03430__", "_0322210_033210_", "__00000___0000__"],
    "scree-c": ["________________", "________________", "________________", "________________", "________________",
                "____00__________", "___0330___00____", "_0_0221__0320_0_", "0310000__00_0310"],
}


def plants(a):
    return ~np.isin(a, STONE) & (a != EMPTY)


def main():
    path = os.path.join(HERE, "wildcliff.json")
    with open(path) as f:
        boxes = json.load(f)
    if "ledge-a" in boxes["tiles"]:
        sys.exit("wildcliff-soft has run: edit the PNGs with px")
    load = lambda n: px.read_indexed(os.path.join(HERE, f"{n}.png"))
    sheets = {n: load(n) for n in ("faces", "faces-winter", "faces-grey", "faces-grey-winter",
                                   "tiles", "tiles-winter", "tiles-grey", "tiles-grey-winter")}
    old = {n: s.copy() for n, s in sheets.items()}
    r0, r1 = LEDGE
    bare = {}
    for name, (bx, by, w, h) in boxes["faces"].items():
        if not name.startswith("tall-"):
            continue
        cut = old["faces"][by + r0:by + r1, bx:bx + w].copy()
        gone = plants(cut)
        seed = sum(map(ord, name))
        for i in range(w):
            seam = 7 + round(1.6 * math.sin((i + seed) * 0.55) + 1.2 * math.sin((i + seed) * 1.3))
            for j in range(r1 - r0):
                if gone[j, i]:
                    broken = (i * 7 + seed) % 11 < 3
                    cut[j, i] = STONE[1] if j < seam else STONE[0] if j == seam and not broken else STONE[2]
                elif seam < j < 14 and cut[j, i] in (STONE[0], STONE[1]) and name[5:] in ("a", "b", "c", "d", "foot", "moss"):
                    cut[j, i] = STONE[2]  # the shade the ledge threw
        bare[name] = (cut, gone)
        for sheet in ("faces", "faces-winter"):
            sheets[sheet][by + r0:by + r1, bx:bx + w] = cut
    # The ivy of the tall moss piece hangs through the seam again.
    bx, by, w, h = boxes["faces"]["tall-moss"]
    for sheet in ("faces", "faces-winter"):
        for j, x in ((44, 7), (45, 7), (46, 8), (47, 8), (48, 9), (49, 9), (50, 8), (51, 9), (52, 10)):
            sheets[sheet][by + j, bx + x] = old["faces"][by + 36, bx + 6]
    for name, (bx, by, w, h) in boxes["faces-grey"].items():
        if not name.startswith("tall-"):
            continue
        cut = bare["tall-wide-b" if name == "tall-blend" else name][0]
        grey = np.vectorize(lambda v: GREY.get(v, v))(cut)
        for sheet in ("faces-grey", "faces-grey-winter"):
            view = sheets[sheet][by + r0:by + r1, bx:bx + w]
            if name == "tall-blend":  # brown on the left; the seam runs over both rocks
                left = 13
                keep = np.zeros(view.shape, bool)
                keep[:, :left] = True
                view[:] = np.where(keep, cut, grey)
            else:
                view[:] = grey

    # The loose pieces, on new rows of the tile sheets.
    at = {"ledge-a": (0, 80), "ledge-b": (16, 80), "ledge-c": (32, 80), "ledge-d": (48, 80),
          "ledge-l": (64, 80), "ledge-r": (80, 80), "scree-a": (96, 80), "scree-b": (112, 80), "scree-c": (128, 80)}
    for n in ("tiles", "tiles-winter", "tiles-grey", "tiles-grey-winter"):
        s = sheets[n]
        sheets[n] = np.vstack([s, np.full((16, s.shape[1]), EMPTY, s.dtype)])
    for n in ("tiles", "tiles-winter", "tiles-grey", "tiles-grey-winter"):
        s = sheets[n]
        src = old[n.replace("tiles", "faces")]
        for letter in "abcd":
            bx, by, w, h = boxes["faces"][f"tall-{letter}"]
            band = src[by + r0:by + r1, bx:bx + 16].copy()
            if "grey" in n:
                for i in range(16):  # from the crack over the pale ledge to the one under it
                    dark = [j for j in range(1, 16) if band[j, i] == STONE[0]]
                    lit = [j for j in range(1, 16) if band[j, i] == STONE[4] or plants(band)[j, i]]
                    lo = max([d for d in dark if d < min(lit)], default=min(lit))
                    hi = min([d for d in dark if d > min(lit) + 2], default=min(lit) + 5)
                    band[:lo, i] = EMPTY
                    band[hi + 1:, i] = EMPTY
            else:
                band[~plants(old["faces"][by + r0:by + r1, bx:bx + 16])] = EMPTY
            x, y = at[f"ledge-{letter}"]
            s[y:y + 16, x:x + 16] = band
        for end, letter in (("l", "a"), ("r", "b")):
            x, y = at[f"ledge-{letter}"]
            tx, ty = at[f"ledge-{end}"]
            for i in range(16):
                d = i if end == "l" else 15 - i
                if d < 2:
                    continue
                col = s[y:y + 16, x + i]
                rows = np.nonzero(col)[0]
                size = max(1, round(len(rows) * min(1, (d + 1) / 13)))
                top = rows[0] + (len(rows) - size) // 2
                for k in range(size):
                    s[ty + top + k, tx + i] = col[rows[min(len(rows) - 1, int((k + 0.5) * len(rows) / size))]]
        for name, rows in SCREE.items():
            x, y = at[name]
            tones = [STONE[0], STONE[2], STONE[3], STONE[4], STONE[4]] if "grey" in n else STONE
            for j, row in enumerate(rows):
                for i, c in enumerate(row):
                    if c != "_":
                        v = tones[int(c)]
                        if "winter" in n and c in "34" and rows[j - 1][i] == "0":
                            v = MEADOW[7]
                        s[y + 16 - len(rows) + j, x + i] = v
        # Rounder outer corners: the back strip and the side strip bent round an arc.
        R = 13
        for name, back, side in (("back-l", "back-a", "west-a"), ("back-r", "back-b", "east-a")):
            tx, ty, _, _ = boxes["tiles"][name]
            bx, by, _, _ = boxes["tiles"][back]
            sx, sy, _, _ = boxes["tiles"][side]
            b, sd = old[n][by:by + 16, bx:bx + 16], old[n][sy:sy + 16, sx:sx + 16]
            for j in range(16):
                for i in range(16):
                    q = i if name == "back-l" else 15 - i  # pixels in from the open side
                    dx, dy = R - q, R - j
                    if dx <= 0 or dy <= 0:
                        v = b[j, i] if dx <= 0 else sd[j, i]
                        if dx <= 0 and dy <= 0:
                            v = EMPTY if b[j, i] == EMPTY and sd[j, i] == EMPTY else (b[j, i] or sd[j, i])
                    else:
                        d = int(R - math.hypot(dx, dy) + 0.5)
                        if R - math.hypot(dx, dy) < -0.5:
                            v = EMPTY
                        elif dy > dx:
                            v = b[min(15, max(0, d)), i]
                        else:
                            v = sd[j, d if name == "back-l" else 15 - d]
                    s[ty + j, tx + i] = v
    for name, (x, y) in at.items():
        boxes["tiles"][name] = [x, y, 16, 16]
    for n, s in sheets.items():
        px.write_indexed(s, os.path.join(HERE, f"{n}.png"))
    with open(path, "w") as f:
        json.dump(boxes, f, indent=2)
    print("wildcliff-soft: done")


main()
