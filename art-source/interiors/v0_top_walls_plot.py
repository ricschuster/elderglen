"""Throwaway: before and after plots of two village interiors for note 136 V0.

Flat colour tile plots, 8 px a tile (2x of 4). Void black, wall brown, floor tan, other grey,
fixture blue. Before is the map at git HEAD~N (pass the old ref), after is the working tree.
Writes art-source/build/review/v0-top-walls.png.
"""
import json, subprocess, sys
from PIL import Image

REF = sys.argv[1] if len(sys.argv) > 1 else "HEAD"
T = 8
COL = {0: (10, 8, 8), 7: (120, 84, 52), 3: (214, 190, 140)}

def load(mid, ref):
    path = f"src/content/maps/{mid}.json"
    txt = subprocess.check_output(["git", "show", f"{ref}:{path}"]) if ref else open(path, "rb").read()
    return json.loads(txt)

def plot(j):
    W, H = j["width"], j["height"]
    g = [0] * (W * H)
    fx = [0] * (W * H)
    for l in j["layers"]:
        if l["type"] != "tilelayer":
            continue
        if l["name"].startswith("ground"):
            for i, v in enumerate(l["data"]):
                if v:
                    g[i] = v
        if l["name"] == "fixtures":
            fx = l["data"]
    im = Image.new("RGB", (W * T, H * T))
    px = im.load()
    for y in range(H):
        for x in range(W):
            c = fx[y * W + x] and (70, 100, 160) or COL.get(g[y * W + x], (150, 150, 150))
            for dy in range(T):
                for dx in range(T):
                    px[x * T + dx, y * T + dy] = c
    return im

tiles = []
for mid in ("general-store", "inn"):
    a = plot(load(mid, REF)); b = plot(load(mid, None))
    tiles.append((a, b))
pad = 16
w = sum(a.width + b.width + pad * 3 for a, b in tiles)
h = max(max(a.height, b.height) for a, b in tiles) + pad * 2
out = Image.new("RGB", (w, h), (40, 40, 40))
x = pad
for a, b in tiles:
    out.paste(a, (x, pad)); x += a.width + pad
    out.paste(b, (x, pad)); x += b.width + pad * 2
out.save("art-source/build/review/v0-top-walls.png")
print(f"v0-top-walls.png {out.size}: general store and inn, before (left) and after (right)")
