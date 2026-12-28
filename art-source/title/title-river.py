"""Turn the far river of art/title/title-valley.png from sunrise peach into water (note 150).

Done once by hand rule on the finished picture (the PNG is the source): players took the
peach stretch for a dry bed or a road. Peach inside the river becomes the water's own
steps, dark to light in level ripples, and a few short ones near the sun keep a warm glint. Running it again changes nothing, as no peach is left but
the glints.
"""

import re

import numpy as np
from PIL import Image

from title_common import OUT, noise2, ramp

src = open(__file__.replace("title-river", "title-valley")).read()
env = {"np": np, "H": 360, "W": 640}
env["YY"], env["XX"] = np.mgrid[0:360, 0:640]
exec(re.search(r"RIVER = \[.*?\n\]\n", src, re.S)[0], env)
exec(re.search(r"def river_mask.*?return mask\n", src, re.S)[0], env)

path = OUT / "title-valley.png"
img = np.array(Image.open(path).convert("RGB")).astype(int)
river = env["river_mask"](0.6) & (env["XX"] > 214)
warm = river & (img[..., 0] > img[..., 2] + 20) & (img[..., 0] > 200)
steps = ramp("water", 3, 4, 5)
out = img.copy()
# The body, with long level ripples: darker ones near, lighter ones toward the sun.
wave = noise2(360, 640, 1.5, 22, 61) + 0.5 * noise2(360, 640, 1.1, 9, 62)
near = np.clip((env["YY"] - 175) / 45, 0, 1)
idx = np.clip(np.floor(1.5 + 1.0 * wave - 0.5 * near), 0, 2).astype(int)
out[warm] = np.array(steps)[idx[warm]]
# Glints: level runs of four to nine pixels where the sun lies on the water.
glint = warm & (noise2(360, 640, 1.0, 7, 77) > 0.62) & (env["XX"] > 285)
out[glint] = (250, 215, 156)
Image.fromarray(out.astype(np.uint8)).quantize(256).save(path, optimize=True)
print("water", int(warm.sum()), "glints", int(glint.sum()), "steps", steps)
