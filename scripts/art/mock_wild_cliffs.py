#!/usr/bin/env python3
"""mock_wild_cliffs: a 40 by 26 tile scene from the exported wild cliff pieces (note 147, A1).

Reads only art/ (run the art export first) and places the pieces by the rules written in
src/core/wildcliff.ts, brown on the left and grey on the right, with the farm's own cliff, a
Scots pine and the player for size. Writes a1-<season>.png (1x) and a1-<season>-3x.png to
art-source/build/review/wild/ (git ignored).
"""
import json
import os
import sys

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "art-source", "build", "review", "wild")
T = 16
# `#` rock mass with a grass top, `o` rock mass with a bare top, `F` the farm's cliff.
SCENE = """
........................................
........................................
....########...########oooooooooooo.....
....########...########ooooooooooooo....
....###################ooooooooooooo....
...####################ooooooooooooo....
...####################ooooooooooooo....
...####################ooooooooooooo....
...####################ooooooooooooo....
...####################ooooooooooooo....
...####################ooooooooooooo....
...########..##########oo......ooooo....
...########....................ooooo....
...########....................ooooo....
...########.............................
........................................
................######..................
................######.....ooooo........
................######.....ooooo........
.FFFFFFFFFF.....######.....ooooo..ooo...
.FFFFFFFFFF.....######.....ooooo..ooo...
.FFFFFFFFFF................ooooo..ooo...
........................................
........................................
........................................
........................................
""".strip().split("\n")
GREY_FROM = 23
ROWS = {"tall": 5, "short": 3, "low": 2}


def rnd(x, y, salt):
    h = (x * 374761393 + y * 668265263 + salt * 2147483647) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65536


class Art:
    def __init__(self):
        self.where = {}

    def load(self, *paths):
        for path in paths:
            with open(os.path.join(ROOT, "art", path + ".json")) as f:
                meta = json.load(f)
            img = Image.open(os.path.join(ROOT, "art", path + ".png")).convert("RGBA")
            cw, ch = meta["cell"]
            cols = img.width // cw
            for i, n in enumerate(meta["names"]):
                box = (i % cols * cw, i // cols * ch, i % cols * cw + cw, i // cols * ch + ch)
                at = meta.get("anchors", {}).get(n, [cw // 2, ch - 1])
                self.where[n] = (img, box, at)

    def pic(self, key):
        img, box, at = self.where[key]
        return img.crop(box), at


def mass(x, y):
    return 0 <= y < 26 and 0 <= x < 40 and SCENE[y][x] in "#o"


def scene(season, base=None):
    """The cliffs of SCENE and the things for size; over `base` (a 40 by 26 tile picture) only the cliffs."""
    art = Art()
    art.load(f"ground/ground-grass-{season}", f"objects/cliff-{season}", f"trees/trees-{season}",
             *(f"objects/wildcliff-{k}{season}" for k in ("", "tiles-", "grey-", "grey-tiles-")))
    img = base or Image.new("RGBA", (40 * T, 26 * T))

    def tile(key, x, y):
        p, _ = art.pic(key)
        img.alpha_composite(p, (x * T, y * T))

    def stand(key, cx, foot):
        p, (ax, ay) = art.pic(key)
        x, y = cx - ax, foot - 1 - ay
        sx, sy = max(0, -x), max(0, -y)
        img.alpha_composite(p, (x + sx, y + sy), (sx, sy))

    full = [k for k in art.where if k.startswith(f"ground-grass-{season}-full")]
    for y in range(0 if base else 26):
        for x in range(40):
            tile(full[int(rnd(x, y, 1) * len(full))], x, y)

    fam = lambda x: f"wildcliff-grey-{season}-" if x >= GREY_FROM else f"wildcliff-{season}-"
    foot = {}
    for x in range(40):
        for y in range(26):
            if mass(x, y) and not mass(x, y + 1):
                top = y
                while mass(x, top - 1):
                    top -= 1
                d = y - top + 1
                foot[x, y] = "tall" if d > 7 else "short" if d > 3 else "low"
    for (x, y) in list(foot):  # one height along a run: the lowest its thinnest column allows
        run, q = [], x
        while (q, y) in foot and (not run or mass(q, y)):
            run.append(q)
            q += 1
        least = min((foot[q, y] for q in run), key=ROWS.get)
        for q in run:
            foot[q, y] = least
    covered = {(x, y - k) for (x, y), h in foot.items() for k in range(ROWS[h])}
    for y in range(26):
        for x in range(40):
            if mass(x, y) and SCENE[y][x] == "o":
                # Kept 4 pixels in from an open side, so no top shows outside the rough rims;
                # under a face only its upper 4 pixels, behind the lip.
                if (x, y) in covered and (x, y - 1) in covered:
                    continue
                box = (0 if mass(x - 1, y) else 4, 0 if mass(x, y - 1) else 4,
                       16 if mass(x + 1, y) else 12, 4 if (x, y) in covered else 16)
                if box[1] < box[3]:
                    p, _ = art.pic(fam(x) + f"top-{x % 4 + y % 4 * 4 + 1}")
                    img.alpha_composite(p.crop(box), (x * T + box[0], y * T + box[1]))
                if rnd(x, y, 3) < 0.12 and (x, y) not in covered:
                    tile(fam(x) + "mark-" + "abcd"[int(rnd(x, y, 4) * 4)], x, y)
                for n, dx, dy in (("l", -1, 0), ("r", 1, 0), ("u", 0, -1), ("d", 0, 1)):
                    if mass(x + dx, y + dy) and SCENE[y + dy][x + dx] == "#":
                        tile(fam(x) + "fringe-" + n, x, y)
    # The rims: sides, back edge and corners on the top's outer cells, and the sides again where
    # a wall runs on past a neighbour's face.
    beside_l, beside_r = {}, {}
    for (x, y), h in foot.items():
        for k in range(ROWS[h]):
            if mass(x + 1, y + 1) and mass(x + 1, y - k):
                beside_l[x + 1, y - k] = k == ROWS[h] - 1
            if mass(x - 1, y + 1) and mass(x - 1, y - k):
                beside_r[x - 1, y - k] = k == ROWS[h] - 1
    for y in range(26):
        for x in range(40):
            if not mass(x, y) or (x, y) in covered:
                continue
            n, w, e = not mass(x, y - 1), not mass(x - 1, y), not mass(x + 1, y)
            v = "abc"[int(rnd(x, y, 5) * 3)]
            f = fam(x)
            if n and w:
                tile(f + "back-l", x, y)
            elif n and e:
                tile(f + "back-r", x, y)
            else:
                if n:
                    tile(f + "back-" + v, x, y)
                if w:
                    tile(f + "west-" + v, x, y)
                if e:
                    tile(f + "east-" + v, x, y)
            if not n and not w and not mass(x - 1, y - 1):
                tile(f + "nook-l", x, y)
            if not n and not e and not mass(x + 1, y - 1):
                tile(f + "nook-r", x, y)
    # The faces, back to front; two plain columns in a row may become one wide picture.
    skip, last = set(), {}

    def beside(x, y):
        """The side rims of column x next to its neighbours' faces, before its own face."""
        for k in range(26):
            v = "abc"[int(rnd(x, y - k, 5) * 3)]
            if (x, y - k) in beside_l and (x, y - k) not in covered:
                tile(fam(x) + ("turn-r" if beside_l[x, y - k] else "west-" + v), x, y - k)
            if (x, y - k) in beside_r and (x, y - k) not in covered:
                tile(fam(x) + ("turn-l" if beside_r[x, y - k] else "east-" + v), x, y - k)

    for (x, y), h in sorted(foot.items(), key=lambda i: (i[0][1], i[0][0])):
        beside(x, y)
        if (x, y) in skip:
            continue
        def plain(q):
            return ((q, y) in foot and foot[q, y] == h and (q - 1, y) in foot and (q + 1, y) in foot)
        if x == GREY_FROM and (x + 1, y) in foot:  # the change from brown to grey rock
            stand(fam(x) + f"{h}-blend", (x + 1) * T, (y + 1) * T)
            skip.add((x + 1, y))
            continue
        if not mass(x - 1, y):
            n = "end-l"
        elif not mass(x + 1, y):
            n = "end-r"
        elif mass(x - 1, y + 1):
            n = "in-l"
        elif mass(x + 1, y + 1):
            n = "in-r"
        else:
            r = rnd(x, y, 7)
            if h != "low" and plain(x) and plain(x + 1) and r < 0.3 and fam(x) == fam(x + 1):
                n = "wide-a" if r < 0.13 else "wide-b"
                skip.add((x + 1, y))
                stand(fam(x) + f"{h}-{n}", (x + 1) * T, (y + 1) * T)
                continue
            r = rnd(x, y, 8)
            n = ("a", "b", "c", "d", "a", "b", "c", "d", "a", "b", "c", "d", "foot", "moss",
                 "crack")[int(r * 15)]
            if n == last.get(y):  # never the same picture twice running
                n = {"a": "c", "b": "d", "c": "b", "d": "a"}.get(n, "a")
        last[y] = n
        stand(fam(x) + f"{h}-{n}", x * T + 8, (y + 1) * T)
    if base:
        return img
    # For size: the farm's cliff, a Scots pine and the player.
    run = ["end-l", "a", "b", "a", "c", "foot", "d", "a", "b", "end-r"]
    for k, n in enumerate(run):
        stand(f"cliff-{season}-{n}", (1 + k) * T + 8, 22 * T)
    stand(f"tree-pine-grown-{season}", 24 * T, 16 * T)
    stand(f"tree-pine-grown-{season}", 13 * T, 20 * T)
    who = Art()
    layers = [f"people-human-m-{p}" for p in ("body", "eyes", "trousers", "boots", "shirt")]
    who.load(*(f"people/human-m/{p}" for p in layers), "people/human-m/people-human-m-hair-short-front")
    for p in layers + ["people-human-m-hair-short-front"]:
        key = next((k for k in who.where if k == f"{p}-down-0"), None)
        if key:
            pic, (ax, ay) = who.pic(key)
            for fx, fy in ((13, 13), (24, 20), (8, 23)):
                img.alpha_composite(pic, (fx * T, fy * T - pic.height))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    for season in sys.argv[1:] or ("spring", "summer", "fall", "winter"):
        img = scene(season)
        img.save(os.path.join(OUT, f"a1-{season}.png"))
        img.resize((img.width * 3, img.height * 3), Image.NEAREST).save(
            os.path.join(OUT, f"a1-{season}-3x.png"))
    print("wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
