"""Fabrikens skylt (påhittat företag, 2000-tal): 2048x512, RGB-TIF för import."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT = Path(sys.argv[1])
W, H = 2048, 512
im = Image.new("RGB", (W, H), (236, 237, 235))
d = ImageDraw.Draw(im)
blue = (24, 62, 110)
d.rectangle((0, H - 58, W, H), fill=blue)
# märke: kugghjul med älghorn-liknande Ä i mitten
import math
cx, cy, R = 235, 222, 150
pts = []
for i in range(48):
    r = R if i % 4 in (0, 1) else R - 26
    a = 2 * math.pi * i / 48
    pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
d.polygon(pts, fill=blue)
d.ellipse((cx - 98, cy - 98, cx + 98, cy + 98), fill=(236, 237, 235))
def font(sz, bold=True):
    return ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", sz)
d.text((cx, cy - 6), "ÄM", font=font(104), fill=blue, anchor="mm")
d.text((440, 160), "ÄLGSJÖ MEKANISKA", font=font(140), fill=blue, anchor="lm")
d.text((446, 330), "Svets  ·  Skärning  ·  Legotillverkning", font=font(76, False), fill=(60, 64, 68), anchor="lm")
assert d.textlength("ÄLGSJÖ MEKANISKA", font=font(140)) + 440 < W - 40, "för bred"
OUT.parent.mkdir(parents=True, exist_ok=True)
im.save(OUT, compression=None)
im.resize((1024, 256)).save(Path(".tmp/maskin/skylt.png"))
