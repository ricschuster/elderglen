#!/usr/bin/env python3
"""ui-clock: the clock panel, its sky dial and icons, and the energy and health bars (note 146 G8).

Drawn at two HUD units a pixel, half the size of the menu windows, with the same rim as
ui-frame.py: one outline, one highlight, smooth oak, one shadow line, small gold corner caps.
The dial's sky turns by angle, so its hand points at day until 6 pm, at dusk until 8 pm and
then at night. Replaces the clock and energy pieces of ui-hud-seed.py and the dial of
ui-hud-p1b.py (both frozen).

    python3 art-source/ui/ui-clock.py
"""
import importlib.util
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import px  # noqa: E402

spec = importlib.util.spec_from_file_location("ui_frame", os.path.join(HERE, "ui-frame.py"))
uf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(uf)
col, frame, grid, round_corners = uf.col, uf.frame, uf.grid, uf.round_corners

LIT = ["bark0", "bark5", "bark4", "bark4", "bark3", "bark1"]
SHD = ["bark0", "bark2", "bark3", "bark4", "bark4", "bark1"]
CAP = ["kkkkkkk",
       "khhhmdk",
       "khmmmdk",
       "khmmdkk",
       "kmmdk..",
       "kddkk..",
       "kkkk..."]


def caps(p, cap=CAP):
    h, w = p.shape
    for right in (False, True):
        for low in (False, True):
            pal = {"k": "bark0", "h": "gold3" if low or right else "gold4", "m": "gold2",
                   "d": "gold0" if low else "gold1"}
            for y, row in enumerate(cap):
                for x, ch in enumerate(row):
                    if ch != ".":
                        p[h - 1 - y if low else y, w - 1 - x if right else x] = col(pal[ch])
    return round_corners(p)


def clock():
    return caps(frame(24, 24, LIT + ["cream2", "limewash3"], SHD + ["limewash3"], "cream3"))


# The dial: a half disc of sky, 37 wide, on four straight rows and a foot.
R = 18
DIAL_W, DIAL_H = 37, 26
HORIZON = 21


def dial():
    p = np.zeros((DIAL_H, DIAL_W), np.uint8)
    for y in range(HORIZON + 1):
        for x in range(DIAL_W):
            dx, dy = x - R, min(0, y - R)
            d = math.hypot(dx, dy)
            if d > R + 0.3:
                continue
            if d > R - 0.7:
                p[y, x] = col("bark0")
            elif d > R - 1.7:
                p[y, x] = col("gold4" if dx + dy < -14 else "gold3" if dx < 8 else "gold2")
            elif d > R - 2.6:
                p[y, x] = col("gold1")
            else:
                a = math.degrees(math.atan2(HORIZON - y + 0.5, dx))
                a += 2 if (x + y) % 2 else -2
                if a > 68:
                    c = "azure3" if y < 13 + (x + y) % 2 else "azure4"
                elif a > 62:
                    c = "gold4"
                elif a > 56:
                    c = "amber4"
                elif a > 50:
                    c = "roof4"
                else:
                    c = "azure0" if y < 15 + (x + y) % 2 else "azure1"
                p[y, x] = col(c)
    # the sun at mid morning, the moon near midnight, and stars
    for y, row in enumerate(["..ooo..", ".ohhho.", "ohhhmmo", "ohhmmmo", "ohmmmdo", ".ommdo.",
                             "..ooo.."]):
        for x, ch in enumerate(row):
            if ch != ".":
                p[7 + y, 8 + x] = col({"o": "gold1", "h": "gold4", "m": "gold3", "d": "gold2"}[ch])
    for y, row in enumerate([".ww..", "ww...", "ww...", "www.w", ".www."]):
        for x, ch in enumerate(row):
            if ch != ".":
                p[12 + y, 28 + x] = col("cream4" if x < 2 else "limewash5")
    for x, y in ((29, 8), (26, 17), (32, 10)):
        p[y, x] = col("cream4")
    # hills along the horizon, lit by day and dark by night
    for x in range(3, DIAL_W - 3):
        top = HORIZON - 1 - round(1.2 + 1.2 * math.sin(x * 0.42 + 0.6))
        for y in range(top, HORIZON + 1):
            day = x < 24
            p[y, x] = col(("meadow4" if y == top else "meadow3") if day
                          else ("meadow1" if y == top else "meadow0"))
    # the foot: a small oak sill with a gold lip
    for y, (c, inset) in enumerate((("bark0", 0), ("gold3", 0), ("gold1", 0), ("bark0", 0))):
        for x in range(inset, DIAL_W - inset):
            p[HORIZON + 1 + y, x] = col(c)
    for y in (HORIZON + 2, HORIZON + 3):
        p[y, 0] = p[y, -1] = col("bark0")
    return p


def bar_frame():
    """Slice 6, 6, 6, 17: rim, well, and a vellum plate at the foot for the letter."""
    w, h = 18, 36
    lit, shd = ["bark0", "bark5", "bark4", "bark3", "bark1"], ["bark0", "bark2", "bark4", "bark4", "bark1"]
    p = frame(w, h, lit, shd, "bark2")
    p[5:h - 17, 5] = col("bark1")
    p[5, 5:13] = col("bark1")
    y = h - 17  # the crossbar
    for i, c in enumerate(("bark1", "bark5", "bark3", "bark1")):
        p[y + i, 5 if i in (0, 3) else 2:13 if i in (0, 3) else 16] = col(c)
    p[y + 4:h - 5, 5:13] = col("cream3")
    p[y + 4, 5:13] = col("cream2")
    return caps(p, ["kkkkkk", "khhmdk", "khmmdk", "kmmdkk", "kddk..", "kkkk.."])


def fill(ramp):
    cols = [f"{ramp}{k}" for k in ((4, 5, 5, 4, 4, 3, 3, 2) if ramp == "meadow" else (3, 4, 4, 3, 3, 2, 2, 1))]
    return np.array([[col(c) for c in cols]] * 4, np.uint8)


CLOUD = ["....oooo.....",
         "..oohhhhoo...",
         ".ohhhhhhhmo..",
         "ohhhhhhhhmmoo",
         "ohhhhhhmmmmmo",
         "ommmmmmmmmddo",
         ".ooooooooooo."]
SKY = {"o": "azure1", "h": "cream4", "m": "limewash5", "d": "glass3", "r": "azure2", "R": "azure3",
       "y": "gold3", "k": "gold0", "w": "azure4"}
ICONS = {
    "ui-weather-sun": ({"o": "gold0", "h": "gold4", "m": "gold3", "d": "gold2", "r": "gold1"}, [
        "......r......",
        ".r....r....r.",
        "..r.......r..",
        "....ooooo....",
        "...ohhhmmo...",
        "...ohhmmmo...",
        "rr.ohmmmmo.rr",
        "...ommmmdo...",
        "...ommmddo...",
        "....ooooo....",
        "..r.......r..",
        ".r....r....r.",
        "......r......"]),
    "ui-weather-rain": (SKY, CLOUD + [
        ".............",
        "..r...r...r..",
        ".rR..rR..rR..",
        ".r...r...r...",
        "...r...r.....",
        "..rR..rR....."]),
    "ui-weather-storm": ({**SKY, "h": "stone4", "m": "stone3", "d": "stone2", "o": "stone0"}, CLOUD[:-1] + [
        ".oookkkkooo..",
        "....kyyk.....",
        "...kyyk......",
        "..kyyykkk....",
        "..kkkyyk.....",
        "...kyyk......",
        "...kkk......."]),
    "ui-weather-snow": ({**SKY, "s": "azure2"}, CLOUD + [
        ".............",
        "..s.......s..",
        ".sws..s..sws.",
        "..s..sws..s..",
        "......s......",
        "............."]),
    # A windy day (note 166): two curls of air and a leaf they carry.
    "ui-weather-wind": ({"o": "azure1", "s": "azure3", "g": "meadow3", "l": "meadow4",
                         "k": "meadow0"}, [
        "......oooo...",
        ".....oo..oo..",
        ".........oo..",
        "ooooooooooo..",
        "sssssssss....",
        ".............",
        "oooooooooooo.",
        "sssssssssssoo",
        "..kkk....s.oo",
        ".kllgk..oooo.",
        "klllggk......",
        "kllggk.......",
        "kkkkk........"]),
    # Summer: a sunflower head, eight petals round a dark middle.
    "ui-season-summer": ({"o": "gold0", "h": "gold4", "m": "gold3", "d": "gold2", "k": "bark1",
                          "b": "amber1", "c": "amber0"}, [
        ".....ooo.....",
        ".ooo.oho.ooo.",
        ".ohhoohoohmo.",
        ".ohhhohohhmo.",
        "..ohhkkkhmo..",
        "ooookbbckoooo",
        "ohhhkbcckmmmo",
        "ooookccckoooo",
        "..ohmkkkmdo..",
        ".ohmmomommdo.",
        ".ommoomoomdo.",
        ".ooo.omo.ooo.",
        ".....ooo....."]),
    # A festival today: a red pennant on a pole.
    "ui-event-festival": ({"k": "bark0", "p": "bark4", "g": "gold3", "h": "cloth4", "m": "cloth3",
                           "d": "cloth1"}, [
        ".kk..........",
        "kggk.........",
        "kppkkkk......",
        "kppkhhhkkk...",
        "kppkmmhhhhkk.",
        "kppkmmmmmmmmk",
        "kppkmmmmmdkk.",
        "kppkmddkkk...",
        "kppkkkk......",
        "kppk.........",
        "kppk.........",
        "kppk.........",
        ".kk.........."]),
    # A villager's birthday: a gift with a ribbon.
    "ui-event-birthday": ({"k": "cloth0", "h": "cloth4", "m": "cloth3", "d": "cloth2", "w": "cream4",
                           "y": "gold3"}, [
        "..kkk...kkk..",
        ".kyyyk.kyyyk.",
        ".kyykykykyyk.",
        "..kkyyyyykk..",
        "kkkkkyyykkkkk",
        "khhhhyyyhhhmk",
        "kmmmmyyymmmdk",
        "kkkkkyyykkkkk",
        ".khmmyyymmdk.",
        ".khmmyyymmdk.",
        ".khmmyyymmdk.",
        ".kmddyyydddk.",
        ".kkkkkkkkkkk."]),
}
PIECES = {
    "ui-clock": clock,
    "ui-dial-big": dial,
    "ui-energy-frame": bar_frame,
    "ui-energy-fill": lambda: fill("meadow"),
    "ui-energy-low": lambda: fill("roof"),
    **{k: (lambda v=v: grid(v[1], v[0])) for k, v in ICONS.items()},
}

if __name__ == "__main__":
    for k, f in PIECES.items():
        px.write_indexed(f(), os.path.join(HERE, k + ".png"))
    print(f"wrote {len(PIECES)} PNGs in art-source/ui/")
