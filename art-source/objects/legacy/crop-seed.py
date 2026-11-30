# Crop seed (style target v8, note 99): the structure pass of objects/crop-0.png to
# crop-3.png, moved from the style basics crops panel (make_basics.py, panel_crops, plant)
# onto the shared palette's `crop` ramp (rule 14: a fan of pointed blades, outline in the
# darkest tone, a 1 px stem, lit tips; the crop's own ramp, teal). Run once
# (python3 objects/legacy/crop-seed.py <out dir>, then px png per stage); the PNGs are the
# source from then on and are not rewritten from here. crop-0.png was redrawn in the crops
# fix (2026-11-30): two mounds with a dark foot and a teal tip, from root-seed.py's sown().
#
# Each stage is 16 by 24 and tile aligned: the bottom row is the tile's bottom row, the
# plant's root at x 7, y 20 (tile y 12). Stage 0 is sown soil (seed mounds on the `soil`
# ramp), 1 a sprout, 2 a young fan, 3 the grown plant with a stem.
import math
import os
import sys

W, H = 16, 24
RX, RY = 7, 20  # the root


def fan(tones, sx, sy, angles, lengths, wide=True):
    """Blades from (sx, sy): tone 2 at the base, 3 along, 4 at the tip (the panel's)."""
    for ang, L in zip(angles, lengths):
        th = math.radians(ang)
        for k in range(L):
            x = int(round(sx + math.sin(th) * k + (1 if ang > 0 else 0)))
            y = int(round(sy - math.cos(th) * k))
            t = 2 if k < 1 else 3 if k < L - 1 else 4
            tones[(x, y)] = max(tones.get((x, y), 0), t)
            if wide and k < L - 1:  # blades are 2 px wide: the shaded side
                x2 = x + (1 if ang <= 0 else -1) if abs(ang) > 20 else x + 1
                tones.setdefault((x2, y), 2 if k < L - 2 else 3)


def plant(stage):
    tones = {}
    if stage == 1:
        for k in range(3):
            tones[(RX, RY - k)] = 2
        fan(tones, RX, RY - 2, (-58, 58), (4, 4), wide=False)
    elif stage == 2:
        tones[(RX, RY)] = 2
        fan(tones, RX, RY, (-64, -30, 2, 32, 64), (5, 6, 6, 6, 5))
    elif stage == 3:
        for k in range(6):
            tones[(RX, RY - k)] = 2
        fan(tones, RX, RY - 1, (-78, 78), (5, 5))  # a low pair at the foot
        fan(tones, RX, RY - 6, (-62, -30, -4, 26, 58), (6, 8, 8, 8, 6))
    grid = [["."] * W for _ in range(H)]
    for (x, y) in list(tones):  # outline ring in the darkest tone (rule 3)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in tones and 0 <= q[0] < W and 0 <= q[1] < H:
                grid[q[1]][q[0]] = "C0"
    for (x, y), t in tones.items():
        if 0 <= x < W and 0 <= y < H:
            grid[y][x] = "C" + str({1: 1, 2: 2, 3: 3, 4: 5}[t])
    return grid


def sown():
    """Two seed mounds: a lit top left, a dark foot (the v7 stage 0, on the soil ramp)."""
    grid = [["."] * W for _ in range(H)]
    for mx, my in ((4, 18), (10, 19)):
        for dx, dy, t in ((1, 0, 4), (2, 0, 3), (0, 1, 3), (1, 1, 4), (2, 1, 2), (3, 1, 1),
                          (0, 2, 1), (1, 2, 1), (2, 2, 0), (3, 2, 0)):
            grid[my + dy][mx + dx] = "S" + str(t)
    return grid


def write(grid, path):
    with open(path, "w") as f:
        f.write(f"# px size={W}x{H} region=0,0,{W},{H}\n")
        for y, r in enumerate(grid):
            f.write(f"{y:3d} " + "".join(c if c != "." else ".." for c in r) + "\n")


if __name__ == "__main__":
    out = sys.argv[1]
    write(sown(), os.path.join(out, "crop-0.txt"))
    for s in (1, 2, 3):
        write(plant(s), os.path.join(out, f"crop-{s}.txt"))
