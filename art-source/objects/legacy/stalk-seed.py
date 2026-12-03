# Stalk sets seed (note 119 step 12.2): objects/corn-0 to corn-3 and grain-0 to grain-3
# (and the two -wet sown pictures), the third and fourth generic crop sets beside the leaf
# and root sets, and a patch of crop-3-ripe.png. Corn is a tall upright stalk with broad
# arching blades, a tassel and, ripe, two husked cobs; grain (wheat) is three thin stems
# with narrow blades and, ripe, three seed heads on straw stems. Drawn on `leaf` (blades),
# `grain` (straw, tassel, awns) and, for the part the game tints, `root` (a cob, a head):
# the ripe pictures' root ramp pixels take the crop's colour (src/core/croplook.ts), the
# rest keeps its own. Each picture is 16 by 24, tile aligned like crop-0: the foot at
# x 7, y 20. Stage 0 is the sown ridge of root-0 (corn, tips at x 4 and 12) or three small
# tips (grain); the -wet picture is the dry one with soil recoloured to wet.
# The patch gives the leaf set's ripe fruits a full dark rim (they had it on the lower
# and right sides only), so a pale fruit keeps an outline on every side.
# Run once (python3 art-source/objects/legacy/stalk-seed.py); the PNGs are the source from
# then on and are not rewritten from here.
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(OBJ, "..", "tools"))
import px  # noqa: E402

W, H = 16, 24


class Canvas:
    def __init__(self):
        self.g = [[".."] * W for _ in range(H)]

    def put(self, x, y, tok):
        if 0 <= x < W and 0 <= y < H:
            self.g[y][x] = tok

    def part(self, pixels, ramp, ring=True):
        """pixels: {(x, y): step}. Ring of step 0 round the part, then the part."""
        if ring:
            for (x, y) in pixels:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if q not in pixels:
                        self.put(q[0], q[1], ramp + "0")
        for (x, y), s in pixels.items():
            self.put(x, y, ramp + str(s))


def blade(bx, by, d, length, rise, thick=2):
    """A blade from (bx, by) out to side d (+1 right, -1 left): it rises, then droops.
    The upper row is lit (step 4, tip 5), the lower is the shade (step 2)."""
    out = {}
    for t in range(length + 1):
        x = bx + d * t
        y = round(by - rise * math.sin(min(1.0, t / length) * math.pi * 0.62) * 1.0
                  + 0.0 * t)
        taper = 1 if t > length * 0.6 or t == 0 else thick
        out[(x, y)] = 5 if t == length else 4
        if taper == 2:
            out[(x, y + 1)] = 3 if t < length * 0.4 else 2
    return out


def line(x0, y0, x1, y1, step):
    out = {}
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for k in range(n + 1):
        t = k / n
        out[(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t))] = step
    return out


def stalk_px(top, x=7):
    out = {}
    for y in range(top, 21):
        out[(x, y)] = 4
        out[(x + 1, y)] = 2
    out[(x - 1, 20)] = 3
    out[(x + 2, 20)] = 2
    return out


def corn(stage):
    c = Canvas()
    if stage == 1:
        c.part(blade(7, 18, -1, 4, 3), "L")
        c.part(blade(8, 17, 1, 4, 3), "L")
        c.part(stalk_px(15), "L")
    elif stage == 2:
        c.part(blade(7, 17, -1, 6, 5), "L")
        c.part(blade(8, 13, 1, 6, 5), "L")
        c.part(stalk_px(8), "L")
        c.part(blade(7, 11, -1, 5, 4), "L")
    else:
        top = 5
        c.part(blade(8, 18, 1, 6, 5), "L")
        c.part(blade(7, 16, -1, 6, 5), "L")
        c.part(blade(8, 9, 1, 5, 4), "L")
        c.part(blade(7, 7, -1, 5, 4), "L")
        c.part(stalk_px(top), "L")
        # tassel: straw spikes at the top
        for dx, y0 in ((-1, 3), (0, 2), (1, 3), (2, 2)):
            c.part(line(7 + dx, top - 1, 7 + dx + (dx if dx else 0) // 2, y0, 2), "N", ring=False)
        c.put(7, top - 1, "N1")
        c.put(8, top - 1, "N1")
        # cobs: husk below, tinted body above, on the stalk's two sides
        for cx, cy, side in ((9, 11, 1), (3, 13, -1)):
            husk = {(cx + dx, cy + dy): (3 if dx == 0 else 2) for dx in (0, 1, 2) for dy in (2, 3, 4)}
            husk[(cx + (1 if side > 0 else 0), cy + 5)] = 3
            body = {(cx + dx, cy + dy): s for dx in (0, 1, 2) for dy, s in ((0, 5), (1, 4), (2, 3))
                    for s in [s - dx]}
            c.part(husk, "L")
            c.part(body, "Z")
    return c.g


def grain(stage):
    c = Canvas()
    stems = ((4, 20), (8, 20), (12, 20))
    if stage == 1:
        for x, h in ((3, 4), (7, 5), (11, 4)):
            c.part(line(x, 20, x, 20 - h, 4), "L", ring=False)
            c.put(x, 20 - h, "L6")
            c.put(x + 1, 20 - h + 2, "L5")
            c.put(x - 1, 20 - h + 3, "L5")
        c.put(8, 19, "L2")
    elif stage == 2:
        for x, top, d in ((4, 11, -1), (8, 8, 1), (12, 10, 1)):
            c.part(line(x, 20, x, top, 4), "L", ring=False)
            for k, (by, ln) in enumerate(((17, 3), (14, 3))):
                s = d if k == 0 else -d
                if by > top:
                    c.part(line(x, by, x + s * ln, by - 3, 5), "L", ring=False)
                    c.put(x + s * ln, by - 3, "L6")
    else:
        for x, top, d in ((4, 8, -1), (8, 5, 1), (12, 7, 1)):
            c.part(line(x, 20, x, top + 4, 2), "N", ring=False)
            c.put(x, 20, "N1")
        for x, top, d in ((4, 8, -1), (8, 5, 1), (12, 7, 1)):
            c.part(line(x, 17, x - d * 3, 14, 1), "N", ring=False)
        for x, top, d in ((4, 8, -1), (8, 5, 1), (12, 7, 1)):
            # the seed head: a 2 wide by 5 tall ear on the root ramp, awns each side
            body = {}
            for k in range(5):
                body[(x, top + k)] = 5 if k == 0 else 4
                body[(x + 1, top + k)] = 3 if k < 3 else 2
            c.part(body, "Z")
            c.put(x + 2, top + 1, "N2")
            c.put(x - 1, top + 2, "N2")
            c.put(x + 2, top + 3, "N1")
            c.put(x - 1, top + 4, "N1")
            c.put(x, top - 2, "N2")
            c.put(x + 1, top - 2, "N1")
    return c.g


def sown(tips):
    g = [[".."] * W for _ in range(H)]
    ridge = {19: "S3S4S4S4S3S4S4S4S4S4S4S4S3S3", 20: "S1S3S3S3S3S3S3S3S3S3S3S3S3S3S2S1",
             21: "S0S0S0S0S0S0S0S0S0S0S0S0S0S0"}
    for y, row in ridge.items():
        toks = [row[i:i + 2] for i in range(0, len(row), 2)]
        for k, t in enumerate(toks):
            x = k + (2 if y != 20 else 0)
            g[y][x] = t
    for x, y, t in tips:
        g[y][x] = t
    return g


def write(grid, name):
    rows = ["".join(r) for r in grid]
    idx, _, _ = px.from_text("\n".join(rows))
    px.write_indexed(idx, os.path.join(OBJ, name + ".png"))
    return idx


def wet(idx, name):
    out = idx.copy()
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            i = int(out[y, x])
            if i and px.RAMP_OF[i] == "soil":
                out[y, x] = px.INDEX_OF[("wet", px.STEP_OF[i])]
    px.write_indexed(out, os.path.join(OBJ, name + ".png"))


def patch_leaf_ripe():
    """Full dark rim on the leaf set's ripe fruit: the top and left sides too."""
    path = os.path.join(OBJ, "crop-3-ripe.png")
    idx = px.read_indexed(path).copy()
    z = {i for i in range(len(px.NAMES)) if px.RAMP_OF[i] == "root"}
    z0 = px.INDEX_OF[("root", 0)]
    fruits = [(4, 8), (11, 9), (7, 11), (3, 12), (11, 13)]
    for fx, fy in fruits:
        for q in ((-1, 0), (-1, 1), (0, -1), (1, -1)):
            x, y = fx + q[0], fy + q[1]
            if int(idx[y, x]) not in z:
                idx[y, x] = z0
    px.write_indexed(idx, path)


def main():
    # corn's sown picture is root-0's ridge (tips at x 4 and 12)
    base = px.read_indexed(os.path.join(OBJ, "root-0.png"))
    px.write_indexed(base, os.path.join(OBJ, "corn-0.png"))
    wet(base, "corn-0-wet")
    g0 = [(3, 17, "L4"), (3, 18, "L3"), (7, 16, "L4"), (7, 17, "L3"), (7, 18, "L2"),
          (11, 17, "L4"), (11, 18, "L3")]
    idx = write(sown(g0), "grain-0")
    wet(idx, "grain-0-wet")
    for s in (1, 2, 3):
        write(corn(s), f"corn-{s}")
        write(grain(s), f"grain-{s}")
    patch_leaf_ripe()


if __name__ == "__main__":
    main()
