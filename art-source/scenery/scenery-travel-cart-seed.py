#!/usr/bin/env python3
"""Seed of `travel-cart` (note 147, "Left, can wait"): the carts' stop at Hearthwell's inn and on both
farms. An empty two wheeled cart, its shafts resting on the ground, with the carrier's horn on a red
plate as on the cart of the intro. The PNGs beside this file had a second pass at 8x and are the source.

    python3 art-source/scenery/scenery-travel-cart-seed.py <output folder>
"""
import math

from scenery_lib import c, new, save, snow

S = [c("siding", k) for k in range(8)]
K = [c("stone", k) for k in range(5)]
W, H = 40, 27
LEFT, RIGHT = 11, 38          # the body's ends
CX, CY, R = 26, 19, 7.6       # the near wheel


def sink(x):
    """The body leans down to its shafts, one px in nine."""
    return (RIGHT - x) // 9


def wheel(pic, cx, cy, far=False):
    for y in range(H):
        for x in range(W):
            dx, dy = x - cx, y - cy
            r = math.hypot(dx, dy)
            if r > R + 0.1:
                continue
            lit = dx + dy < 0
            if far:
                if r > R - 2:
                    pic[y, x] = S[0] if r > R - 1 else S[2]
            elif r > R - 0.9:
                pic[y, x] = S[0]
            elif r > R - 2.5:
                pic[y, x] = S[5] if lit else S[3]
            elif r < 1.5:
                pic[y, x] = K[4] if lit else K[2]
            elif r < 2.3:
                pic[y, x] = S[0]
            elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                pic[y, x] = S[5] if lit else S[4]
            elif y < 17:
                pic[y, x] = S[1]


def cart():
    pic = new(W, H)
    wheel(pic, CX + 3, CY - 1, far=True)
    for x in range(LEFT, RIGHT + 1):
        d = sink(x)
        end = x in (LEFT, RIGHT)
        post = x in (LEFT + 1, LEFT + 2, RIGHT - 2, RIGHT - 1)
        column = [S[0], S[6], S[4], S[2] if x % 7 else S[1], S[1], S[0], S[7], S[5], S[1],
                  S[4], S[4] if x % 11 < 6 else S[3], S[2], S[3], S[3] if x % 8 < 3 else S[2], S[0]]
        for k, tone in enumerate(column):
            if end:
                tone = S[0]
            elif post and 8 <= k < 14:
                tone = S[6] if x in (LEFT + 1, RIGHT - 2) else S[4]
            elif post and 2 <= k < 5:
                tone = S[4]
            pic[1 + d + k, x] = tone
    # the near shaft, from under the body down to the ground, and the far one behind it
    for lift, tones in ((-5, (S[4], S[0])), (0, (S[0], S[6], S[3], S[0]))):
        for x in range(0 if lift == 0 else 2, LEFT + (4 if lift == 0 else 1)):
            y = 23 - round((x) * 0.5) + lift
            for k, tone in enumerate(tones):
                if 0 <= y + k < H:
                    pic[y + k, x] = S[0] if x == (0 if lift == 0 else 2) else tone
    for y, row in enumerate(("rrrrrr", "rgggrg", "rgrggr", "rgggrr", "rrrrrr")):
        for x, ch in enumerate(row):
            pic[13 + y, LEFT + 3 + x] = c("gold", 3) if ch == "g" else c("cloth", 2)
    wheel(pic, CX, CY)
    return pic


if __name__ == "__main__":
    save("travel-cart", cart())
    save("travel-cart-winter", snow(cart(), 2, 7, least=3))
