"""V6n2 (note 136, V6): the hand shape pass on the restored village hall key frame. Run once (the PNGs
are the source afterwards; the seed `seed_hall.py` is frozen). Writes into this folder:

- `reward-seat` (a keystone: a stone arch segment on an oak plinth) and `reward-water` (a model steam
  ferry on a blue stand), both redrawn;
- `herb-shelf-hall` (the elf herb shelf recoloured from limewash and cream to the hall's oak);
- `floor-hall-rush`, `floor-hall-planks`, `floor-hall-slate` (the player coverings, remapped and stained
  by hand: the rush is cut a third in contrast and warmed to tan; each has worn and stained patches);
- `runner-v` (the Outpost runner turned upright and made symmetric, flat light);
- `chimney-breast` (96x48 dressed stone with a cornice, set behind the hearth; the plaque's shadow and its
  brass pins are drawn into it) and `plaque` cut to 14 rows so it sits on the hood;
- the five hangings and the banner pair dressed by hand: a twill, two folds, a diamond band top and bottom,
  gold tassels at the rod ends.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hand_v6g as g  # noqa: E402

h, ks, px = g.h, g.ks, g.px
K, Sd, Au, Cl, Cr, Th, Bk, O, O1, I = h.K, h.Sd, h.Au, h.Cl, h.Cr, h.Th, h.Bk, h.O, h.O1, h.I
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
INT = os.path.join(ROOT, "art-source", "interiors")
put, new = g.put, g.new


def Wa(s):
    return I("water", s)


def Gn(s):
    return I("lawn", s)


def load(n):
    return px.read_indexed(os.path.join(HERE, n + ".png")).copy()


def save(n, a):
    px.write_indexed(a, os.path.join(HERE, n + ".png"))


def up(i):
    if not i:
        return i
    return px.INDEX_OF.get((px.RAMP_OF[i], px.STEP_OF[i] + 1), i)


def dn(i):
    if not i:
        return i
    s = px.STEP_OF[i]
    return px.INDEX_OF[(px.RAMP_OF[i], s - 1)] if s > 0 else i


def art(rows, legend):
    a = np.zeros((len(rows), len(rows[0])), np.uint8)
    for y, r in enumerate(rows):
        assert len(r) == a.shape[1], (y, len(r))
        for x, c in enumerate(r):
            if c in legend:
                a[y, x] = legend[c]
    return a


# ------------------------------------------------------------------ keystone (24x32)
def keystone():
    a = new(24, 32)
    a[25:32, 0:24] = O
    a[26:31, 1:23] = Sd(2)
    a[26, 1:23] = Sd(4)
    a[27, 1:23] = Sd(3)
    a[28:30, 7:17] = Au(3)  # a brass plate
    a[29, 7:17] = Au(2)
    a[28, 7:17] = Au(4)
    cx, cy = 11.5, 25.0
    tones = [K(2), K(3), K(4), K(4), K(3)]  # right (shade) to left (lit); the middle one is the keystone
    for y in range(0, 25):
        for x in range(24):
            dx, dy = x - cx, cy - y - 0.5
            r = np.hypot(dx, dy)
            ang = np.degrees(np.arctan2(dy, dx))
            if ang < 0:
                continue
            seg = min(int(ang // 36), 4)
            key = seg == 2
            rout, rin = (13.8 if key else 11.6), 6.0
            if not (rin <= r <= rout):
                continue
            tone = tones[seg] if not key else K(4)
            if r > rout - 1.0 or r < rin + 0.8:
                tone = O if r > rout - 1.0 else K(1)
            else:
                for b in range(1, 5):  # the radial joints
                    if abs(ang - b * 36) * r * np.pi / 180 < 0.6:
                        tone = K(1)
            if key and r > 11.0 and tone not in (O, K(1)):
                tone = K(3)  # the keystone stands proud: its outer part a step down in shade
            a[y, x] = tone
    a[12:15, 10:14] = Au(3)  # a brass mark inlaid in the keystone
    a[12, 10:14] = Au(4)
    a[14, 10:14] = Au(2)
    return a


# ------------------------------------------------------------------ model ferry (16x24)
def ferry():
    rows = [
        "................",
        "................",
        "......oo........",
        ".....oddo.......",
        ".....odro.......",
        ".....odro.......",
        ".....oddo.......",
        "...oooooooo.....",
        "...oCCCCCCCo....",
        "...oCwCCwCCo....",
        "...oCCCCCCCo....",
        ".ooooooooooooo..",
        "oHHHHHHHHHHHHHo.",
        "ohhhhhhhhhhhhho.",
        ".ohgggggggggho..",
        "..ohhhhhhhhho...",
        "...ooooooooo....",
        "................",
        "wWwWwWwWwWwWwWwW",
        "WwWwWwWwWwWwWwWw",
        "SSSSSSSSSSSSSSSS",
        "ssssssssssssssss",
        "ssssssssssssssss",
        "dddddddddddddddd",
    ]
    lg = {"o": O, "d": Bk(3), "r": Cl(3), "C": Cr(4), "w": Wa(3), "W": Wa(4), "H": Sd(4), "h": Sd(3), "g": Au(3),
          "S": Sd(4), "s": Sd(2)}
    a = art(rows, lg)
    a[9, 5] = Wa(5)
    a[9, 8] = Wa(5)
    a[18, 0:16:2] = Wa(5)
    return a


# ------------------------------------------------------------------ herb shelf and floors
def herb_shelf():
    a = px.read_indexed(os.path.join(INT, "elf", "herb-shelf-0.png")).copy()
    m = {}
    for i in set(a.flatten().tolist()):
        if not i:
            continue
        r, s = px.RAMP_OF[i], px.STEP_OF[i]
        if r == "cream":
            m[i] = Sd(s)
        elif r == "limewash":
            m[i] = Sd(4) if s < 6 else Sd(5)
    out = a.copy()
    for src, dst in m.items():
        out[a == src] = dst
    return out


STAIN = {  # (cx, cy, rx, ry, dir): dir -1 darker (damp, grime), +1 lighter (worn); long and thin, like scuffs
    "rush": [(34, 30, 10, 2, 1)],
    "planks": [(14, 12, 12, 1.6, -1), (34, 36, 10, 1.6, 1)],
    "slate": [(30, 14, 9, 2, 1), (14, 36, 10, 2, -1)],
}


def stain(a, spots):
    out = a.copy()
    for cx, cy, rx, ry, d in spots:
        for y in range(48):
            for x in range(48):
                q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                q += 0.35 * (((x * 7 + y * 13) % 5) / 5 - 0.4)
                if q < 1 and out[y, x]:
                    out[y, x] = dn(out[y, x]) if d < 0 else up(out[y, x])
    return out


def floors():
    r = px.read_indexed(os.path.join(INT, "coverings", "floor-rush.png")).copy()
    t5, t6 = I("thatch", 5), I("thatch", 6)
    q = r.copy()
    q[r == t6] = t5  # the lit weave drops a step: three tones become two, the contrast is cut by a third
    for y in range(48):  # and every sixth lit weave row dips to the dark tan, so the plait stays alive
        for x in range(48):
            if q[y, x] == t5 and (x // 3 + y) % 6 == 0:
                q[y, x] = I("thatch", 4)
    save("floor-hall-rush", stain(q, STAIN["rush"]))
    for n in ("planks", "slate"):
        a = px.read_indexed(os.path.join(INT, "coverings", "floor-%s.png" % n)).copy()
        save("floor-hall-" + n, stain(a, STAIN[n]))


# ------------------------------------------------------------------ runner
def runner():
    a = np.rot90(px.read_indexed(os.path.join(HERE, "rug-runner.png"))).copy()
    a[:, 16:] = a[:, :16][:, ::-1]  # mirrored: the light is flat on a rug lying on the floor
    return a


# ------------------------------------------------------------------ chimney breast and plaque
def breast():
    a = np.full((48, 96), K(2), np.uint8)
    courses = [(2, 10), (10, 18), (18, 26), (26, 34), (34, 41), (41, 48)]
    joints = [[0, 17, 41, 66, 90, 96], [0, 9, 33, 52, 78, 96], [0, 22, 45, 70, 96], [0, 12, 30, 58, 83, 96],
              [0, 20, 40, 62, 88, 96], [0, 8, 28, 49, 75, 96]]
    for (y0, y1), js in zip(courses, joints):
        a[y0, :] = K(1)  # the joint above
        a[y0 + 1, :] = K(3)  # the lit arris
        for x in js[1:-1]:
            a[y0 + 1:y1, x] = K(1)
            a[y0 + 1:y1, x + 1] = K(3)
        for x0, x1 in zip(js[:-1], js[1:]):  # block faces vary a step
            if ((x0 * 3 + y0) // 7) % 3 == 0:
                a[y0 + 2:y1, x0 + 2:x1 - 1] = K(2) if y0 % 2 else K(3)
            if (x0 + y0) % 5 == 0:
                a[y1 - 3, x0 + 4:x0 + 7] = K(2)  # a chip
    a[0, :] = K(4)  # the cornice: a lit lip, a shadow beneath
    a[1, :] = K(2)
    a[2, :] = K(1)
    a[:, 0] = K(1)
    a[:, 95] = K(1)
    a[:, 1] = K(4)
    a[:, 94] = K(2)
    a[2:48, 94:96] = K(1)
    # the plaque (88x14) sits at x 4..91, y 2..15 of the breast: its shadow falls down and right
    a[16, 6:93] = K(1)
    a[17, 8:92] = K(2)
    a[3:16, 92:94] = K(1)
    put(a, 8, 2, Au(3))
    put(a, 9, 2, Au(2))
    put(a, 8, 93, Au(3))
    put(a, 9, 93, Au(2))
    # the plaque's own footing: a short oak corbel under each end
    for x0 in (6, 82):
        a[16:19, x0:x0 + 4] = Sd(2)
        a[16, x0:x0 + 4] = Sd(4)
    return a


def plaque_short():
    a = load("plaque")
    keep = [0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15]
    return a[keep]


# ------------------------------------------------------------------ hangings
def dress(name):
    a = load(name)
    hh, w = a.shape
    f = a[8, 5]  # the field (below the top fold, left of the emblem)
    border = a[3, w // 2]
    body = hh - 3 if name in ("hang-forager", "hang-hearth") else hh - 5
    for y in range(5, body - 1):  # twill
        for x in range(4, w - 4):
            if a[y, x] == f and (x + 2 * y) % 6 == 0:
                a[y, x] = dn(f)
    for fx in (w // 3 + 1, 2 * w // 3):  # two soft folds
        for y in range(5, body - 1):
            if a[y, fx] == f:
                a[y, fx] = dn(f)
                if a[y, fx + 1] == f and y % 2 == 0:
                    a[y, fx + 1] = up(f)
    band = [(1, 0), (0, 1), (2, 1), (1, 2)]
    for y0 in (6, body - 6):  # a diamond band top and bottom
        for x0 in range(5, w - 7, 4):
            for dx, dy in band:
                if a[y0 + dy, x0 + dx] == f or a[y0 + dy, x0 + dx] == dn(f):
                    a[y0 + dy, x0 + dx] = border
    for x in (0, w - 1):  # gold tassels at the rod ends
        a[3:6, x] = Au(3)
        a[6, x] = Au(2)
    save(name, a)


def main():
    save("reward-seat", keystone())
    save("reward-water", ferry())
    save("herb-shelf-hall", herb_shelf())
    floors()
    save("runner-v", runner())
    save("chimney-breast", breast())
    save("plaque", plaque_short())
    for n in ("hang-forager", "hang-larder", "hang-hearth", "banner-seat", "banner-hall"):
        dress(n)
    print("V6n2 hand pass done")


if __name__ == "__main__":
    main()
