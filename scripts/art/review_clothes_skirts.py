#!/usr/bin/env python3
"""Review sheet of the skirts and trousers (note 170): clothes-skirts-trousers.png, clothes-skirts-walk.gif;
and clothes-walk.gif, the trousers and shirts whose trim has to follow the walk.

Also checks that the plain skirt with the waist-length shirt draws the skirted farmers as today.
Usage: review_clothes_skirts.py [out folder]
"""
import functools
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review_clothes_first as rv  # noqa: E402

rv.px.read_indexed = functools.lru_cache(None)(rv.px.read_indexed)
BODIES = ["human-m", "human-f", "dwarf-m", "dwarf-f", "halfling-m", "halfling-f", "elf-m", "elf-f"]
PIECES = json.load(open(os.path.join(rv.P, "clothes", "skirts.json")))["skirts"]
PIECES += [p for p in json.load(open(os.path.join(rv.ROOT, "src", "content", "tailoring.json")))["pants"]
           if p["id"] != "cream-breeches"]
rv.CLOTHES.update({p["id"]: ("trousers", p["color"]) for p in PIECES})
rv.CLOTHES["base-shirt"] = ("shirt", rv.LOOK["shirt"])
SKIRTS = [p["id"] for p in PIECES if "skirt" in p["id"]]


def fig(name, body, d=0, f=0, colour=None):
    shirt = "base-shirt" if body.endswith("-f") else None
    col = {"shirt": "#c8b890" if name != "plain-skirt" else rv.LOOK["shirt"]}
    return rv.figure(body, d, f, shirt=shirt, trousers=name, colours={**col, **({"trousers": colour} if colour else {})})


def check():
    for race in ("human", "dwarf", "halfling", "elf", "wizard"):
        b, n, big = race + "-f", 0, 0
        for d in range(3):
            for f in range(4):
                new, old = (np.array(i).astype(int) for i in (fig("plain-skirt", b, d, f), rv.figure(b, d, f)))
                diff = np.abs(new - old).max(2)
                n, big = n + (diff > 0).sum(), max(big, diff.max())
        print(f"{b}: plain skirt against today: {n} pixels differ in 12 cells, by at most {big} of 255")


def walk():
    names = ["rust-trousers", "plum-trousers", "river-breeches", "work-trousers", "night-trousers", "slate-trousers",
             "rose-vest", "moss-jerkin", "stripe-shirt"]
    shirts = {p["id"]: p["color"] for p in json.load(open(os.path.join(rv.ROOT, "src", "content", "tailoring.json")))["shirts"]}
    rv.CLOTHES.update({n: ("shirt", shirts[n]) for n in names if n in shirts})
    bodies, frames = ["human-m", "elf-f", "dwarf-m"], []
    for f in range(4):
        g = Image.new("RGBA", (len(names) * 2 * 72, len(bodies) * 122), rv.GRASS)
        for i, n in enumerate(names):
            for j, b in enumerate(bodies):
                for d in range(2):
                    legs = "base-trousers" if b.endswith("-f") else None
                    one = rv.figure(b, d, f, shirt=n, trousers=legs, colours={"trousers": rv.LOOK["trousers"]}) if n in shirts else fig(n, b, d, f)
                    g.alpha_composite(rv.zoom(rv.grounded(one), 3), ((i * 2 + d) * 72, j * 122))
        frames.append(g.convert("P"))
    frames[0].save(os.path.join(rv.OUT, "clothes-walk.gif"), save_all=True, append_images=frames[1:], duration=150, loop=0)


def main():
    check()
    walk()
    step, row = 3 * 50 + 10, 118
    im = Image.new("RGBA", (130 + len(BODIES) * step + 20, 24 + len(PIECES) * (row + 44)), rv.GRASS)
    dr = ImageDraw.Draw(im)
    for j, b in enumerate(BODIES):
        dr.text((134 + j * step, 6), b, fill="white")
    for i, p in enumerate(PIECES):
        y = 24 + i * (row + 44)
        dr.text((6, y + 4), p["name"], fill="white")
        dr.rectangle((6, y + 24, 57, y + 75), fill=(226, 204, 160), outline=(90, 60, 40))
        im.alpha_composite(rv.zoom(rv.icon(p["id"]), 3), (8, y + 26))
        im.alpha_composite(rv.icon(p["id"]), (70, y + 42))
        for j, b in enumerate(BODIES):
            for d in range(3):
                g = rv.grounded(fig(p["id"], b, d))
                im.alpha_composite(rv.zoom(g, 3).crop((12, 0, 60, 120)), (132 + j * step + d * 50, y))
                im.alpha_composite(g, (140 + j * step + d * 24, y + 120))
    im.convert("RGB").save(os.path.join(rv.OUT, "clothes-skirts-trousers.png"))
    frames = []
    bodies = ["human-m", "human-f", "dwarf-f", "elf-f"]
    for f in range(4):
        g = Image.new("RGBA", (len(bodies) * 2 * 72, len(SKIRTS) * 122), rv.GRASS)
        for i, n in enumerate(SKIRTS):
            for j, b in enumerate(bodies):
                for d in range(2):
                    g.alpha_composite(rv.zoom(rv.grounded(fig(n, b, d, f)), 3), ((j * 2 + d) * 72, i * 122))
        frames.append(g.convert("P"))
    frames[0].save(os.path.join(rv.OUT, "clothes-skirts-walk.gif"), save_all=True, append_images=frames[1:], duration=150, loop=0)
    still = Image.new("RGB", (frames[0].width, frames[0].height))
    still.paste(frames[1].convert("RGB"))
    if len(sys.argv) > 2:
        still.save(sys.argv[2])


if __name__ == "__main__":
    main()
