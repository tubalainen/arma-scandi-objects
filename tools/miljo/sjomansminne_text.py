"""Texten på sjömansminnet (ärende 17). Alla namn, skeppet och platsen är påhittade. Vit = huggen yta."""
from PIL import Image, ImageDraw, ImageFont
import os
W, H = 2048, 2400
B = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(B)
F = lambda n, fet=False: ImageFont.truetype("C:/Windows/Fonts/" + ("georgiab.ttf" if fet else "georgia.ttf"), n)


def rad(y, t, n, luft=0, fet=False):
    f = F(n, fet)
    b = [d.textlength(c, font=f) + luft for c in t]
    x = W / 2 - (sum(b) - luft) / 2
    assert x > 120, t
    for c, w in zip(t, b):
        d.text((x, y), c, font=f, fill=255)
        x += w


rad(130, "TILL MINNE AV DEM", 132, 16)
rad(310, "SOM HAVET BEHÖLL", 132, 16)
d.line((W / 2 - 420, 545, W / 2 - 60, 545), fill=255, width=9), d.line((W / 2 + 60, 545, W / 2 + 420, 545), fill=255, width=9)
d.polygon([(W / 2, 515), (W / 2 + 30, 545), (W / 2, 575), (W / 2 - 30, 545)], fill=255)
rad(660, "SKONAREN TÄRNVIK", 112, 14)
rad(820, "NOVEMBER 1897", 96, 14)
for i, n in enumerate(("ELIAS NORRSUND", "ANTON SKÄRLUND", "KARL BERGHAMN", "JOHAN TÅNGÖ", "NILS STRANDMO", "OSKAR LÅNGREV")):
    rad(1060 + i * 150, n, 100, 12)
rad(2080, "HAMNEN VÄNTAR ÄN", 88, 12)
B.save(os.path.join(os.environ.get("MILJOTMP", "Q:/Claude/skandinaviska objekt/.tmp/miljo"), "e3", "minnestext.png"))
