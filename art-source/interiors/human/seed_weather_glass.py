"""I2b (note 135): the weather glass, an oak banjo barometer for the start room's back wall.

A 16 by 32 wall piece: a round dial (oak ring, brass bezel, cream face with a needle and
ticks), a neck with a thermometer tube, a round oak base. Structure pass from a seed only;
a shape pass follows as its own package, after which the PNG is the source. Unlike `seed.py`
this writes just one file, so the hand edited set is left alone.

    python3 art-source/interiors/human/seed_weather_glass.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "art-source", "tools"))
import px  # noqa: E402

I = lambda ramp, step: px.INDEX_OF[(ramp, step)]  # noqa: E731
O = I("timber", 0)
OAK = lambda s: I("siding", s)  # noqa: E731
GOLD = lambda s: I("gold", s)  # noqa: E731
CREAM = lambda s: I("cream", s)  # noqa: E731


def disc(a, cx, cy, r, v):
    for y in range(32):
        for x in range(16):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                a[y, x] = v


def weather_glass():
    a = np.zeros((32, 16), np.uint8)
    # The neck first, so the dial and the base overlap its ends.
    a[13:27, 5:11] = OAK(3)
    a[13:27, 5] = O
    a[13:27, 10] = O
    a[13:27, 6] = OAK(5)
    a[13:27, 9] = OAK(2)
    # The thermometer tube: a pale glass strip in a brass frame, a dark column in it.
    a[15:25, 7:9] = GOLD(2)
    a[16:24, 7] = CREAM(4)
    a[16:24, 8] = CREAM(3)
    a[20:24, 7] = O
    # The round base, a bulb of oak with a brass boss.
    disc(a, 8, 27, 4.5, O)
    disc(a, 8, 27, 3.5, OAK(3))
    a[25, 6:9] = OAK(5)
    a[27:29, 7:10] = GOLD(2)
    a[27, 7] = GOLD(4)
    # The dial: outline, oak ring, brass bezel, cream face.
    disc(a, 8, 8, 7.5, O)
    disc(a, 8, 8, 6.5, OAK(3))
    disc(a, 7, 6, 3.5, OAK(4))
    disc(a, 8, 8, 5.5, GOLD(1))
    disc(a, 8, 8, 4.5, GOLD(3))
    disc(a, 8, 8, 3.5, CREAM(4))
    # Ticks at the compass points and a needle to the upper right.
    for x, y in ((8, 5), (8, 11), (5, 8), (11, 8)):
        a[y, x] = O
    for k in range(3):
        a[8 - k, 8 + k] = O
    a[8, 8] = GOLD(1)
    return a


def main():
    out = os.path.join(HERE, "weather-glass.png")
    if os.path.exists(out) and "--force" not in sys.argv:
        sys.exit("weather-glass.png exists and is the source now (I2b2 shape pass); "
                 "use --force to reseed and lose the hand edits")
    px.write_indexed(weather_glass(), out)
    print("wrote weather-glass.png")


if __name__ == "__main__":
    main()
