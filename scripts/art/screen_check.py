"""Screen check (note 125, tool C): the value and colour measures of one game frame.

    python3 scripts/art/screen_check.py <frame.png> [--hud-cut N] [--hud-box W,H]
        [--palette home]

Brings the frame to 1x (the 3x pixel grid found by the most uniform 3 by 3 blocks; at
other zooms pass --scale), drops the HUD (the bottom N rows and a W by H box at the top
right, both in 1x pixels) and prints one summary line: value spread (standard deviation of
HSV value), the shares over value 0.8, under 0.3 and over saturation 0.7, and the canopy
checks of K7 (canopy pixels are the frame's pixels that match a leaf, emerald or needle
entry of the palette variant: value p5, share under 0.18, share over 0.6). Writes a grey
copy, <frame>-values.png, at 1x.
"""

import argparse
import os
import re

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CANOPY = ("leaf", "emerald", "needle")


def hsv(x):
    mx, mn = x.max(2), x.min(2)
    return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0), mx


def to_1x(img, scale):
    if scale == 1:
        return img
    best = None
    for oy in range(scale):
        for ox in range(scale):
            h, w = (img.shape[0] - oy) // scale, (img.shape[1] - ox) // scale
            b = img[oy : oy + scale * h, ox : ox + scale * w].reshape(h, scale, w, scale, 3)
            e = np.abs(b - b[:, :1, :, :1]).sum()
            if best is None or e < best[0]:
                best = (e, ox, oy, h, w)
    _, ox, oy, h, w = best
    return img[oy : oy + scale * h : scale, ox : ox + scale * w : scale]


def canopy_colours(variant):
    path = os.path.join(ROOT, "art-source", "palette", f"elderglen-{variant}.gpl")
    cols = []
    with open(path) as f:
        for line in f:
            m = re.match(r"\s*(\d+)\s+(\d+)\s+(\d+)\s+(\w+) \d+$", line)
            if m and m.group(4) in CANOPY:
                cols.append([int(m.group(k)) for k in (1, 2, 3)])
    return np.array(cols)


def main():
    ap = argparse.ArgumentParser(description="value and colour measures of one frame")
    ap.add_argument("frame")
    ap.add_argument("--scale", type=int, default=3, help="world zoom of the frame (3)")
    ap.add_argument("--hud-cut", type=int, default=0, help="bottom rows to drop, 1x px")
    ap.add_argument("--hud-box", default="0,0", help="W,H box at the top right to drop")
    ap.add_argument("--palette", default="home", help="variant for the canopy match")
    a = ap.parse_args()
    rgb8 = to_1x(np.asarray(Image.open(a.frame).convert("RGB")), a.scale)
    keep = np.ones(rgb8.shape[:2], bool)
    if a.hud_cut:
        keep[-a.hud_cut :] = False
    bw, bh = (int(n) for n in a.hud_box.split(","))
    if bw and bh:
        keep[:bh, -bw:] = False
    s, v = hsv(rgb8.astype(float) / 255)
    s, v = s[keep], v[keep]
    cols = canopy_colours(a.palette)
    px = rgb8[keep].astype(int)
    can = (np.abs(px[:, None, :] - cols[None]).max(2) <= 2).any(1)
    cv = v[can]
    line = (
        f"spread {v.std():.2f}, over 0.8 {100 * (v > 0.8).mean():.0f}%, "
        f"under 0.3 {100 * (v < 0.3).mean():.0f}%, sat over 0.7 {100 * (s > 0.7).mean():.0f}%"
    )
    if cv.size:
        line += (
            f"; canopy {100 * can.mean():.0f}% of px: p5 {np.percentile(cv, 5):.2f}, "
            f"under 0.18 {100 * (cv < 0.18).mean():.1f}%, over 0.6 {100 * (cv > 0.6).mean():.0f}%"
        )
    print(line)
    grey = Image.fromarray(rgb8).convert("L")
    grey.save(a.frame.rsplit(".", 1)[0] + "-values.png")


if __name__ == "__main__":
    main()
