"""The hand pass on the goat and its cart: pixels placed by hand over the seed's drafts.

Starts from `seed.py`'s pictures (frozen) and always gives the same result. After this pass the
PNGs are the source: it refuses to overwrite a picture unless given `--force`.

    python3 art-source/runaway-cart/hand.py [--force]
"""
import os
import sys

from kit import AY, H, dot, layer, path, write
from seed import PICS

# Where each picture's body and head sit against goat-ride-0: body dx, dy, head dx, dy.
AT = {
    "ride-0": (0, 0, 0, 0), "ride-1": (0, 0, 0, 0), "crouch": (0, 2, 1, 4),
    "rise": (0, -3, 0, -4), "top": (0, -5, 1, -4), "fall": (0, -6, 0, -6),
    "land-smooth": (0, 0, 0, -1), "eat-0": (0, 0, 0, 0), "eat-1": (0, 0, 0, 1),
    "eat-pie-0": (0, 0, 0, 0), "eat-pie-1": (0, 0, 0, 1),
    "fast-0": (1, 0, 4, 3), "fast-1": (1, 0, 4, 3), "land-hard": (0, 4, 1, 8),
    "hay-0": (0, 5, 8, 25), "hay-1": (0, 5, 0, 5), "hay-2": (0, 5, 0, 6),
    "look-0": (0, 5, None, None), "look-1": (0, 5, None, None),
}
GLAD = ("top", "land-smooth", "eat-0", "eat-1", "eat-pie-0", "eat-pie-1", "hay-1", "hay-2")


def coat(a, dx, dy, k):
    """Tufts that break the ruled back line, and the shoulder; they shift a pixel in the wind."""
    x, y = 25 + dx + k, 25 + dy
    dot(a, "W", (x, y), (x + 1, y), (x + 2, y))
    dot(a, "O", (x, y - 1), (x + 1, y - 1), (x + 2, y - 1))
    dot(a, "w", (x + 2, y), (x + 3, y + 1))
    if y > 30 and dy != 5:
        return
    dot(a, "w", (33 + dx, y + 3), (34 + dx, y + 4), (34 + dx, y + 5))


def skull(a, x, y):
    """Light on the horn's crown, the cheek's turn."""
    dot(a, "W", (x + 4, y - 6), (x + 5, y - 6), (x + 2, y - 5), (x + 3, y - 5))
    dot(a, "w", (x + 11, y + 4), (x + 11, y + 5))


for name, (dx, dy, hx, hy) in AT.items():
    a = PICS["goat-" + name]
    coat(a, dx, dy, int(name in ("ride-1", "fast-1", "eat-1", "eat-pie-1", "look-1", "hay-2")))
    if hx is not None:
        skull(a, 29 + hx, 15 + hy)
        if name in GLAD:
            dot(a, "q", (29 + hx + 11, 15 + hy + 5), (29 + hx + 12, 15 + hy + 5))

# A carrot across the mouth, then only its leaves; a slice of pie, then the last of it.
a = PICS["goat-eat-0"]
layer(a, ["EEEEEEE..O.O.", "ABBBBBAOOlOlO", "aAAAAAaOllGlO", ".OOOOOO.OGO.."], 43, 21)
a = PICS["goat-eat-1"]
layer(a, ["EEEEEO.O.", "wwaBOlOlO", "wwwaOllGO", "OOOOOOGO."], 44, 22)
a = PICS["goat-eat-pie-0"]
layer(a, ["EEEEOOOOO.", "wOYYTTTTtO", "wORrRRrTtO", "OOOORRrTtO", "....OOOOO."], 43, 21)
a = PICS["goat-eat-pie-1"]
layer(a, ["EEEEOOOO", "wwwOYTYO", "wwwOrRO.", "OOOOOO.."], 44, 22)

# A mouthful of hay, drawn as strands, then the last of it.
a = PICS["goat-hay-1"]
layer(a, ["EEEEEE..T..", "tTYTYTYT.Y.", "tYTtYTtYTT.", ".tTYtTYtT..", "..tT.tT.YT.", ".tT...tT..."], 43, 26)
a = PICS["goat-hay-2"]
dot(a, "w", *[(x, y) for x in range(44, 48) for y in (28, 29)])
layer(a, ["EEEEOO...", "...tYTYT.", "....tT.tT"], 44, 27)

# The tumble: thigh and shoulder on the rolled body, the offended brow, the seated haunch.
dot(PICS["goat-tumble-0"], "s", (26, 24), (25, 25), (24, 25), (23, 25), (22, 24))
dot(PICS["goat-tumble-1"], "s", (40, 27), (39, 26), (38, 25), (38, 24), (39, 23))
dot(PICS["goat-tumble-2"], "s", (38, 42), (37, 41), (36, 41), (35, 41), (34, 42))
a = PICS["goat-tumble-3"]
skull(a, 29, 24)
dot(a, "s", (28, 41), (29, 41), (30, 42), (31, 43), (32, 44), (32, 45), (32, 46))
dot(a, "w", (36, 36), (37, 37), (37, 38), (26, 39), (25, 40))

# The cart: grain and a knot in the planks, a dent in the rim, rivets, worn lower edge.
a = PICS["cart-front"]
dot(a, "5", (27, 36), (28, 36), (29, 36), (33, 39), (34, 39), (20, 39))
dot(a, "2", (30, 37), (31, 37), (35, 40), (36, 40), (43, 37), (44, 37))
dot(a, "1", (34, 37), (29, 40), (28, 40))
dot(a, "K", (28, 33), (29, 33))
dot(a, "J", (29, 34))
dot(a, "I", (24, 38), (40, 38), (24, 44), (40, 44))
a = PICS["cart-crash"]
dot(a, "5", (30, 39), (31, 39), (32, 39), (41, 42), (42, 42), (27, 45), (28, 45))
dot(a, "2", (34, 40), (35, 40), (29, 43), (30, 43), (44, 46))
dot(a, "K", (33, 49), (34, 49))

# Hooves stand on the rail's line, as the wheels do: nothing below the anchor.
for a in PICS.values():
    if a.shape[0] == H:
        a[AY:] = 0

if __name__ == "__main__":
    for name, a in PICS.items():
        if os.path.exists(path(name)) and "--force" not in sys.argv:
            print("kept", name)
            continue
        write(name, a)
