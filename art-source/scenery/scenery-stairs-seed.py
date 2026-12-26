#!/usr/bin/env python3
"""scenery-stairs-seed: worn stone steps up a cliff (note 147 E5), in the cliffs' own rock.

`stairs[-brown]-<2|3>-<low|short|tall>[-winter].png`: a way of 2 or 3 tiles with a kerb of rough blocks
that laps 4 px over the rock on each side, as high as a cliff face of that name (32, 48 or 80 px and
the lip's 4). The PNGs are the source once they exist: it refuses to overwrite them.
"""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

S = [px.INDEX_OF[("stone", i)] for i in range(5)]
SNOW = px.INDEX_OF[("meadow", 7)]
MOSS = [px.INDEX_OF[("leaf", i)] for i in (2, 3)]
# crack, riser, tread, lit edge, sparkle
ROCK = {"": (S[0], S[2], S[3], S[4], S[4]), "-brown": (S[0], S[1], S[2], S[3], S[4])}
RISE = {"low": 32, "short": 48, "tall": 80}
LAP = 4


def stairs(rock, tiles, rise, winter):
    dark, riser, tread, lit, spark = ROCK[rock]
    rng = random.Random(f"{rock}{tiles}{rise}")
    w, h = tiles * 16 + 2 * LAP, RISE[rise] + 4
    a = np.zeros((h, w), int)
    kerb = 8
    # The steps, from the foot up: a lit edge, the worn tread, then the riser under the next one.
    y = h
    while y > 0:
        high = 7 if rng.random() < 0.3 else 8
        top = max(0, y - high)
        joints = []
        x = kerb + rng.randint(5, 13)
        while x < w - kerb - 4:
            joints.append(x)
            x += rng.randint(9, 16)
        dip = rng.uniform(1.0, 1.9)  # feet have worn the middle down
        middle = w / 2 + rng.uniform(-3, 3)
        for x in range(kerb - 2, w - kerb + 2):
            t = math.cos(min(1, abs(x - middle) / (w / 2 - kerb + 3)) * math.pi / 2)
            worn = int(t * dip + 0.35)
            for j in range(high):
                yy = top + j + worn
                if not 0 <= yy < h or yy >= y + 2:
                    continue
                if j < 4:
                    v = tread
                elif j == 4:
                    v = lit
                else:
                    v = riser
                if j == high - 1:
                    v = dark
                a[yy, x] = v
        for x in joints:
            for j in range(4, high - 1):
                t = math.cos(min(1, abs(x - middle) / (w / 2 - kerb + 3)) * math.pi / 2)
                yy = top + j + int(t * dip + 0.35)
                if yy < h:
                    a[yy, x] = dark if j > 4 else riser
        for _ in range(tiles):  # chips and grit on the tread
            x = rng.randint(kerb + 1, w - kerb - 3)
            yy = top + rng.randint(1, 3)
            if yy < h:
                a[yy, x] = riser
                if rng.random() < 0.5:
                    a[yy, x + 1] = riser
        if winter:
            for x in range(kerb - 2, w - kerb + 2):
                side = min(x - kerb + 2, w - kerb + 1 - x)
                deep = 3 if side < 4 else 2 if side < 8 + rng.randint(-1, 1) else 1
                if rng.random() < 0.12:
                    deep -= 1
                for j in range(deep):
                    if top + j < h:
                        a[top + j, x] = SNOW
        y = top
    # The kerbs: rough stones set one on the other, light on their upper west side.
    for side in (0, 1):
        stones = []
        y = h - 5
        while y > 1:
            ry = rng.uniform(4.6, 7.2)
            stones.append((rng.uniform(4.2, 5.4), y, rng.uniform(3.7, 5.2), ry, rng.uniform(-0.25, 0.25)))
            y -= ry * rng.uniform(1.35, 1.65)
        for cx, cy, rx, ry, lean in reversed(stones):
            cx = cx if side == 0 else w - 1 - cx
            shape = {}
            for yy in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
                for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                    u, v = (x - cx - lean * (yy - cy)) / rx, (yy - cy) / ry
                    if abs(u) ** 2.6 + abs(v) ** 2.6 <= 1:
                        shape[yy, x] = (u, v)
            for (yy, x), (u, v) in shape.items():
                edge = any((yy + b, x + c) not in shape and yy + b < h for b, c in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                light = -0.5 * u - v
                a[yy, x] = dark if edge else lit if light > 0.62 else tread if light > -0.25 else riser
                if winter and not edge and v < -0.25:
                    a[yy, x] = SNOW
            if not winter and rng.random() < 0.22:
                for b, c in ((-1, -1), (-1, 0), (0, -1), (0, 0), (0, 1), (1, 0)):
                    at = (int(cy - ry * 0.45) + b, int(cx) + c)
                    if at in shape and a[at] != dark:
                        a[at] = MOSS[1 if b < 0 else 0]
    # The foot: the lowest step breaks up into the ground.
    for x in range(kerb, w - kerb):
        if rng.random() < 0.25:
            a[h - 1, x] = 0
    return a


def main():
    made = 0
    for rock in ROCK:
        for tiles in (2, 3):
            for rise in RISE:
                for winter in (False, True):
                    name = f"stairs{rock}-{tiles}-{rise}{'-winter' if winter else ''}.png"
                    path = os.path.join(HERE, name)
                    if os.path.exists(path) and "--force" not in sys.argv:
                        continue
                    px.write_indexed(stairs(rock, tiles, rise, winter), path)
                    made += 1
    print(f"scenery-stairs-seed: {made} pictures")


if __name__ == "__main__":
    main()
