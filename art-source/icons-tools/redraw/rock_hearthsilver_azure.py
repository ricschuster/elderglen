"""Recolour the flecks of rock-hearthsilver in art/nature/nature-rocks.png to the azure ramp.

Only colours in the cell for rock-hearthsilver change; the rock body stays.
"""
import json
import sys

from PIL import Image

sys.path.insert(0, "art-source/tools")
import px  # noqa: E402

pal = px.variant_palette("home")
az = [tuple(pal[px.INDEX_OF[("azure", s)]][:3]) for s in range(5)]
MAP = {
    (244, 239, 232): az[3],
    (249, 246, 243): az[4],
    (187, 177, 175): az[2],
    (38, 30, 30): az[0],
}
j = json.load(open("art/nature/nature-rocks.json"))
k = j["names"].index("rock-hearthsilver")
im = Image.open("art/nature/nature-rocks.png").convert("RGBA")
cols = im.width // 16
x0, y0 = (k % cols) * 16, (k // cols) * 16
n = 0
for y in range(y0, y0 + 16):
    for x in range(x0, x0 + 16):
        p = im.getpixel((x, y))
        if p[3] and p[:3] in MAP:
            im.putpixel((x, y), MAP[p[:3]] + (p[3],))
            n += 1
im.save("art/nature/nature-rocks.png")
print("changed", n)
