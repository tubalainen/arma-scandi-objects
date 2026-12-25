r"""Väljer, beskär (16:9, 1920x1080) och numrerar Workshop-bilderna ur .tmp\foto, och gör omslaget. python valj.py publicering_1.0.4"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = Path(__file__).resolve().parents[3]; F, UT = ROOT / ".tmp/foto", ROOT / sys.argv[1]
# namn: (bild, vänsterkant 0-1 av det lediga utrymmet, zoom, höjdläge 0-1)
B = {"systembolaget": ("nya/foto_Systembolaget_01_entre", .52, 1.25, .75), "systembolaget_inne": ("nya/foto_Systembolaget_01_i_butik", 1, 1, 0),
     "polis_se": ("nya/foto_Polishus_SE_entre", .85, 1.15, .8), "polis_inne": ("nya/foto_Polishus_SE_i_reception", .1, 1, 0),
     "alko": ("nya/foto_Alko_01_entre", .45, 1.15, .6), "polis_dk": ("nya/foto_Polishus_DK_fram", .5, 1.7, .55),
     "butik": ("gamla/foto_butik_2", 1, 1.15, .7), "radhus": ("gamla/foto_radhus_2", .45, 1.1, .7), "mack": ("gamla/foto_mack_2", .7, 1.35, .6),
     "lamellhus": ("gamla/foto_lamellhus_1", .9, 1.1, .8)}


def bild(n):
    p, x, z, y = B[n]; im = Image.open(F / (p + ".png")).convert("RGB"); h = im.height / z; b = h * 16 / 9
    l, t = (im.width - b) * x, (im.height - h) * y
    return im.crop((round(l), round(t), round(l + b), round(t + h))).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 50, 2))


ut = UT / "skarmbilder"; ut.mkdir(parents=True, exist_ok=True)
for f in ut.glob("*.jpg"):
    f.unlink()
for i, n in enumerate(B, 1):
    bild(n).save(ut / f"{i:02}_{n}.jpg", quality=92)
o = bild("butik"); sk = Image.new("L", o.size, 0); d = ImageDraw.Draw(sk)
for y in range(1080):
    d.line([(0, y), (1920, y)], fill=int(min(205, max(0, (y - 500) * .8))))
o.paste((14, 22, 30), (0, 0), sk); d = ImageDraw.Draw(o)
for i, n in enumerate(("systembolaget", "polis_se", "systembolaget_inne", "radhus")):
    x = 24 + i * 472; d.rectangle((x - 3, 794, x + 458, 1056), fill=(240, 236, 224)); o.paste(bild(n).resize((456, 257), Image.LANCZOS), (x, 797))
f = lambda s: ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s)
d.text((24, 700), "ARMA SCANDI OBJECTS", font=f(118), fill=(250, 246, 234), anchor="ls")
d.text((28, 762), "Nordic buildings and props for World Editor and Game Master", font=f(42), fill=(250, 246, 234), anchor="ls")
o.save(UT / "omslag.jpg", quality=92)
