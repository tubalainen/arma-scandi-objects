r"""Omslag och skärmbilder till Workshop (1920x1080 JPG under 2 MB) av provbilderna i .tmp -> publicering_1.0.0\."""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = Path(__file__).resolve().parents[2]
T, UT = ROOT / ".tmp", ROOT / "publicering_1.0.0"
G = T / "omslag/gamla"
# namn: (bild, x, y, bredd i 3D-vyn 1728x905, [rutor där Workbench egna symboler målas bort])
B = {
 "sjobod": (G / "SO_Sjobod_01.png", 165, 0, 1400, [(928, 106, 1012, 134)]),
 "skola": (T / "utstallning/shots_f/skola_2.png", 40, 0, 700, []),
 "butik": (T / "butik/shots/ute_snett.png", 165, 60, 1400, [(210, 176, 290, 204), (848, 357, 916, 378), (868, 326, 960, 352), (1280, 276, 1420, 304)]),
 "vardagsrum": (T / "villa/inred/shots/I_vardagsrum.png", 165, 60, 1400, []),
 "butik_inne": (T / "butik/shots/in_oversikt.png", 165, 60, 1400, []),
 "vattentorn": (G / "gata04N.png", 165, 0, 1400, [(1015, 384, 1115, 412)]),
 "lekplats": (T / "utemiljo/shots/lekplats.png", 60, 60, 1480, []),
 "busskur": (T / "utemiljo/shots/kur_glas.png", 165, 0, 1560, []),
 "moraklockor": (T / "mora/shots/alla.png", 0, 0, 600, []),
}


def bild(n):
    p, x, y, b, mal = B[n]
    im = Image.open(p).convert("RGB")
    im = im.crop((362, 150, 2090, 1055)) if im.width == 2558 else im.crop((360, 150, 1262, 755))
    a = np.array(im)
    i = a.astype(int)
    m = ((i[..., 0] > 215) & (i[..., 1] < 45) & (i[..., 2] < 45)).astype(np.uint8) * 255        # Workbench röda streck
    for r in mal:                                                                           # Workbench text: avviker från omgivningen
        d = np.abs(i - cv2.medianBlur(a, 15).astype(int)).max(2)
        m[r[1]:r[3], r[0]:r[2]] |= ((d > 40)[r[1]:r[3], r[0]:r[2]] * 255).astype(np.uint8)
    if m.any():
        im = Image.fromarray(cv2.inpaint(a, cv2.dilate(m, np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA))
    b = min(b, im.width - x)
    h = round(b * 9 / 16)
    y = min(y, im.height - h)
    return im.crop((x, y, x + b, y + h)).resize((1920, 1080), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))


def spara(im, namn):
    im.save(UT / namn, quality=92)
    print(namn, im.size, (UT / namn).stat().st_size // 1024, "kB")


UT.mkdir(exist_ok=True)
for f in UT.glob("skarmbild_*.jpg"):
    f.unlink()
for i, n in enumerate([n for n in B if n != "moraklockor"], 1):       # klockorna bara på omslaget
    spara(bild(n), f"skarmbild_{i:02}_{n}.jpg")
o = bild("sjobod")
rad = ["skola", "butik", "vardagsrum", "moraklockor"]
w, h = 456, 257
sk = Image.new("L", (1920, 1080), 0)
d = ImageDraw.Draw(sk)
for y in range(1080):
    d.line([(0, y), (1920, y)], fill=int(min(200, max(0, (y - 480) * .6))))
o.paste((14, 22, 30), (0, 0), sk)
for i, n in enumerate(rad):
    x = 24 + i * 472
    ImageDraw.Draw(o).rectangle((x - 3, 794, x + w + 2, 797 + h + 2), fill=(240, 236, 224))
    o.paste(bild(n).resize((w, h), Image.LANCZOS), (x, 797))
d = ImageDraw.Draw(o)
f = lambda s: ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", s)
d.text((24, 700), "ARMA SCANDI OBJECTS", font=f(118), fill=(250, 246, 234), anchor="ls")
d.text((28, 762), "Swedish buildings and props for World Editor and Game Master", font=f(42), fill=(250, 246, 234), anchor="ls")
spara(o, "omslag.jpg")
