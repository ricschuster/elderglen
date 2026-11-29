# Test strip after v7 (note 99): renders make_target.py three ways and shows the same three
# crops of each at 4x: A v7 as is, B outline in the thing's own dark hue, C B plus drawn tufts,
# rounded shapes and warm light. Run: python3 make_strip.py (writes target-strip.png here).
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

VARS = [("A", "A  v7 as is"), ("B", "B  outline in the thing's own dark colour"),
        ("C", "C  B + drawn tufts, rounded shapes, warm light")]
CROPS = [(0, 0, 124, 84), (144, 0, 320, 112), (8, 100, 116, 180)]  # cottage, fence and tree, crops
Z, PAD = 4, 16
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
BG, TXT = (236, 224, 196), (40, 30, 40)
tmp = tempfile.mkdtemp()
pics = []
for v, _ in VARS:
    out = os.path.join(tmp, f"{v}.png")
    subprocess.run([sys.executable, "make_target.py", out], env={**os.environ, "VARIANT": v}, check=True)
    pics.append(Image.open(out).convert("RGB"))
w = sum((c[2] - c[0]) * Z for c in CROPS) + PAD * (len(CROPS) + 1)
rowh = max((c[3] - c[1]) * Z for c in CROPS) + 36
sheet = Image.new("RGB", (w, PAD + len(VARS) * (rowh + PAD)), BG)
d = ImageDraw.Draw(sheet)
for r, ((v, label), im) in enumerate(zip(VARS, pics)):
    y = PAD + r * (rowh + PAD)
    d.text((PAD, y), label, font=font, fill=TXT)
    x = PAD
    for c in CROPS:
        part = im.crop(c)
        sheet.paste(part.resize((part.width * Z, part.height * Z), Image.NEAREST), (x, y + 32))
        x += part.width * Z + PAD
sheet.save("target-strip.png")
print("target-strip.png", sheet.size)
