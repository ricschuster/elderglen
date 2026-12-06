#!/usr/bin/env python3
"""ui-hud-seed: the big clock dial and the coin mark of the HUD's top right (note 124, P1).

ui-dial-big is 26 by 30: a tall dome (half an ellipse, taller than wide) set in a gold rim,
day sky and sun on the left, night sky, stars and moon on the right, a bronze foot. The hand
is drawn in code from the pivot at the foot's centre. ui-coin is a 9 by 9 gold coin.
Written once; later edits are by hand in the PNGs (the shape pass), like the other UI pieces.
FROZEN since the P1b shape pass (2026-12-05, `ui-hud-p1b.py`): this seed refuses to write.

    python3 art-source/ui/ui-hud-seed.py [--force]
"""
import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

spec = importlib.util.spec_from_file_location("ui_seed", os.path.join(HERE, "ui-seed.py"))
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)
Pic, g, c, b = seed.Pic, seed.g, seed.c, seed.b

W, H, FOOT = 26, 30, 3
FROZEN = True  # P1b shape pass: the PNGs are the source


def dial_big():
    p = Pic(W, H)
    cx, cy = W / 2, H - FOOT  # the dome's base line
    rx, ry = W / 2, H - FOOT
    for y in range(H - FOOT):
        for x in range(W):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            q = dx * dx + dy * dy
            if q > 1:
                continue
            if q > 0.84:
                col = g(0)
            elif q > 0.66:
                col = g(3) if (dx < 0.1 and dy < -0.1) else (g(2) if dx < 0.5 else g(1))
            else:
                night = x >= W // 2
                col = ("azure", 1) if night else ("azure", 3)
                if not night and q < 0.3:
                    col = ("azure", 4)
                if night and (x + y) % 5 == 0 and y < 14:
                    col = ("azure", 2)
            p.set(x, y, col)
    for y in range(H - FOOT, H):
        for x in range(1, W - 1):
            p.set(x, y, [g(2), g(1), b(0)][y - (H - FOOT)])
    # the sun, left of centre and low: a gold disc with a bright core
    p.disc(7.5, 15.5, 2.8, g(4), g(4), g(3), g(2))
    for x, y in ((7, 11), (7, 20), (3, 15), (12, 15), (4, 12), (11, 12), (4, 19), (11, 19)):
        p.set(x, y, g(3))
    # the moon: a cream crescent, and two stars
    p.disc(18.5, 15.5, 2.8, c(4), c(4), c(3), c(3))
    p.set(19, 14, ("azure", 1))
    p.set(20, 14, ("azure", 1))
    p.set(20, 15, ("azure", 1))
    p.set(20, 16, ("azure", 1))
    for x, y in ((15, 9), (21, 11), (17, 20), (21, 20)):
        p.set(x, y, c(4))
    p.set(0, H - 1, None)
    p.set(W - 1, H - 1, None)
    return p.idx


def coin():
    p = Pic(9, 9)
    p.disc(4.5, 4.5, 4.4, g(3), g(4), g(2), g(0))
    for y in range(3, 6):
        p.set(4, y, g(1))
    p.set(3, 3, g(4))
    p.set(5, 5, g(4))
    return p.idx


PIECES = {"ui-dial-big": dial_big, "ui-coin": coin}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if FROZEN:
        sys.exit("refused: frozen since the P1b shape pass; the PNGs are the source")
    for k, f in PIECES.items():
        path = os.path.join(HERE, k + ".png")
        if os.path.exists(path) and not a.force:
            sys.exit(f"refused: {k}.png exists; --force to overwrite")
        px.write_indexed(f(), path)
    print("wrote", ", ".join(PIECES))


if __name__ == "__main__":
    main()
