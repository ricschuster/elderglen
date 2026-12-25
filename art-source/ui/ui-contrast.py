#!/usr/bin/env python3
"""ui-contrast: WCAG contrast of every text colour on the clock panel against the face it
sits on (note 124 P1). One line per pair; exits 1 if any pair is under 4.5:1.
Faces are read from the piece PNGs; text colours mirror COLOR in src/scenes/ui-kit.ts."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

INK = {"ink": 0x3D211F, "inkSoft": 0x6b4a33, "danger": 0x853118, "gold": 0x946221,
       "light": 0xF7F2E1}
# (what, text colour, piece, pixel [x, y] of the face the text sits on)
PAIRS = [
    ("date, time (20, 30 px)", "ink", "ui-clock", (12, 12)),
    ("money digits (20 px)", "danger", "ui-clock", (12, 12)),
    ("tooltip and hint text", "ink", "ui-tooltip", (5, 5)),
    ("small text on inset", "inkSoft", "ui-inset", (4, 4)),
    ("small text on vellum", "inkSoft", "ui-tooltip", (5, 5)),
    ("E / H tag chip", "ink", "ui-tooltip", (5, 5)),
    ("map label chip", "ink", "ui-tooltip", (5, 5)),
]


def lum(rgb):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def rgb(n):
    return (n >> 16 & 255, n >> 8 & 255, n & 255)


bad = 0
for what, col, piece, (x, y) in PAIRS:
    idx = px.read_indexed(os.path.join(HERE, piece + ".png"))
    face = tuple(px.PAL[idx[y, x]][:3])
    r = ratio(rgb(INK[col]), face)
    ok = r >= 4.5
    bad += not ok
    print(f"{what:28s} {col:8s} #{INK[col]:06x} on {piece} #{face[0]:02x}{face[1]:02x}{face[2]:02x}"
          f"  {r:5.2f}:1  {'ok' if ok else 'FAIL'}")
sys.exit(1 if bad else 0)
