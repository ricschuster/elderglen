"""Drafts of the pictures around The Runaway Cart (note 171). Frozen: `box_hand.py` is the hand
pass over them and the PNGs are the source, so this refuses to overwrite one without `--force`.

    python3 art-source/runaway-cart/box/box_seed.py [--force]
"""
import math
import os

from box_kit import IDX, ROOT, canvas, dot, kit, layer, outline, over, px, rows, save

PICS = {}

# ---------------------------------------------------------------- the cabinet
# The same maker's box: the foot, ledge, side pillars and brass gear of the first one, in walnut
# and blued steel. In place of the roof: a length of track with a cart wheel standing on it.
FIRST = px.read_indexed(os.path.join(ROOT, "art-source", "lantern-box", "lantern-box-0.png"))
WOOD = {("siding", 1): "!", ("siding", 2): "!", ("siding", 3): "U", ("siding", 4): "j",
        ("siding", 5): "j", ("siding", 6): "~",
        ("silver", 1): "-", ("silver", 2): "=", ("silver", 3): "~", ("silver", 4): "^",
        ("thatch", 2): "u", ("thatch", 4): "g", ("thatch", 5): "y", ("thatch", 6): "z"}
RIM = ["....00000....", "..00~~~==00..", ".0~~00000==0.", ".0~0.....0=0.", "0~0.......0=0",
       "0~0.......0=0", "0=0.......0=0", "0=0.......0-0", "0=0.......0-0", ".0=0.....0-0.",
       ".0==00000--0.", "..00==---00..", "....00000...."]
QUARTER = {0: [(1, 0), (2, 0), (3, 0)], 1: [(1, 0), (2, 1), (3, 2)], 2: [(0, 1), (1, 2), (2, 3)]}
# 17 x 13 behind the glass. The track is one wave of 18 pixels, 3 pixels further on each frame.
SKY = ["{{{{{{{{{{{{{{{{{", "{zz{{{{{{{{{^{{{{", "{zz{{{{{{{{^W^{{{", "{{{{{{{{{{[W^[){{", "]]]{]]]{][[[[)[)]",
       "]]][]]][[[[[[[)))", "]][[[][[[[[[)[[))", "][[[[[[[[[[[[)[))", "[[[[[[[[[)[[[[)))", "[[)[[[[[[[)[[[[))",
       "[[[[)[[[[[[[)[[))", "[[[[[[[[[[[[[[[))", "[[[[[[[[[[[[[[[))"]
CART = ["....j.j..", "...WWjW..", "W..WW0Wp.", ".WWWWWw..", "~~~~~~~~.", ".aaaaaa.."]
WAVE = 18


def track(x, frame):
    return 10 + int(math.floor(1.5 * math.sin(2 * math.pi * (x + 3 * frame) / WAVE) + 0.5))


def glass(frame):
    a = rows(SKY)
    for x in range(17):
        y = min(11, track(x, frame))
        a[y, x] = IDX["U" if (x + 3 * frame) % 3 == 0 else "z"]
        for k in range(y + 1, 13):
            a[k, x] = IDX["o" if k == y + 1 else "l"]
    c = 15 - 3 * frame  # the carrot comes in on the right and is eaten at the goat's mouth
    if c > 9:
        y = min(11, track(c, frame))
        dot(a, "o", (c, y - 5))
        dot(a, "$", (c, y - 4), (c, y - 3))
    y = min(min(11, track(4, frame)), min(11, track(8, frame)))
    layer(a, CART, 2, y - 7)
    for x in (4, 8):
        dot(a, "0", (x, min(11, track(x, frame)) - 1))
    return a


def cabinet(frame):
    a = canvas(32, 48)
    back = {px.INDEX_OF[k]: IDX[v] for k, v in WOOD.items()}
    for y in range(20, 48):
        for x in range(32):
            a[y, x] = back.get(FIRST[y, x], FIRST[y, x])
    a[20:35, 6:25] = IDX["="]
    a[20, 6:24] = a[20:34, 6] = IDX["^"]
    a[34, 6:25] = a[20:35, 24] = IDX["-"]
    layer(a, ["^" * 27, "~" * 27, "-" * 27], 2, 35)
    # The track on the roof: rail, then sleepers over the dark top beam.
    layer(a, ["." + "0" * 27 + ".", "0^" + "~" * 25 + "=0", "0" + "=" * 25 + "--0"], 1, 16)
    layer(a, ["0" + "hjU0" * 6 + "0", "0j" + "U" * 21 + "!0"], 3, 19)
    wheel = canvas(13, 13)
    for dx, dy in QUARTER[frame % 3]:
        for _ in range(4):
            dot(wheel, "g", (6 + dx, 6 + dy))
            dx, dy = -dy, dx
    layer(wheel, RIM)
    layer(wheel, [".y.", "yzg", ".u."], 5, 5)
    over(a, wheel, 9, 4)
    over(a, glass(frame), 7, 21)
    return a


for n in range(6):
    PICS[f"cart-box-{n}"] = cabinet(n)

PICS["icon-cart-box"] = rows([
    ".....0000.......", "....0~~==0......", "...0~0g.0=0.....", "...0~gzg0=0.....", ".000=0g.0-000...",
    "0^~~~====~~~=0..", ".0j00j00j00j0...", ".0~{{{{{{{{-0.0.", ".0~]]jjWW[[-00y0", ".0~]WWWWWp[-0=g0",
    ".0~[~~~~~[[-0-0.", ".0~[oaaaoo[-0...", "0^~~~~~~~~==-0..", "0j!UUygUUUU!U0..", "0~-UUguUUUU-=0..",
    "0KJ000000000KJ0."[:16]])

# ---------------------------------------------------------------- the top bar
PICS["icon-life"] = rows([
    ".EE.......EE.", "EHHE.....EHHE", "EHHHE...EHHhE", ".EhHHE.EHHhE.", "..EhHOOOHhE..", "OOOOWWWWWOOOO",
    "OppWWWWWWWppO", ".OOWeWWWeWOO.", "..OWeWWWeWO..", "..OwWWWWWwO..", "...OWpPpWO...", "...OwWeWwO...",
    "....OwwwO....", ".....OOO....."])
PICS["icon-carrot"] = rows([
    "..O...O..", ".OlO.OoO.", "OoGlOloGO", ".OlGlGlO.", "..OGGGO..", ".OBBFFaO.", ".OBFFFaO.", ".OBBFFaO.",
    ".OBFFaO..", "..OBFaO..", "..OBaO...", "...OaO...", "....O...."])
PICS["icon-pie"] = rows([
    ".....OOOOO.....", "...OOYYYTTOO...", "..OYYTrTTrTtO..", ".OYTTrRTrRTTtO.", "OYTTTrTTrTTTttO",
    "OtYtYtYtTtTtttO", ".OWWWWWWWWwssO.", "..OwwwwwwssSO..", "...OOOOOOOOO..."])
PICS["icon-pie-empty"] = rows([
    ".....[[[[[.....", "...[[)))))[[...", "..[)))))))))[..", ".[)))))))))))[.", "[)))))))))))))[",
    "[[[[[[[[[[[[[[[", ".[)))))))))))[.", "..[)))))))))[..", "...[[[[[[[[[..."])
PICS["mark-cart"] = rows([
    "......OOO..", ".....OhOhO.", ".O..OWWhWO.", "OWOOOWWeWpO", "OWWWWWWWWO.", "00000000000", "0LLLLLLLKK0",
    ".033333320.", "..0222220..", "..0J000J0..", "...0...0..."])
PICS["mark-post"] = rows([
    "..OOO..", ".OvxxO.", ".OxxXO.", "..OOOO.", "..OKOvO", "..OKOxO", "..OJOO.", "..OJO..", ".OJJIO.", ".OOOOO."])
PICS["mark-post-lit"] = rows([
    "..OOO.O", ".OzoOcO", ".OoocOO", "..OOOO.", "..OKO..", "..OKO..", "..OJO..", "..OJO..", ".OJJIO.", ".OOOOO."])
PICS["mark-finish"] = rows([
    "....OOOOO....", "..OOYYTYTOO..", ".OYYTYYTTTtO.", "OYTYTTYTtTttO", "OTYTtTTtTtttO", "0555444444430",
    ".03333333320.", "..0KK000KK0..", "..0KJ0.0KJ0..", "...00...00..."])

# ---------------------------------------------------------------- the name board
GLYPH = {
    "T": ["###########", "###########", "##..###..##", "....###....", "....###....", "....###....", "....###....",
          "....###....", "....###....", "....###....", "...#####...", "...#####..."],
    "h": ["###.....", ".##.....", ".##.....", ".##.....", ".##.##..", ".######.", ".###.##.", ".##..##.", ".##..##.",
          ".##..##.", ".##..##.", "###..###"],
    "e": ["..####..", ".######.", "##...##.", "#######.", "##......", "##...##.", ".#####..", "..###..."],
    "R": ["########...", "#########..", ".###..####.", ".###...###.", ".###...###.", ".###...###.", ".###..####.",
          ".########..", ".#######...", ".###.###...", ".###..###..", ".###..###..", ".###...###.", ".###...###.",
          ".###....###", "####....###", "####.....##"],
    "u": ["###...###.", "###...###.", ".##...###.", ".##...###.", ".##...###.", ".##...###.", ".##...###.",
          ".##...###.", ".###..###.", ".####.###.", "..########", "...###.###"],
    "n": ["###.###...", "########..", ".###..###.", ".##...###.", ".##...###.", ".##...###.", ".##...###.",
          ".##...###.", ".##...###.", ".##...###.", "###...####", "###...####"],
    "a": ["..#####...", ".#######..", ".##...###.", "......###.", "..#######.", ".########.", "###...###.",
          "##....###.", "##....###.", "###..####.", ".#########", "..####.###"],
    "w": ["###...##...###", "###...##...###", ".##..####..##.", ".##..####..##.", ".###.####.###.", ".###.#..#.###.",
          "..##.#..#.##..", "..####..####..", "..####..####..", "..####..####..", "...##....##...", "...##....##..."],
    "y": ["###....###", "###....###", ".##....##.", ".###..###.", ".###..###.", "..##..##..", "..######..",
          "...####...", "...####...", "....###...", "....##....", "...###....", "...###....", "####......", "###......."],
    "C": ["....#####..", "..########.", ".####..####", ".###....###", "####.....##", "###........", "###........",
          "###........", "###........", "###........", "###........", "###........", "####.....##", ".###....###",
          ".####..####", "..########.", "....#####.."],
    "r": ["###.###.", "########", ".####.##", ".###....", ".###....", ".##.....", ".##.....", ".##.....", ".##.....",
          ".##.....", "####....", "####...."],
    "t": ["..##....", "..##....", ".###....", ".###....", "#######.", "#######.", ".###....", ".###....", ".###....",
          ".###....", ".###....", ".###....", ".###..##", ".###..##", ".######.", "..####.."],
}
SIGN_W, SIGN_H = 200, 54
# Letter, its left edge, the row under its foot.
WORDS = [("T", 44, 20), ("h", 57, 20), ("e", 67, 20),
         ("R", 42, 42), ("u", 55, 42), ("n", 67, 41), ("a", 79, 41), ("w", 91, 42), ("a", 107, 43), ("y", 119, 42),
         ("C", 138, 42), ("a", 152, 43), ("r", 164, 42), ("t", 174, 41)]


def letters():
    """The letters on their own: a cream face, light from above, shade at the foot."""
    a = canvas(SIGN_W, SIGN_H)
    for ch, x, foot in WORDS:
        g = GLYPH[ch]
        y = foot - (12 if ch == "y" else len(g))
        for j, row in enumerate(g):
            tone = "W" if j < len(g) * 0.55 else "H"
            layer(a, [row.replace("#", tone)], x, y + j)
    return a


def board():
    a = canvas(SIGN_W, SIGN_H)

    def plank(x0, x1, y0, y1):
        a[y0:y1 + 1, x0:x1 + 1] = IDX["0"]
        a[y0 + 1:y1, x0 + 1:x1] = IDX["U"]
        a[y0 + 1, x0 + 1:x1] = IDX["u"]
        a[y1 - 1, x0 + 1:x1] = IDX["!"]

    plank(20, 84, 4, 22)
    plank(14, 197, 22, 34)
    plank(17, 194, 34, 46)
    return a


def sign():
    a = board()
    text = letters()
    edge = outline(text, "0")
    over(a, edge, 0, 1)
    over(a, edge)
    for x in range(1, SIGN_W - 1):
        layer(a, ["0", "N", "K", "0"], x, 45)
        if x % 11 in range(2, 9):
            layer(a, ["5" if x % 11 < 7 else "3", "3", "0"], x, 48)
    for name in ("cart-back", "goat-eat-0", "cart-front"):
        over(a, kit.read(name), -11, -6)
    for x in (19, 35):
        over(a, kit.read("wheel-0"), x - 11, 35)
    return a


PICS["sign"] = sign()

if __name__ == "__main__":
    save(PICS)
