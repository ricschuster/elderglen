#!/usr/bin/env python3
"""hair-seed: hairstyles 1 to 15 of note 121 (package H1), on the ten bodies.

Writes art-source/people/walk/<people>-<f|m>/hair-<id>-back.png and hair-<id>-front.png:
64 by 108, four walk frames by the rows down, right and up (left is the right row mirrored
by the game), 16 by 36 cells, the hair ramp only (the game recolours it), the same sheet
layout as hair-short. The back layer is drawn behind the body, the front layer over it.

How a style is drawn (one head for everyone, note 121):
  1. Each style is drawn once, on the human male's head, as the idle cell of each row (STYLES
     below: a silhouette of `#` front and `+` back pixels, `*` and `%` for a tail that swings,
     plus explicit tones where a line matters, such as a parting). `shade` turns a silhouette
     into hair ramp tones: the outline is step 0 (step 1 where a fringe meets the skin
     below it), a highlight round the upper left of the crown, a shadow down the right and
     along the bottom, and the style's texture (strands, curls or waves). The back layer is a
     step darker.
  2. Frames: 0 and 2 are the idle, 1 and 3 drop a row (the walk's bob, as hair-short). A tail
     swings a pixel: sideways on the down and up rows, back on the right row.
  3. The other nine bodies: a translation per cell, measured from hair-short (each body's
     hair-short cell against the human male's, a search over shifts that must match
     exactly). The elf's pointed ear is cut into the front layer: the ear mask is where the
     elf body differs from the same sex human body, moved by the same translation, in the
     head rows, plus the pixels hair-short's own elf cut removed. Translated plus cut, hair-short must give every body's own hair-short pixel
     for pixel (asserted), so the method reproduces the approved sheets.
  Hair that would leave the cell is an error, not clipped.

Seed rule (art-source/README.md): FROZEN. The shape pass (package H1b) is done: the human
male's PNGs are the source, edited with px, and hair-derive.py writes the nine other bodies
from them. This seed never writes hair-short or a style in FROZEN (now every style), not
even with --force; it stays for `measure` (used by hair-derive.py) and --review. --out writes elsewhere. --review writes the review
images to art-source/build/review/ (hair-1-15-4x.png, hair-1-15-walk.gif) from the sheets.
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
PEOPLES = ["human", "elf", "wizard", "halfling", "dwarf"]
BODIES = [f"{p}-{s}" for p in PEOPLES for s in ("m", "f")]
REF = "human-m"
DOWN, RIGHT, UP = 0, 1, 2
VIEWS = {"down": DOWN, "right": RIGHT, "up": UP}
# Styles a shape pass has finished: never written again, not even with --force. hair-short
# is approved; the 14 styles of package H1 were shaped by hand in package H1b, after which
# the human male's sheets are the source and hair-derive.py writes the other bodies.
FROZEN = {"short"}
BOB = [0, 1, 0, 1]
# A tail's sideways swing per frame, by row (down, right, up).
SWING = {DOWN: [0, 1, 0, -1], RIGHT: [0, -1, 0, -1], UP: [0, -1, 0, 1]}

# The styles, in the order of the note 121 table. Each view is (first row, lines), on the
# human male idle cell: '#' front, '+' back, '*' front tail, '%' back tail, 'A' to 'F' a
# front pixel of step 0 to 5, 'a' to 'f' a back one. `texture`: plain, strands, curls,
# waves.
STYLES = {
    "crop": dict(texture="plain", down=(6, """
....########....
...##########...
...##########...
...##########...
...##########...
...###.##.###...
...#........#...
"""), right=(6, """
....#######.....
...#########....
...##########...
...##########...
...#########....
...#######......
...####.........
...###..........
...##...........
...##...........
....#...........
"""), up=(6, """
....########....
...##########...
...##########...
...##########...
...##########...
...##########...
...##########...
...##########...
...##########...
....########....
.....######.....
""")),
    "messy": dict(texture="plain", down=(3, """
.....#....#.....
...#.##..###.#..
...###########..
..############..
.##############.
..############..
.#############..
..############..
..############..
..###.##.##.##..
..#.#..#...#.#..
"""), right=(3, """
......#..#......
....#.##.###....
....##########..
...############.
..############..
.#############..
..#############.
.##############.
..############..
..###########...
..#########.#...
.####...........
..####..........
...###..........
....#.#.........
"""), up=(3, """
.....#....#.....
...#.##..###.#..
...###########..
..############..
.##############.
..############..
.#############..
..############..
..############..
..############..
..############..
..############..
...##########...
...##########...
....#.####.#....
""")),
    "side-part": dict(texture="plain", down=(5, """
....########....
...##A#######...
..###A########..
..###A########..
..##A##########.
..##.##########.
..#...#########.
..#.....######..
..#.......###...
"""), right=(5, """
.....#######....
....#########...
...###########..
..#############.
..#############.
..############..
..#########.....
..########......
..#######.......
..####..........
..####..........
...###..........
....##..........
"""), up=(5, """
....########....
...##A#######...
..###A########..
..###A########..
..############..
..############..
..############..
..############..
..############..
...##########...
...##########...
...##########...
....########....
""")),
    "quiff": dict(texture="plain", down=(3, """
.....######.....
....########....
...##########...
...##########...
..############..
..############..
..############..
..############..
..############..
..##.##..##.##..
..#..........#..
"""), right=(3, """
........######..
.......#######..
.....##########.
....###########.
...###########..
..############..
..###########...
..###########...
..##########....
..########......
..######........
..####..........
...###..........
....##..........
"""), up=(3, """
.....######.....
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
..############..
..############..
..############..
...##########...
...##########...
....########....
""")),
    "bowl": dict(texture="plain", down=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
..############..
..############..
..##........##..
..##........##..
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..#############.
..#############.
..#############.
..###########...
..#####.........
..#####.........
..#####.........
"""), up=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
..############..
..############..
..############..
..############..
..############..
""")),
    "curls-short": dict(texture="curls", down=(4, """
....#.##.##.....
...##########...
..############..
.##############.
.##############.
..############..
.##############.
..############..
..###.##.##.##..
..#..#....#...#.
"""), right=(4, """
.....#.##.#.....
....#########...
...###########..
..#############.
.##############.
..#############.
.##############.
..###########...
.#########......
..########......
.#####..........
..####..........
.####...........
..##............
"""), up=(4, """
....#.##.##.....
...##########...
..############..
.##############.
..############..
.##############.
..############..
.##############.
..############..
.##############.
..############..
...##########...
...#.######.#...
""")),
    "curls-mop": dict(texture="curls", down=(3, """
...#.######.#...
..############..
.##############.
################
.##############.
################
.##############.
################
.##############.
###.########.###
.##.##.##.#..##.
###..........###
.##..........##.
##............##
.#............#.
"""), right=(3, """
....#.####.#....
...###########..
..#############.
.###############
################
.###############
################
.##############.
#############...
.###########....
###########.....
.#####..........
#####...........
.####...........
#####...........
.##.#...........
"""), up=(3, """
...#.######.#...
..############..
.##############.
################
.##############.
################
.##############.
################
.##############.
################
.##############.
################
.##############.
..############..
...#.######.#...
""")),
    "bob": dict(texture="strands", down=(5, """
....########....
...####A#####...
..#####A######..
..#####A######..
..######A#####..
..#####..#####..
..####....####..
.####......####.
.###........###.
.###........###.
.###........###.
.###........###.
.###........###.
..##........##..
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..############..
..##########....
.##########.....
.#########......
.#######........
.#######........
.#######........
.#######........
..#####.........
"""), up=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
..############..
""")),
    "bob-fringe": dict(texture="strands", down=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
.##############.
.##############.
.###........###.
.###........###.
.###........###.
.###........###.
..##........##..
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..#############.
..#############.
.##############.
.###########....
.#######........
.#######........
.#######........
.#######........
..#####.........
"""), up=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
..############..
""")),
    "shoulder": dict(texture="strands", down=(5, """
....########....
...###A######...
..####A#######..
..####A#######..
..#####A######..
..####...#####..
..###.....####..
.###........###.
.###........###.
.##..........##.
.##..........##.
.##+........+##.
.##++......++##.
.##++......++##.
.##++++++++++##.
.##..........##.
..#..........#..
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..############..
.###########....
.#########......
.########.......
.#######........
.#######........
.######.........
.######.........
.######.........
.######.........
..#####.........
..####..........
"""), up=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
..############..
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
..############..
...#.##..##.#...
""")),
    "long": dict(texture="strands", down=(5, """
....########....
...####A#####...
..#####A######..
..#####A######..
..#####A######..
..####...#####..
..###......###..
.###........###.
.###........###.
.##..........##.
.##..........##.
.##++......++##.
.##++......++##.
.##++......++##.
.##++++++++++##.
+##++++++++++##+
+##++++++++++##+
++++++++++++++++
++++++++++++++++
++++++++++++++++
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..############..
.###########....
.#########......
.########.......
.#######........
.#######........
.######.........
.######.........
.######.........
.######.........
.#####..........
.#####..........
.#####..........
.#####..........
.#####..........
..####..........
..###...........
"""), up=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
..############..
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
.##############.
..############..
..############..
..############..
..############..
..############..
..############..
...##########...
""")),
    "long-wavy": dict(texture="waves", down=(5, """
....########....
...####A#####...
..#####A######..
..#####A######..
..#####A######..
..####...#####..
..###......###..
.###........###.
.###........###.
###..........###
###..........###
.##++......++##.
.##++......++##.
##+++......+++##
##++++++++++++##
+##++++++++++##+
+##++++++++++##+
++++++++++++++++
++++++++++++++++
.++++++++++++++.
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..############..
.###########....
.#########......
#########.......
#########.......
.#######........
.#######........
#######.........
#######.........
.######.........
.######.........
######..........
######..........
.#####..........
.#####..........
..###...........
"""), up=(5, """
....########....
...##########...
..############..
..############..
..############..
..############..
..############..
..############..
.##############.
.##############.
################
################
.##############.
.##############.
################
.##############.
.##############.
..############..
..############..
.##############.
..############..
..#.########.#..
""")),
    "ponytail": dict(texture="plain", down=(3, """
......####......
.....######.....
....########....
...##########...
..############..
..############..
..############..
..############..
..##########%%%.
..###......###%.
..##........##%.
..#..........#%.
.............%%.
.............%%.
"""), right=(5, """
..***######.....
.****#######....
.***##########..
.***###########.
.***############
.***###########.
.***########....
.***#####.......
.***####........
.***##..........
.***#...........
..***...........
..***...........
...**...........
"""), up=(5, """
....########....
...####**####...
..#####**#####..
..############..
..############..
..####****####..
..####****####..
..####****####..
..####****####..
...###****###...
...###****###...
....##****##....
......****......
......****......
......****......
.......**.......
""")),
    "low-tail": dict(texture="strands", down=(5, """
....########....
...####A#####...
..#####A######..
..############..
..############..
..#####..#####..
..####....####..
..###......###..
..##........##..
..##........##..
...#........#...
"""), right=(5, """
.....######.....
....########....
...##########...
..############..
..#############.
..############..
..##########....
..########......
..#######.......
..#######.......
..#######.......
..****..........
..****..........
..****..........
..****..........
..****..........
..****..........
..****..........
...***..........
...**...........
"""), up=(5, """
....########....
...####A#####...
..#####A######..
..############..
..############..
..############..
..############..
..############..
..############..
...##########...
...##########...
....###**###....
......****......
......****......
......****......
......****......
......****......
......****......
......****......
.......**.......
""")),
}
ORDER = ["short"] + list(STYLES)
FROZEN |= set(STYLES)  # shape pass done (H1b): the seed no longer writes any style


def cells(a):
    """A 108 by 64 sheet as {(row, frame): 36 by 16 cell}."""
    return {(r, f): a[r * H:(r + 1) * H, f * W:(f + 1) * W] for r in range(3) for f in range(4)}


def sheet(cs):
    a = np.zeros((3 * H, 4 * W), np.uint8)
    for (r, f), c in cs.items():
        a[r * H:(r + 1) * H, f * W:(f + 1) * W] = c
    return a


def shift(c, dy, dx, what=""):
    """A cell moved by (dy, dx); refuses to push a pixel out of the cell."""
    out = np.zeros_like(c)
    ys, xs = np.nonzero(c)
    ny, nx = ys + dy, xs + dx
    if len(ys) and (ny.min() < 0 or ny.max() >= H or nx.min() < 0 or nx.max() >= W):
        raise SystemExit(f"{what}: moved by {dy},{dx} the hair leaves the 16 by 36 cell")
    out[ny, nx] = c[ys, xs]
    return out


def layer(name, body, root=WALK):
    return px.read_indexed(os.path.join(root, body, f"{name}.png"))


HAIR = [px.INDEX_OF[("hair", s)] for s in range(6)]


def parse(view):
    """A view's lines as a 36 by 16 char grid ('.' empty)."""
    top, text = view
    g = np.full((H, W), ".", "<U1")
    for i, line in enumerate(text.strip("\n").split("\n")):
        if len(line) != W:
            raise SystemExit(f"grid line {top + i} is {len(line)} wide: {line!r}")
        g[top + i] = list(line)
    return g


def shade(g, kind, texture, ref_body):
    """The tones of one layer of a grid. kind: 'front' ('#', 'A'-'F'), 'back' ('+', 'a'-'f'),
    'tail' ('*'), 'btail' ('%'). Returns a 36 by 16 array of hair steps, -1 empty."""
    auto = {"front": "#", "back": "+", "tail": "*", "btail": "%"}[kind]
    explicit = "ABCDEF" if kind in ("front", "tail") else "abcdef"
    if kind in ("tail", "btail"):
        explicit = ""
    m = (g == auto) | np.isin(g, list(explicit)) if explicit else (g == auto)
    # Outline against what is outside this layer and its partner (front with its tail).
    partner = {"front": "*", "tail": "#", "back": "%", "btail": "+"}[kind]
    allm = m | (g == partner) | (np.isin(g, list("ABCDEF" if kind in ("front", "tail") else "abcdef")))
    out = np.full((H, W), -1, int)
    ys, xs = np.nonzero(m)
    if not len(ys):
        return out
    top, x0, x1 = ys.min(), xs.min(), xs.max()
    hx, hy = x0 + 0.32 * (x1 - x0), top + 2.0
    for y, x in zip(ys, xs):
        ch = g[y, x]
        if ch in "ABCDEFabcdef":
            out[y, x] = "abcdef".index(ch.lower())
            continue
        nbrs = [(y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)]
        outside = [(ny, nx) for ny, nx in nbrs
                   if not (0 <= ny < H and 0 <= nx < W) or not allm[ny, nx]]
        if outside:
            below = (y + 1, x) in outside and y + 1 < H and ref_body[y + 1, x] != 0
            only_below = below and len(outside) == 1
            out[y, x] = 1 if only_below and kind == "front" else 0
            continue
        d = ((x - hx) ** 2 + ((y - hy) * 1.3) ** 2) ** 0.5
        s = 5 if d < 1.6 else 4 if d < 3.2 else 3
        # Shadow down the right and along the bottom edge.
        if x + 2 < W and not allm[y, x + 2] and x > (x0 + x1) / 2:
            s = min(s, 2)
        if y + 2 < H and not allm[y + 2, x]:
            s = min(s, 2)
        if texture == "strands" and y > top + 5 and s == 3 and x % 3 == 1:
            s = 2
        elif texture == "waves" and y > top + 5 and s == 3 and (x + (y // 2) % 2) % 3 == 1:
            s = 2
        elif texture == "curls" and s in (3, 4):
            k = (x + 2 * y) % 4
            s = 4 if k == 0 else 2 if k == 2 else 3
        elif texture == "plain" and s == 3 and y > top + 4 and (x * 7 + y * 3) % 11 == 0:
            s = 2
        if kind in ("back", "btail"):
            s = max(1, s - 1)
        out[y, x] = s
    return out


def draw(style, ref_body):
    """{'back'|'front': {(row, frame): cell}} on the human male."""
    st = STYLES[style]
    res = {"back": {}, "front": {}}
    for vname, r in VIEWS.items():
        g = parse(st[vname])
        parts = {k: shade(g, k, st["texture"], ref_body[(r, 0)])
                 for k in ("front", "back", "tail", "btail")}
        for f in range(4):
            for lay, (main, tail) in (("front", ("front", "tail")), ("back", ("back", "btail"))):
                c = np.zeros((H, W), np.uint8)
                m = parts[main] >= 0
                c[m] = np.array(HAIR)[parts[main][m]]
                t = np.zeros((H, W), np.uint8)
                mt = parts[tail] >= 0
                t[mt] = np.array(HAIR)[parts[tail][mt]]
                t = shift(t, 0, SWING[r][f], f"{style} {vname} tail frame {f}")
                c = np.where(t != 0, t, c)
                res[lay][(r, f)] = shift(c, BOB[f], 0, f"{style} {vname} frame {f}")
    return res


def measure():
    """Per body: {(row, frame): (dy, dx)} from hair-short, and the elf ear masks."""
    ref = cells(layer("hair-short-front", REF))
    moves, ears = {}, {}
    for body in BODIES:
        own = cells(layer("hair-short-front", body))
        bod = cells(layer("body", body))
        human = cells(layer("body", "human-" + body[-1]))
        mv, ear = {}, {}
        for k in ref:
            best = None
            for dy in range(-6, 7):
                for dx in range(-2, 3):
                    try:
                        t = shift(ref[k], dy, dx)
                    except SystemExit:
                        continue
                    miss = int((t != own[k]).sum())
                    if best is None or miss < best[0]:
                        best = (miss, dy, dx, t)
            _, dy, dx, t = best
            mv[k] = (dy, dx)
            e = np.zeros((H, W), bool)
            if body.startswith("elf"):
                hb = shift(human[k], dy, dx)
                e = (bod[k] != 0) & (bod[k] != hb)
                e[16 + dy + BOB[k[1]]:] = False  # the head rows only: down to the eyes
                # Ear pixels that match the human's tone by chance: hair-short's own cut.
                e |= (t != 0) & (own[k] == 0)
            ear[k] = e
            cut = np.where(e, 0, t)
            if not np.array_equal(cut, own[k]):
                raise SystemExit(f"{body} {k}: hair-short is not the human male's moved by "
                                 f"{dy},{dx} with the ear cut ({int((cut != own[k]).sum())} px)")
        moves[body], ears[body] = mv, ear
    return moves, ears


def build():
    ref_body = cells(layer("body", REF))
    moves, ears = measure()
    out = {}
    for style in STYLES:
        drawn = draw(style, ref_body)
        for body in BODIES:
            for lay in ("back", "front"):
                cs = {}
                for k, c in drawn[lay].items():
                    dy, dx = moves[body][k]
                    c = shift(c, dy, dx, f"{style} on {body} {k}")
                    if lay == "front":
                        c = np.where(ears[body][k], 0, c)
                    cs[k] = c
                out[(body, style, lay)] = sheet(cs)
    return out


def write(out, root, force):
    todo = []
    for (body, style, lay), a in out.items():
        if style in FROZEN:
            raise SystemExit(f"refusing to write {style}: it is frozen")
        path = os.path.join(root, body, f"hair-{style}-{lay}.png")
        if os.path.exists(path) and not force:
            raise SystemExit(f"{path} exists; --force to rewrite (a shape pass would be lost)")
        todo.append((path, a))
    for path, a in todo:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        px.write_indexed(a, path)
    print(f"wrote {len(todo)} sheets for {len(STYLES)} styles on {len(BODIES)} bodies to {root}")


# Review ----------------------------------------------------------------------------------

REVIEW_BODIES = ["human-m", "human-f", "elf-f", "halfling-m", "dwarf-m", "wizard-f"]
UNDER = ["body", "boots", "trousers", "shirt"]


def rgba(a):
    return px.to_rgba(a).astype(np.float32)


def over(dst, src):
    m = src[..., 3:4] > 0
    return np.where(m, src, dst)


def figure(body, style, row, frame, root):
    """The composed 16 by 36 cell, RGBA, from the sheets on disk (the hair from root)."""
    c = np.zeros((H, W, 4), np.float32)
    names = [f"hair-{style}-back"] + UNDER + [f"hair-{style}-front"]
    for n in names:
        a = layer(n, body, root if n.startswith("hair-") and style != "short" else WALK)
        c = over(c, rgba(a[row * H:(row + 1) * H, frame * W:(frame + 1) * W]))
    return c


def review(root):
    os.makedirs(REVIEW, exist_ok=True)
    z, gap = 4, 2
    bg = np.array([214, 206, 184, 255], np.float32)
    cw = (3 * W + 2 * gap)  # down, right, up of one body
    cols = len(REVIEW_BODIES)
    img = np.zeros((len(ORDER) * (H + gap), cols * (cw + 4 * gap), 4), np.float32) + bg
    for i, style in enumerate(ORDER):
        for j, body in enumerate(REVIEW_BODIES):
            for v, row in enumerate((DOWN, RIGHT, UP)):
                y, x = i * (H + gap), j * (cw + 4 * gap) + v * (W + gap)
                c = figure(body, style, row, 0, root)
                img[y:y + H, x:x + W] = over(img[y:y + H, x:x + W], c)
    big = np.kron(img, np.ones((z, z, 1))).astype(np.uint8)
    Image.fromarray(big, "RGBA").save(os.path.join(REVIEW, "hair-1-15-4x.png"))
    styles = ["short", "messy", "bob-fringe", "long", "long-wavy", "ponytail", "low-tail",
              "curls-mop"]
    frames = []
    for f in range(4):
        fr = np.zeros((2 * (H + gap), len(styles) * 2 * (W + gap), 4), np.float32) + bg
        for i, style in enumerate(styles):
            for j, (body, row) in enumerate((("human-f", DOWN), ("halfling-m", DOWN),
                                             ("human-f", UP), ("halfling-m", RIGHT))):
                y, x = (j // 2) * (H + gap), (2 * i + j % 2) * (W + gap)
                fr[y:y + H, x:x + W] = over(fr[y:y + H, x:x + W], figure(body, style, row, f, root))
        frames.append(Image.fromarray(np.kron(fr, np.ones((z, z, 1))).astype(np.uint8), "RGBA")
                      .convert("RGB"))
    frames[0].save(os.path.join(REVIEW, "hair-1-15-walk.gif"), save_all=True,
                   append_images=frames[1:], duration=160, loop=0)
    print(f"review: {REVIEW}/hair-1-15-4x.png ({big.shape[1]} by {big.shape[0]}), "
          f"hair-1-15-walk.gif ({len(frames)} frames)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="rewrite seeded styles (not frozen)")
    ap.add_argument("--out", default=WALK, help="write the sheets here instead")
    ap.add_argument("--review", action="store_true", help="only write the review images (hair read from --out)")
    a = ap.parse_args()
    if a.review:
        review(a.out)
        return
    write(build(), a.out, a.force)


if __name__ == "__main__":
    main()
