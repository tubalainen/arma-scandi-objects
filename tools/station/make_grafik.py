r"""Stationens grafikatlas (2048 x 2048): skyltar, avgångstavla, tidtabeller, biljettautomat, boxar, tidningar, klocka.

    python tools\station\make_grafik.py     -> Assets/.../Station/Data/SO_Station_Grafik_BCR.tif + tools/station/grafik.json

Alla namn (Älgsjö, Skogståg, Pendlarkiosken) och motiv är påhittade. Affischens bild: PixelDojo (.tmp/station/affisch.png).
"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Infrastructure/Nordic/Station/Data/SO_Station_Grafik_BCR.tif"
S = 2048
im = Image.new("RGB", (S, S), (120, 120, 120))
d = ImageDraw.Draw(im)
R = random.Random(12)
CELL = {}
BLUE, WHITE, YEL = (16, 46, 104), (245, 246, 244), (244, 200, 40)
DARK = (28, 30, 34)


def font(sz, bold=True):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"), sz)


def cell(name, x, y, w, h, bg):
    CELL[name] = [x, y, w, h]
    d.rectangle((x - 4, y - 4, x + w + 3, y + h + 3), fill=bg)      # 4 px utfall mot blödning i mipparna
    return x, y, w, h


def text(x, y, w, h, s, fill, mx=400, bold=True, anchor="mm"):
    z = mx
    while z > 8 and (d.textlength(s, font=font(z, bold)) > w or z > h):
        z -= 2
    px = {"l": x, "m": x + w / 2, "r": x + w}[anchor[0]]
    d.text((px, y + h / 2), s, font=font(z, bold), fill=fill, anchor=anchor)


# skyltar
x, y, w, h = cell("namn", 4, 4, 1016, 254, BLUE)
text(x + 60, y + 10, w - 120, h - 20, "Älgsjö", WHITE, 200)
x, y, w, h = cell("vanthall", 4, 268, 504, 126, BLUE)
text(x + 20, y, w - 40, h, "Vänthall", WHITE, 84)
x, y, w, h = cell("gods", 516, 268, 504, 126, (240, 238, 228))
d.rectangle((x + 6, y + 6, x + w - 7, y + h - 7), outline=DARK, width=5)
text(x + 30, y, w - 60, h, "GODSMAGASIN", DARK, 62)
x, y, w, h = cell("kiosk", 4, 404, 1016, 190, (196, 38, 46))
text(x + 170, y + 6, w - 210, h - 12, "PENDLARKIOSKEN", (255, 250, 235), 98)
d.rounded_rectangle((x + 34, y + 62, x + 112, y + 142), 14, fill=(255, 250, 235))          # kaffemugg
d.arc((x + 96, y + 74, x + 146, y + 122), -90, 90, fill=(255, 250, 235), width=11)
for k in range(3):
    d.line((x + 52 + k * 21, y + 50, x + 58 + k * 21, y + 34, x + 52 + k * 21, y + 18), fill=(255, 250, 235), width=6)
x, y, w, h = cell("biljetter", 1028, 594, 504, 100, BLUE)
text(x + 20, y, w - 40, h, "Biljetter", WHITE, 70)
x, y, w, h = cell("forvaring", 1540, 594, 504, 100, BLUE)
text(x + 20, y, w - 40, h, "Förvaring", WHITE, 70)

# avgångstavla
x, y, w, h = cell("tavla", 1028, 4, 1016, 580, (10, 14, 28))
d.rectangle((x, y, x + w, y + 84), fill=(24, 66, 138))
text(x + 26, y, 500, 84, "Avgående tåg", WHITE, 56, anchor="lm")
text(x, y, w - 26, 84, "14:07", YEL, 56, anchor="rm")
for c, s in ((26, "Tid"), (210, "Till"), (690, "Spår"), (810, "Anm.")):
    d.text((x + c, y + 112), s, font=font(30, False), fill=(150, 170, 200), anchor="lm")
for k, (t, to, sp, an) in enumerate((("14:18", "Björkmora", "1", ""), ("14:32", "Tallköping C", "2", ""), ("14:49", "Granviken", "1", "Ny tid 14:55"),
                                     ("15:18", "Björkmora", "1", ""), ("15:32", "Tallköping C", "2", "Buss ersätter"), ("16:04", "Norrånäs", "1", ""))):
    yy = y + 142 + k * 71
    if k % 2 == 0:
        d.rectangle((x, yy, x + w, yy + 71), fill=(18, 26, 48))
    for c, s, f in ((26, t, YEL), (210, to, WHITE), (700, sp, WHITE)):
        d.text((x + c, yy + 36), s, font=font(46), fill=f, anchor="lm")
    d.text((x + 790, yy + 36), an, font=font(30, False), fill=(255, 170, 60), anchor="lm")

# biljettautomat (1:2)
x, y, w, h = cell("automat", 4, 604, 380, 760, (36, 84, 72))
text(x + 20, y + 14, w - 40, 60, "Skogståg", WHITE, 54)
d.rectangle((x, y + 84, x + w, y + 92), fill=YEL)
d.rounded_rectangle((x + 40, y + 120, x + w - 40, y + 380), 10, fill=(12, 16, 22))
d.rectangle((x + 54, y + 134, x + w - 54, y + 366), fill=(214, 230, 226))
text(x + 60, y + 140, w - 120, 40, "Välkommen!", (30, 60, 54), 32)
for k, s in enumerate(("Köp biljett", "Hämta biljett", "Tidtabell")):
    d.rounded_rectangle((x + 74, y + 190 + k * 56, x + w - 74, y + 236 + k * 56), 8, fill=(36, 110, 92))
    text(x + 80, y + 190 + k * 56, w - 160, 46, s, WHITE, 28)
d.rounded_rectangle((x + 40, y + 410, x + 200, y + 540), 8, fill=(150, 156, 158))
for i in range(4):
    for j in range(3):
        d.rectangle((x + 54 + j * 47, y + 420 + i * 29, x + 92 + j * 47, y + 443 + i * 29), fill=(60, 64, 68))
d.rounded_rectangle((x + 220, y + 410, x + w - 40, y + 540), 8, fill=(150, 156, 158))
d.rectangle((x + 238, y + 466, x + w - 58, y + 476), fill=(12, 12, 12))
text(x + 224, y + 416, w - 270, 36, "Kort", (30, 30, 30), 28)
d.rounded_rectangle((x + 60, y + 590, x + w - 60, y + 700), 10, fill=(10, 12, 12), outline=(150, 156, 158), width=8)

# förvaringsboxar: 3 x 4 luckor
x, y, w, h = cell("boxar", 394, 604, 380, 760, (70, 76, 82))
for i in range(4):
    for j in range(3):
        a, b, cw, ch = x + 4 + j * 124, y + 4 + i * 188, 120, 184
        d.rectangle((a, b, a + cw, b + ch), fill=(224, 150, 40) if (i + j) % 5 else (206, 134, 32), outline=(60, 50, 30), width=3)
        text(a + 10, b + 12, 50, 34, str(i * 3 + j + 1), DARK, 32)
        d.rectangle((a + 84, b + 84, a + 108, b + 124), fill=(60, 62, 66))
        d.ellipse((a + 90, b + 92, a + 102, b + 104), fill=(190, 190, 190))

# tidtabeller, karta, affisch (0,7)
W2, H2 = 250, 354


def sheet(nm, x, y, bg, title, sub):
    x, y, w, h = cell(nm, x, y, W2, H2, bg)
    d.rectangle((x, y, x + w, y + 46), fill=DARK)
    text(x + 10, y, w - 20, 46, title, bg, 32)
    text(x + 10, y + 50, w - 20, 24, sub, DARK, 18, False)
    return x, y, w, h


PL = ["Björkmora", "Tallköping C", "Granviken", "Norrånäs", "Älvhult", "Lingonhed"]
for nm, xx, bg, ti in (("avgang", 784, (248, 214, 60), "Avgång"), ("ankomst", 1042, (242, 242, 238), "Ankomst")):
    x, y, w, h = sheet(nm, xx, 704, bg, ti, "Älgsjö  12 dec 2004 – 18 jun 2005")
    for k in range(25):
        yy = y + 82 + k * 10.6
        t = 5 * 60 + 18 + k * 41 + R.randint(0, 9)
        d.text((x + 12, yy), f"{t // 60:02d}:{t % 60:02d}", font=font(10), fill=DARK, anchor="lm")
        d.text((x + 62, yy), PL[(k * 5) % 6], font=font(10, k % 3 == 0), fill=DARK, anchor="lm")
        d.text((x + 196, yy), str(1 + k % 2), font=font(10), fill=DARK, anchor="lm")
        d.line((x + 10, yy + 5, x + w - 10, yy + 5), fill=tuple(int(v * .82) for v in bg))
x, y, w, h = sheet("karta", 1300, 704, (236, 242, 236), "Linjekarta", "Skogståg – lokaltrafik")
pts = {"Björkmora": (40, 310), "Älvhult": (80, 250), "Älgsjö": (122, 200), "Granviken": (190, 150), "Norrånäs": (210, 100), "Lingonhed": (60, 140), "Tallköping C": (140, 320)}
for col, ln in (((190, 40, 40), ("Björkmora", "Älvhult", "Älgsjö", "Granviken", "Norrånäs")), ((30, 90, 160), ("Tallköping C", "Älgsjö", "Lingonhed"))):
    d.line([(x + pts[n][0], y + pts[n][1]) for n in ln], fill=col, width=7)
for n, (a, b) in pts.items():
    r = 9 if n == "Älgsjö" else 6
    d.ellipse((x + a - r, y + b - r, x + a + r, y + b + r), fill=WHITE, outline=DARK, width=3)
    d.text((x + a + 12, y + b - 10), n, font=font(14 if n == "Älgsjö" else 11), fill=DARK, anchor="lm" if a < 180 else "rm")
x, y, w, h = cell("info", 1558, 704, W2, H2, (250, 250, 248))
d.rectangle((x, y, x + w, y + 46), fill=(196, 38, 46))
text(x + 10, y, w - 20, 46, "Banarbete", WHITE, 32)
for k, s in enumerate(("Lördag 9 april ersätts tågen", "mellan Älgsjö och Granviken", "av buss.", "", "Bussen går från stations-", "huset på gatusidan.", "", "Räkna med 25 minuter", "längre restid.", "", "Välkommen ombord!", "Skogståg")):
    d.text((x + 16, y + 72 + k * 22), s, font=font(16, k >= 10), fill=DARK, anchor="lm")
A = ROOT / ".tmp/station/affisch.png"
x, y, w, h = cell("affisch", 1428, 1072, 616, 824, (240, 232, 205))
im.paste(Image.open(A).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
text(x + 60, y + 40, w - 120, 90, "TA TÅGET", (250, 244, 222), 104)
text(x + 60, y + 128, w - 120, 50, "TILL ÄLGSJÖ", (250, 244, 222), 58)

# tidningsomslag 4 x 4
x, y, w, h = cell("tidningar", 784, 1072, 636, 636, (30, 30, 32))
NM = ["VECKANS\nKORSORD", "HUS &\nSTUGA", "FISKE\nNYTT", "TRAKTOR\nBLADET", "STICKAT", "MOTOR\nMAGASINET", "SKVALLER\nBLADET", "VILT &\nSKOG", "TÅG\nVÄNNEN", "BAK\nMED\nOSS", "HOCKEY\nEXTRA",
      "TRÄD\nGÅRD", "ÄLGSJÖ\nPOSTEN", "DATOR\nHJÄLPEN", "SERIE\nTIDNING", "RESA\nBILLIGT"]
CO = [(200, 40, 40), (30, 110, 170), (40, 130, 80), (230, 170, 30), (150, 60, 130), (30, 40, 60), (240, 100, 140), (90, 70, 40)]
for k, n in enumerate(NM):
    a, b = x + 6 + (k % 4) * 157, y + 6 + (k // 4) * 157
    c = CO[(k * 3) % 8]
    d.rectangle((a, b, a + 150, b + 150), fill=c)
    d.ellipse((a + 30, b + 60, a + 130, b + 170), fill=tuple(min(255, v + 60) for v in c))
    d.rectangle((a, b + 150, a + 150, b + 156), fill=(30, 30, 32))
    for i, s in enumerate(n.split("\n")):
        text(a + 6, b + 4 + i * 26, 138, 26, s, (255, 252, 230), 26)
    d.rectangle((a + 10, b + 112, a + 70, b + 118), fill=WHITE)
    d.rectangle((a + 10, b + 126, a + 96, b + 132), fill=WHITE)
# godis och cigaretthylla
x, y, w, h = cell("hylla", 4, 1374, 770, 520, (58, 44, 34))
for r in range(4):
    yy = y + 8 + r * 130
    xx = x + 6
    while xx < x + w - 40:
        cw = R.randint(34, 62)
        c = R.choice(CO + [(240, 240, 235), (250, 210, 60), (90, 180, 200)])
        t = R.randint(6, 40)
        d.rectangle((xx, yy + t, min(xx + cw, x + w - 8), yy + 112), fill=c)
        d.rectangle((xx + 5, yy + t + 14, min(xx + cw, x + w - 8) - 5, yy + t + 30), fill=tuple(255 - v // 3 for v in c))
        d.line((xx + cw, yy + t, xx + cw, yy + 112), fill=(20, 16, 12), width=3)
        xx += cw + 3
    d.rectangle((x, yy + 112, x + w, yy + 122), fill=(200, 196, 184))
# klocka, spårskyltar, varning, wc
x, y, w, h = cell("klocka", 784, 1718, 320, 320, WHITE)
cx, cy = x + 160, y + 160
for k in range(60):
    a = math.radians(k * 6)
    r0, wd = (108, 13) if k % 5 == 0 else (128, 5)
    d.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + 144 * math.sin(a), cy - 144 * math.cos(a)), fill=DARK, width=wd)
for deg, ln, wd in ((63.5, 86, 18), (42, 128, 12)):
    a = math.radians(deg)
    d.line((cx - 26 * math.sin(a), cy + 26 * math.cos(a), cx + ln * math.sin(a), cy - ln * math.cos(a)), fill=DARK, width=wd)
d.line((cx, cy, cx + 100 * math.sin(4.2), cy - 100 * math.cos(4.2)), fill=(200, 30, 30), width=5)
d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(200, 30, 30))
for nm, xx, s in (("spar1", 1114, "1"), ("spar2", 1222, "2")):
    x, y, w, h = cell(nm, xx, 1718, 100, 100, BLUE)
    text(x, y, w, h, s, WHITE, 84)
x, y, w, h = cell("wc", 1330, 1718, 90, 90, BLUE)
text(x + 8, y, w - 16, h, "WC", WHITE, 54)
x, y, w, h = cell("varning", 1114, 1828, 304, 210, YEL)
d.rectangle((x + 6, y + 6, x + w - 7, y + h - 7), outline=DARK, width=6)
for k, s in enumerate(("Gå inte över", "spåret!", "Livsfara")):
    text(x + 16, y + 18 + k * 58, w - 32, 56, s, (180, 20, 20) if k == 2 else DARK, 46)
x, y, w, h = cell("biljettlucka", 4, 1904, 770, 134, (236, 236, 230))
text(x + 20, y + 10, w - 40, 60, "Biljettluckan är stängd", DARK, 50)
text(x + 20, y + 74, w - 40, 44, "Köp biljett i automaten eller i kiosken", DARK, 34, False)
OUT.parent.mkdir(parents=True, exist_ok=True)
im.save(OUT, compression=None)
im.save(ROOT / ".tmp/station/grafik.png")
json.dump({"size": S, "cells": CELL}, open(HERE / "grafik.json", "w", encoding="utf-8"), indent=1)
# överlapp?
c = list(CELL.items())
for i, (n, a) in enumerate(c):
    for m, b in c[i + 1:]:
        if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]:
            print("ÖVERLAPP", n, m)
