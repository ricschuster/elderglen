"""The hand pass on the pictures around The Runaway Cart: pixels placed by hand over the drafts.

Starts from `box_seed.py`'s pictures (frozen) and always gives the same result. After this pass
the PNGs are the source: it refuses to overwrite a picture unless given `--force`.

    python3 art-source/runaway-cart/box/box_hand.py [--force]
"""
from box_kit import IDX, dot, kit, layer, outline, over, rows, save
from box_seed import PICS, board, letters, track

# ---------------------------------------------------------------- the cabinet
# Behind the glass: one broad blue mountain, so the white goat always stands on a dark ground.
SKY = ["{{{{{{{{{{{{{{^{{", "{zz{{{{[[[{{{^W){", "{zz{{[[[[[[){{W))", "{{{{[[[[[[[[)[[))", "{{][[[[[[[[[[)[))",
       "]][[[[)[[[[[[[)))", "][[[[[[)[[[)[[[))", "[[)[[[[[)[[[)[)))", "[[[)[[[[[[[[[))))", "[[[[[)[[[)[[[))))",
       "[[[[[[[[[[[[[))))", "[[[[[[[[[[[[[))))", "[[[[[[[[[[[[[))))"]
# The goat looks out at the player: from the side its head this small reads as a bird's.
GOAT = [".h.....h.", ".hhWWWhh.", ".pW0W0Wp.", "..WWWWW..", "...WpW...", "^^^^^^^^^", ".$aaaaa.."]


def glass(n):
    a = rows(SKY)
    road = [min(11, track(x, n)) for x in range(17)]
    for x, y in enumerate(road):
        dot(a, "j" if (x + 3 * n) % 3 == 0 else "z", (x, y))
        dot(a, "o", (x, y + 1))
        dot(a, "l", *((x, k) for k in range(y + 2, 13)))
    if n < 2:  # a carrot hangs in the way, and is gone at the goat's mouth
        x = (15, 12)[n]
        dot(a, "o", (x, road[x] - 6))
        dot(a, "$", (x, road[x] - 5), (x, road[x] - 4))
    y = min(road[4], road[8])
    layer(a, GOAT, 2, y - 8)
    for x in (4, 9):
        dot(a, "0", (x, road[x] - 1), (x - 1, road[x] - 1))
    # The glass: a dark top edge under the frame and one clear glint in the corner.
    dot(a, "^", (16, 0), (15, 0), (16, 1))
    return a


for n in range(6):
    a = PICS[f"cart-box-{n}"]
    over(a, glass(n), 7, 21)
    # Two chocks hold the wheel on its piece of track; the roof's wood shows its end grain.
    layer(a, ["..0", ".0j", "0jU"], 9, 13)
    layer(a, ["0..", "j0.", "U!0"], 19, 13)
    # Steel corner plates with brass rivets on the roof and the ledge.
    dot(a, "z", (4, 36), (26, 36), (15, 36))
    dot(a, "^", (4, 17), (5, 17), (6, 17))
    dot(a, "0", *((x, y) for x in (2, 28) for y in (35, 36, 37)))
    # Walnut pillars: light from the left, one knot, a few lines of grain.
    dot(a, "h", (4, 21), (4, 22), (4, 23), (4, 27))
    dot(a, "!", (5, 25), (5, 26), (5, 31), (25, 23), (25, 24), (25, 29), (26, 33))
    dot(a, "U", (26, 21), (26, 26), (26, 27))
    # The front boards: grain and a knot, not the first box's even planks.
    dot(a, "j", (9, 39), (10, 39), (11, 39), (18, 39), (19, 39), (9, 42), (20, 41), (21, 41))
    dot(a, "!", (8, 43), (9, 43), (20, 43), (21, 43), (19, 44), (10, 44))
    # The brake handle has a brass ball, not a red one.
    layer(a, ["zg", "gu"], 28, 27)

# At this size the goat's face, not the whole cart, as the first box's icon shows one big flame.
PICS["icon-cart-box"] = rows([
    "....000000......", "...0^~gg=-0.....", "...0~0gg0-0.....", "...0ggzygg0.....", ".0000=gg=-0000..",
    "0^~~~~~~~~~~~=0.", ".0~{h{{{{{h{-0..", ".0~{hh{{{hh[-00.", ".0~{[WWWWW[[-0z0", ".0~[pW0W0Wp[-0g0",
    ".0~[[WWWWW[[-00.", ".0~oooWpWooo-0..", "0^~~~~~~~~~~~=0.", ".0=jUUygUUU!-0..", ".0-UU!gu!U!!-0..",
    ".0JJ00000000JJ0."])

# ---------------------------------------------------------------- the top bar
# The pie not yet caught: the finished pie's own shape as an empty place, crust and dish apart.
PICS["icon-pie-empty"] = rows([
    ".....]]]]].....", "...]])))))]]...", "..])))))))))]..", ".]))))[)))[))].", "]))))[)))[))))]",
    "])[)[)[)[)[)[)]", ".]]]]]]]]]]]]].", "..])))))))))]..", "...]]]]]]]]]..."])
dot(PICS["icon-pie"], "Y", (4, 2), (3, 3))
dot(PICS["icon-pie"], "r", (5, 4), (9, 4))
dot(PICS["icon-life"], "W", (4, 6), (8, 6))
dot(PICS["icon-life"], "s", (9, 9), (8, 11), (7, 12))
PICS["mark-cart"] = rows([
    ".OO.....OO.", "OHO.....OhO", "OHhOOOOOHhO", ".OOWWWWWOO.", "OpWeWWWeWpO", ".OWWWWWWWO.", "00OWWpWWO00",
    "0LLLLLLLKK0", ".044444430.", "..0333330..", "..0KI0KI0..", "...00.00..."])
# The posts: a lamp big enough to tell apart, with the arm down while it waits and rays when it is lit.
PICS["mark-post"] = rows([
    "..OOO..", ".OvvxO.", "OvWvxxO", "OvvxxXO", ".OxxXO.", "..OOOO.", "..OKOvO", "..OKOxO", "..OJOO.", "..OJO..",
    ".OJJIO.", ".OOOOO."])
PICS["mark-post-lit"] = rows([
    "o..OOO..o", "..OooyO..", ".OoWzoyO.", "oOozoocOo", ".OoooocO.", "..OoocO..", "o.OOOOO.o",
    "...OKO...", "...OJO...", "...OJO...", "..OJJIO..", "..OOOOO.."])
# The end of the line: a chequered flag, since a heap of hay this small reads as a loaf.
PICS["mark-finish"] = rows([
    ".OO........", "OzgOOOO....", "OKOWWeeOOO.", "OKOWWeeWWeO", "OKOeeWWeeWO", "OKOeeWWeeWO", "OKOWWeeWWeO",
    "OKOOOeeWWeO", "OKO..OOOOO.", "OJO........", "OJO........", "OOO........"])

# ---------------------------------------------------------------- the name board
a = board()
# Planks: grain that runs with the board, split ends, a knot and nails.
for x0, x1, y, ch in ((90, 130, 25, "!"), (136, 150, 24, "u"), (152, 190, 27, "!"), (60, 84, 32, "!"), (20, 50, 30, "!"),
                      (128, 138, 31, "u"), (176, 196, 31, "!"), (54, 76, 38, "!"), (100, 128, 43, "!"), (134, 150, 40, "!"),
                      (160, 192, 43, "!"), (186, 193, 37, "u"), (24, 46, 8, "!"), (56, 82, 17, "!"), (70, 80, 7, "!"),
                      (72, 79, 13, "u")):
    dot(a, ch, *((x, y) for x in range(x0, x1)))
layer(a, [".!!!.", "!uUU!", "!U!u!", ".!!!."], 187, 28)
layer(a, ["!!!", "!u!", "!!!"], 77, 11)
for x, y in ((82, 6), (82, 20), (195, 24), (194, 32), (192, 36), (192, 44), (80, 24), (135, 24)):
    dot(a, "y", (x, y))
    dot(a, "0", (x + 1, y + 1), (x, y + 1))
# The ends are broken, not sawn.
dot(a, "_", (84, 4), (84, 5), (83, 4), (84, 12), (84, 13), (197, 22), (197, 23), (196, 22), (197, 29), (194, 39), (194, 40))
dot(a, "0", (83, 5), (82, 4), (83, 12), (83, 13), (196, 23), (196, 29), (193, 39), (193, 40))

text = letters()
# One soft shade at the foot of each letter instead of the draft's hard half and half.
for y in range(text.shape[0]):
    for x in range(text.shape[1]):
        if text[y, x]:
            foot = y + 2 >= text.shape[0] or not text[y + 1:y + 3, x].all()
            text[y, x] = IDX["H" if foot and (y in (19, 18) or y > 34) else "W"]
# A nibble out of the T's arm where the goat has been, and chips in the paint.
dot(text, "_", (44, 8), (44, 9), (45, 9), (44, 10), (45, 10))
dot(text, "h", (46, 9), (49, 14), (57, 30), (82, 37), (96, 36), (139, 31), (140, 32), (177, 33), (123, 38), (44, 29))
edge = outline(text, "0")
over(a, edge, 0, 1)
over(a, edge)
for x in range(1, 199):
    layer(a, ["0", "N", "K", "0"], x, 45)
    if x % 11 in range(2, 9):
        layer(a, ["5" if x % 11 < 7 else "3", "3", "0"], x, 48)
dot(a, "0", *((x, y) for x in (0, 199) for y in (46, 47)))
dot(a, "J", (58, 46), (59, 46), (124, 46), (125, 46), (168, 46))  # worn places and joints in the rail
for name in ("cart-back", "goat-eat-0", "cart-front"):
    over(a, kit.read(name), -11, -6)
for x in (19, 35):
    over(a, kit.read("wheel-0"), x - 11, 35)
PICS["sign"] = a

if __name__ == "__main__":
    save(PICS)
