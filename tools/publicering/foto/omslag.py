r"""Gör Workshop-omslaget "Swedish Objects" (1920x1080 jpg) av bilderna i .tmp\foto. python omslag.py <fotomapp> <utfil.jpg>
Typsnittet Barlow (OFL, Google Fonts) ligger bredvid skriptet, så att det går att köra utan Windows typsnitt."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
F, UT, FONT = Path(sys.argv[1]), Path(sys.argv[2]), Path(__file__).resolve().parent / "Barlow-Medium.ttf"
# namn: (bild, vänsterkant 0-1 av det lediga utrymmet, zoom, höjdläge 0-1), samma som i valj.py
B = {"station": ("gamla/foto_station_2", .92, 1.27, 1), "systembolaget": ("nya/foto_Systembolaget_01_entre", .52, 1.25, .75),
     "polis_se": ("nya/foto_Polishus_SE_entre", .85, 1.15, .8), "butik": ("gamla/foto_butik_2", 1, 1.15, .7), "radhus": ("gamla/foto_radhus_2", .32, 1.75, .62)}


def bild(n):
    p, x, z, y = B[n]
    im = Image.open(F / (p + ".png")).convert("RGB")
    h = im.height / z
    b = h * 16 / 9
    l, t = (im.width - b) * x, (im.height - h) * y
    return im.crop((round(l), round(t), round(l + b), round(t + h))).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 50, 2))


o = bild("station")
sk = Image.new("L", o.size, 0)
d = ImageDraw.Draw(sk)
for y in range(1080):
    d.line([(0, y), (1920, y)], fill=int(min(215, max(0, (y - 480) * .95))))
o.paste((14, 22, 30), (0, 0), sk)
d = ImageDraw.Draw(o)
for i, n in enumerate(("systembolaget", "polis_se", "butik", "radhus")):
    x = 24 + i * 472
    d.rectangle((x - 3, 794, x + 458, 1056), fill=(240, 236, 224))
    o.paste(bild(n).resize((456, 257), Image.LANCZOS), (x, 797))
f = lambda s: ImageFont.truetype(str(FONT), s)
d.text((22, 700), "SWEDISH OBJECTS", font=f(140), fill=(250, 246, 234), anchor="ls")
d.text((28, 762), "Swedish buildings and props for World Editor and Game Master", font=f(44), fill=(250, 246, 234), anchor="ls")
UT.parent.mkdir(parents=True, exist_ok=True)
o.save(UT, quality=92)
