"""The hand pass on the keepsake drafts: pixels placed by hand over the seed's PNGs.

Every piece starts from the draft as committed at SEED (read with `git show`), so a run always
gives the same result. After this pass the PNGs are the source and `seed.py` stays frozen.

    python3 art-source/keepsakes/hand.py
"""
import io
import os
import subprocess

import numpy as np
from PIL import Image

from kit import HERE, IDX, ROOT, canvas, dot, layer, mirror, outline, over, part, px, rect

SEED = "145d8fba"


def draft(name):
    rel = os.path.relpath(os.path.join(HERE, name + ".png"), ROOT)
    data = subprocess.run(["git", "show", f"{SEED}:{rel}"], cwd=ROOT, check=True,
                          capture_output=True).stdout
    return np.array(Image.open(io.BytesIO(data)), np.uint8)


def save(name, a):
    px.write_indexed(a, os.path.join(HERE, name + ".png"))


def pot():
    """Three hooked stems, three hanging bells over a solid clump of strap leaves."""
    a = draft("snowdrop-pot-0")
    a[:20] = 0
    b = canvas(16, 32)
    layer(b, [
        "........&&......",  # 6 the tall stem arches over
        ".......&..&&....",  # 7
        ".......&........",  # 8
        "...&...&........",  # 9
        "..&.&..&........",  # 10
        "....&..&.....&..",  # 11
        "....&..&....&.&.",  # 12
        "....&..&...&....",  # 13
        "..@.&..&...&....",  # 14
        "..@%&.%&..%&....",  # 15
        "..%&-%&-%.&-&=..",  # 16 the leaves, dark green between the blades
        "..%&-&%-&%-&-=..",  # 17
        "...%-&&-%&-&=...",  # 18
        "...&-&=-&=-&=...",  # 19
        "....=-==-=-=....",  # 20
    ], 0, 6)
    over(a[:21], outline(b)[:21])
    for x, y in ((10, 8), (1, 11), (12, 13)):
        part(a, [".P.", "PPp", "PpF", "P.F"], x, y)
        dot(a, "%", (x + 1, y))
    part(a, [".hhhhhhhhhh."], 2, 21)
    save("snowdrop-pot-0", a)


def shelf():
    """The ammonite gets its spiral; the scattered glints become two short glass streaks."""
    a = draft("finders-shelf-0")
    for x, y in ((6, 8), (5, 9), (4, 10), (25, 8), (24, 9), (27, 12), (26, 13)):
        a[y, x] = IDX["h" if y < 9 else "g"]
    rect(a, "g", 3, 9, 10, 15)
    part(a, [".WWWw.", "WVVVvw", "WVWWVw", "WVWVVw", "wVvvvv", ".wwwv."], 4, 10)
    dot(a, "f", (6, 7), (5, 8), (4, 9), (26, 19), (27, 19), (25, 20))
    dot(a, "e", (28, 9), (27, 10), (26, 11))
    save("finders-shelf-0", a)


def taller(a, at, extra, h):
    """`a` in a picture `h` high, standing on its bottom, with row `at` repeated `extra` times."""
    b = canvas(a.shape[1], h)
    grown = np.concatenate([a[:at], np.repeat(a[at:at + 1], extra, axis=0), a[at:]])
    b[h - grown.shape[0]:] = grown
    return b


def scarecrow():
    """A darker felt for the Sunday hat, and a longer stake so it stands over the crops."""
    for i in range(3):
        a = draft(f"scarecrow-{i}")
        hat = a[:8, 9:23]
        old = hat.copy()
        for frm, to in (("q", "o"), ("o", "z"), ("z", "Z")):
            hat[old == IDX[frm]] = IDX[to]
        a = taller(a, 29, 6, 40)
        a[31:] = 0
        part(a, ["ef"] * 8, 15, 31)  # one slim round stake
        save(f"scarecrow-{i}", a)


def bunting():
    """Poles that stand over a person's head."""
    for i in range(4):
        save(f"bunting-{i}", taller(draft(f"bunting-{i}"), 22, 8, 40))


def ribbon():
    """A scalloped rosette with a gold boss and two swallow tailed ribbons."""
    a = draft("prize-ribbon-0")
    rect(a, "W", 3, 9, 12, 24)
    rect(a, "c", 3, 9, 12, 9)
    rect(a, "c", 3, 9, 3, 24)
    layer(a, [
        ".432..432.",
        ".432..432.",
        "4432..4321",
        "432....321",
        "4.2....3.1",
    ], 3, 19)
    part(a, [
        "..n..n..",
        ".BnnnnM.",
        "BnuyyumM",
        ".nYYyuM.",
        ".nYyuUm.",
        "BnuuUUmM",
        ".mmmmmM.",
        "..M..M..",
    ], 4, 11)
    save("prize-ribbon-0", a)


def weathercock():
    """A cock that reads as one: red comb, a neck, and tail plumes curling clear of the head."""
    side = [
        "..........3...",
        ".........333..",
        ".YY.......Aa..",
        "YyyY.....AOaYY",
        "yu.yY....AAa3.",
        "u...yY...Aa32.",
        ".YY..yu.AAab..",
        "...yuuAAAaab..",
        ".....uAaaaab..",
        "......aaaabb..",
        ".......bbcc...",
        "........yu....",
        ".......uuUU...",
    ]
    quarter = [
        "........3...",
        ".......333..",
        "..YY....Aa..",
        ".YyyY..AOaOY",
        ".u..yY.Aaya.",
        ".YY.uy.AAa3.",
        "...yuu.Aab..",
        "....uAAAaab.",
        ".....AAaaab.",
        ".....aaaabb.",
        "......bbc...",
        "......yu....",
        ".....uuUU...",
    ]
    for i, (grid, x, flip) in {0: (side, 1, False), 1: (quarter, 2, False),
                               3: (quarter, 2, True), 4: (side, 1, True)}.items():
        a = draft(f"weathercock-{i}")
        a[:16] = 0
        b = canvas(16, 48)
        layer(b, grid, x, 5)
        b = outline(b)
        if flip:
            b = mirror(b)
        # keep the arrow below, which the bird's feet stand on
        over(a, b)
        save(f"weathercock-{i}", a)
    for i in (2, 5):
        a = draft(f"weathercock-{i}")
        a[a == IDX["5"]] = IDX["3"]
        a[a == IDX["4"]] = IDX["2"]
        save(f"weathercock-{i}", a)


def bird_table():
    """A lighter tray so the seed and the birds stand out of it."""
    for i in range(5):
        a = draft(f"bird-table-{i}")
        inner = a[15:19, 4:20]
        inner[inner == IDX["d"]] = IDX["c"]
        if i == 1:  # the one flying in shows its raised wings
            a = draft("bird-table-0")
            a[15:19, 4:20][a[15:19, 4:20] == IDX["d"]] = IDX["c"]
            bird = px.read_indexed(os.path.join(HERE, "..", "objects", "bird-up.png"))
            b = canvas(24, 32)
            b[3:3 + bird.shape[0], 5:5 + bird.shape[1]] = bird
            over(a, b)
        save(f"bird-table-{i}", a)


def main():
    pot()
    shelf()
    scarecrow()
    bunting()
    ribbon()
    weathercock()
    bird_table()


if __name__ == "__main__":
    main()
