"""Grafikatlas för bensinstationen MACKAPÄR (påhittat märke): skyltar, prispelare, pumpar, kyldiskar, varor.

    python tools\\bensin\\make_grafik.py   -> mod\\...\\Bensin\\Data\\SO_Bensin_Grafik_BCR.tif + tools\\bensin\\grafik.json (rutor i UV)
Alla märken och varunamn är påhittade.
"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Bensin/Data"
OUT.mkdir(parents=True, exist_ok=True)
S = 2048
TEAL, TEAL2, GUL, VIT, MORK, ROD = (12, 88, 96), (8, 62, 70), (247, 184, 28), (246, 246, 242), (24, 30, 34), (196, 42, 38)
random.seed(7)
atlas = Image.new("RGB", (S, S), (128, 128, 128))
R = {}


def F(n, s):
    return ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)


B, BL = "bahnschrift.ttf", "ariblk.ttf"


def fit(d, box, text, font=BL, fill=VIT, align="c", maxsize=400):
    x0, y0, x1, y1 = box
    s = maxsize
    while s > 6:
        f = F(font, s)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0:
            break
        s -= 2
    w, h = b[2] - b[0], b[3] - b[1]
    x = x0 if align == "l" else (x1 - w if align == "r" else x0 + (x1 - x0 - w) / 2)
    d.text((x - b[0], y0 + (y1 - y0 - h) / 2 - b[1]), text, font=f, fill=fill)


def logo(d, cx, cy, r, col=GUL, eye=TEAL2):
    """Bensindroppe med älghorn och glad mule."""
    w = max(3, int(r * 0.17))
    for s in (-1, 1):
        base = (cx + s * r * 0.42, cy - r * 0.42)
        tip = (cx + s * r * 1.28, cy - r * 0.95)
        mid = (cx + s * r * 0.95, cy - r * 0.42)
        d.line([base, mid, tip], fill=col, width=w, joint="curve")
        for t in (0.0, 0.33, 0.66):
            p = (mid[0] + (tip[0] - mid[0]) * t, mid[1] + (tip[1] - mid[1]) * t)
            d.line([p, (p[0] - s * r * 0.10, p[1] - r * 0.50)], fill=col, width=w)
        d.ellipse([tip[0] - w / 2, tip[1] - w / 2, tip[0] + w / 2, tip[1] + w / 2], fill=col)
    pts = [(cx, cy - r * 1.35)]
    for k in range(0, 181, 6):
        a = math.radians(-25 + k * 230 / 180)
        pts.append((cx + r * 0.78 * math.cos(a), cy + r * 0.25 + r * 0.78 * math.sin(a)))
    d.polygon(pts, fill=col)
    for s in (-1, 1):
        d.ellipse([cx + s * r * .28 - r * .1, cy - r * .1, cx + s * r * .28 + r * .1, cy + r * .1], fill=eye)
        d.ellipse([cx + s * r * .2 - r * .07, cy + r * .5, cx + s * r * .2 + r * .07, cy + r * .64], fill=eye)
    d.arc([cx - r * .4, cy + r * .45, cx + r * .4, cy + r * .9], 20, 160, fill=eye, width=max(2, int(r * .07)))


def slot(name, x, y, w, h):
    """Rita i 2x och krymp. UV-origo nere till vänster i Blender."""
    im = Image.new("RGB", (w * 2, h * 2), VIT)
    R[name] = [x + 1, y + 1, x + w - 1, y + h - 1]
    return im, ImageDraw.Draw(im), (x, y, w, h)


def done(im, b):
    atlas.paste(im.resize((b[2], b[3]), Image.LANCZOS), (b[0], b[1]))


# --- skärmtakets och butikens band: 1536 x 192
im, d, b = slot("band", 0, 0, 1536, 192)
W, H = im.size
d.rectangle([0, 0, W, H], fill=TEAL)
d.rectangle([0, H * .84, W, H * .93], fill=GUL)
logo(d, 330, 190, 105)
fit(d, (560, 40, W - 330, 290), "MACKAPÄR", BL)
logo(d, W - 160, 200, 80, VIT, TEAL)
done(im, b)
# enfärgat band (samma rand) att fylla ut med
im, d, b = slot("band_tom", 1540, 0, 128, 192)
d.rectangle([0, 0, *im.size], fill=TEAL)
d.rectangle([0, im.size[1] * .84, im.size[0], im.size[1] * .93], fill=GUL)
done(im, b)
# --- logotyp i ruta
im, d, b = slot("logo", 1672, 0, 332, 332)
d.rectangle([0, 0, 664, 664], fill=TEAL)
logo(d, 332, 345, 190)
done(im, b)
# --- prispelare 480 x 1100
im, d, b = slot("pris", 0, 200, 480, 1100)
W, H = im.size
d.rectangle([0, 0, W, H], fill=TEAL)
logo(d, W / 2, 260, 165)
fit(d, (50, 470, W - 50, 620), "MACKAPÄR", BL)
d.rectangle([0, 660, W, 690], fill=GUL)
for i, (n, p, c) in enumerate((("95", "11,24", (30, 130, 60)), ("98", "11,94", (30, 90, 170)), ("E85", "7,84", (120, 160, 40)),
                               ("DIESEL", "10,49", (30, 30, 30)))):
    y = 740 + i * 250
    d.rounded_rectangle([40, y, W - 40, y + 220], 18, fill=MORK)
    d.rounded_rectangle([60, y + 20, 370, y + 200], 14, fill=c)
    fit(d, (80, y + 50, 350, y + 170), n, BL, maxsize=130)
    fit(d, (400, y + 35, W - 70, y + 185), p, "consolab.ttf", (255, 206, 70))
fit(d, (50, 1770, W - 50, 1870), "BUTIK  GRILL  KAFFE", B)
fit(d, (50, 1920, W - 50, 2010), "ÖPPET 06-22", B, GUL)
fit(d, (50, 2060, W - 50, 2130), "SEDLAR & KORT DYGNET RUNT", B)
done(im, b)
# --- pumpfront 280 x 620
im, d, b = slot("pump", 490, 200, 280, 620)
W, H = im.size
d.rectangle([0, 0, W, H], fill=VIT)
d.rectangle([0, 0, W, 170], fill=TEAL)
d.rectangle([0, 160, W, 178], fill=GUL)
logo(d, 90, 95, 48)
fit(d, (165, 40, W - 25, 130), "MACKAPÄR", BL)
d.rounded_rectangle([40, 210, W - 40, 520], 16, fill=MORK)
for i, (t, v) in enumerate((("KRONOR", "347,50"), ("LITER", "30,92"), ("KR/LITER", "11,24"))):
    y = 228 + i * 96
    d.rectangle([60, y, W - 200, y + 80], fill=(150, 168, 138))
    fit(d, (70, y + 8, W - 215, y + 72), v, "consolab.ttf", (20, 28, 20), "r")
    fit(d, (W - 190, y + 20, W - 55, y + 60), t, B)
for i, (n, c) in enumerate((("95", (30, 130, 60)), ("98", (30, 90, 170)), ("E85", (120, 160, 40)), ("DIESEL", (30, 30, 30)))):
    x = 40 + i * 122
    d.rounded_rectangle([x, 560, x + 112, 690], 12, fill=c)
    fit(d, (x + 10, 590, x + 102, 660), n, BL, maxsize=60)
d.rounded_rectangle([40, 720, 250, 900], 12, fill=(70, 76, 80))
d.rectangle([60, 740, 230, 800], fill=(140, 170, 190))
for i in range(12):
    d.rectangle([66 + (i % 4) * 42, 812 + (i // 4) * 28, 98 + (i % 4) * 42, 832 + (i // 4) * 28], fill=(210, 210, 205))
fit(d, (270, 730, W - 40, 790), "KORT", BL, TEAL)
fit(d, (270, 800, W - 40, 850), "Betala här", B, MORK)
fit(d, (270, 855, W - 40, 895), "eller i kassan", B, MORK)
d.rectangle([0, 1090, W, H], fill=TEAL)
fit(d, (40, 940, W - 40, 1000), "STÄNG AV MOTORN", BL, ROD)
fit(d, (40, 1010, W - 40, 1060), "Rökning förbjuden", B, ROD)
fit(d, (40, 1120, W - 40, 1200), "Kör försiktigt, tänk på älgen!", B)
done(im, b)
for i in range(4):
    im, d, b = slot(f"nr{i + 1}", 780 + i * 132, 200, 128, 128)
    d.rectangle([0, 0, 256, 256], fill=GUL)
    fit(d, (40, 40, 216, 216), str(i + 1), BL, TEAL2)
    done(im, b)


# --- varor
COLS = [(200, 40, 40), (240, 180, 30), (40, 110, 180), (40, 140, 70), (230, 110, 30), (120, 50, 130), (240, 240, 235), (30, 30, 34),
        (220, 90, 140), (90, 170, 190)]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def goods(d, x0, y0, x1, y1, kind):
    x = x0
    while x < x1 - 12:
        c = random.choice(COLS)
        n = random.randint(2, 4)
        w = {"flaska": 26, "pase": 62, "burk": 30, "ask": 54, "dunk": 66}[kind]
        hh = (y1 - y0) * random.uniform(.78, .95)
        for _ in range(n):
            if x + w > x1:
                return
            t = y1 - hh
            if kind == "flaska":
                d.rounded_rectangle([x + 2, t + hh * .28, x + w - 2, y1], 6, fill=c)
                d.rectangle([x + w * .34, t + 6, x + w * .66, t + hh * .32], fill=c)
                d.rectangle([x + w * .3, t, x + w * .7, t + 9], fill=VIT)
                d.rectangle([x + 2, t + hh * .5, x + w - 2, t + hh * .72], fill=shade(c, 1.7) if sum(c) < 500 else ROD)
                d.line([x + 7, t + hh * .33, x + 7, y1 - 4], fill=shade(c, 1.4), width=2)
            elif kind == "pase":
                d.polygon([(x + 5, t), (x + w - 5, t), (x + w - 1, y1), (x + 1, y1)], fill=c)
                d.rectangle([x + 5, t, x + w - 5, t + 7], fill=shade(c, .7))
                d.ellipse([x + 10, t + hh * .4, x + w - 10, t + hh * .8], fill=shade(c, 1.5) if sum(c) < 500 else GUL)
                d.rectangle([x + 9, t + hh * .18, x + w - 9, t + hh * .3], fill=VIT)
            elif kind == "dunk":
                d.rounded_rectangle([x + 2, t + hh * .16, x + w - 2, y1], 8, fill=c)
                d.rectangle([x + w * .15, t, x + w * .42, t + hh * .2], fill=shade(c, .6))
                d.rectangle([x + 8, t + hh * .42, x + w - 8, t + hh * .82], fill=VIT)
                d.rectangle([x + 8, t + hh * .5, x + w - 8, t + hh * .6], fill=shade(c, .8))
            else:
                d.rectangle([x + 1, t, x + w - 1, y1], fill=c)
                d.rectangle([x + 4, t + hh * .3, x + w - 4, t + hh * .6], fill=VIT if sum(c) < 560 else TEAL)
            x += w + 2
        x += 5


def shelf(name, x, y, w, h, rows, bg=(214, 216, 214), head=None):
    im, d, b = slot(name, x, y, w, h)
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=bg)
    top = 0
    if head:
        top = int(H * .13)
        d.rectangle([0, 0, W, top], fill=TEAL)
        fit(d, (20, 8, W - 20, top - 10), head, BL)
    rh = (H - top) / len(rows)
    for i, k in enumerate(rows):
        ya, yb = top + i * rh, top + (i + 1) * rh
        d.rectangle([0, ya, W, ya + 16], fill=shade(bg, .62))
        goods(d, 8, ya + 14, W - 8, yb - 20, k)
        d.rectangle([0, yb - 20, W, yb], fill=VIT)
        for q in range(14, W - 50, 92):
            d.rectangle([q, yb - 17, q + 44, yb - 3], fill=GUL if random.random() < .35 else (225, 228, 230), outline=(120, 120, 120))
    done(im, b)


# kylvägg: fem glasdörrar
im, d, b = slot("kyl", 780, 336, 1000, 440)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(236, 240, 240))
d.rectangle([0, 0, W, 90], fill=TEAL)
fit(d, (40, 14, W - 40, 76), "KALL DRICKA      SMÖRGÅSAR      MJÖLK", BL)
for k in range(5):
    x = 8 + k * 398
    d.rectangle([x, 98, x + 390, H - 8], fill=(60, 66, 70))
    d.rectangle([x + 16, 114, x + 374, H - 24], fill=(222, 234, 238))
    for i, kind in enumerate(("flaska", "flaska", "burk", "flaska", "ask")):
        ya = 118 + i * 146
        goods(d, x + 20, ya, x + 370, ya + 132, kind)
        d.rectangle([x + 16, ya + 132, x + 374, ya + 142], fill=(150, 160, 164))
    d.rectangle([x + 352, 360, x + 366, 560], fill=(30, 32, 34))
done(im, b)
shelf("gondol_a", 780, 784, 700, 330, ("pase", "ask", "burk", "pase"))
shelf("gondol_b", 1488, 784, 330, 330, ("ask", "pase", "ask", "burk"))
shelf("bil", 0, 1310, 620, 380, ("dunk", "flaska", "dunk"), head="BILVÅRD & OLJA")
# lösgodis
im, d, b = slot("godis", 630, 1310, 560, 380)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(240, 236, 226))
d.rectangle([0, 0, W, 110], fill=(214, 60, 120))
fit(d, (30, 16, W - 30, 96), "LÖSGODIS  7,90/hg", BL)
for r in range(4):
    for k in range(8):
        x, y = 12 + k * 137, 122 + r * 158
        c = random.choice([(200, 30, 40), (250, 200, 40), (40, 40, 40), (90, 180, 80), (250, 140, 170), (120, 70, 40), (250, 130, 30), (90, 160, 220)])
        d.rounded_rectangle([x, y, x + 128, y + 146], 10, fill=(252, 252, 252), outline=(150, 150, 150), width=3)
        for _ in range(60):
            gx, gy = x + random.randint(10, 108), y + random.randint(34, 124)
            d.ellipse([gx, gy, gx + 16, gy + 13], fill=shade(c, random.uniform(.75, 1.2)))
        d.rectangle([x + 20, y + 6, x + 108, y + 28], fill=(210, 220, 225))
done(im, b)
# tidningar
im, d, b = slot("tidning", 1200, 1310, 420, 560)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(70, 74, 78))
d.rectangle([0, 0, W, 84], fill=TEAL)
fit(d, (20, 12, W - 20, 72), "TIDNINGAR", BL)
T = ["ÄLGJAKT", "KORSORD", "HUSVAGN", "VI MED BIL", "STUGLIV", "SNICKRA", "FISKE NU", "KNEP", "MOPED & JAG", "HÖNSLIV", "TRAKTOR", "SYLT"]
for i in range(12):
    x, y = 14 + (i % 4) * 206, 100 + (i // 4) * 340
    c = COLS[(i * 3) % len(COLS)]
    d.rectangle([x, y, x + 194, y + 262], fill=c)
    d.rectangle([x + 20, y + 80, x + 174, y + 200], fill=shade(COLS[(i * 7 + 2) % len(COLS)], 1.1))
    d.ellipse([x + 60, y + 95, x + 130, y + 190], fill=shade(c, .5))
    d.rectangle([x, y, x + 194, y + 56], fill=VIT)
    fit(d, (x + 8, y + 8, x + 186, y + 48), T[i], BL, ROD if i % 2 else MORK)
    for q in range(3):
        d.rectangle([x + 14, y + 212 + q * 15, x + 150 - q * 20, y + 219 + q * 15], fill=VIT if sum(c) < 520 else MORK)
    d.rectangle([x - 6, y + 262, x + 200, y + 300], fill=(150, 154, 158))
done(im, b)
# grillmeny
im, d, b = slot("meny", 0, 1700, 620, 340)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(28, 32, 34))
d.rectangle([0, 0, W, 100], fill=GUL)
fit(d, (30, 14, W - 30, 88), "MACKANS GRILL & FIKA", BL, TEAL2)
for i, (n, p) in enumerate((("Grillad med bröd", "15:-"), ("Mosbricka, 2 grillade", "39:-"), ("Tunnbrödsrulle", "35:-"), ("Hamburgare 90 g", "25:-"),
                            ("Kaffe, påtår ingår", "10:-"), ("Kaffe + kanelbulle", "20:-"))):
    y = 124 + i * 90
    fit(d, (40, y, 900, y + 62), n, B, VIT, "l", 62)
    fit(d, (980, y, W - 40, y + 62), p, BL, GUL, "r", 62)
done(im, b)
# snus/tobak-skåp, frysbox, kaffemaskin, korvgrill, skyltar
im, d, b = slot("tobak", 630, 1700, 400, 260)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(205, 208, 208))
d.rectangle([0, 0, W, 80], fill=TEAL)
fit(d, (20, 12, W - 20, 68), "SNUS & TOBAK", BL)
for r in range(3):
    for k in range(12):
        x, y = 14 + k * 65, 94 + r * 130
        c = random.choice(COLS)
        d.ellipse([x, y, x + 58, y + 58], fill=c) if r < 2 else d.rectangle([x + 6, y, x + 52, y + 70], fill=c)
        d.ellipse([x + 14, y + 14, x + 44, y + 44], fill=VIT) if r < 2 else d.rectangle([x + 6, y + 40, x + 52, y + 54], fill=VIT)
    d.rectangle([0, 206 + r * 130 - 22, W, 206 + r * 130 - 10], fill=(140, 144, 146))
d.rounded_rectangle([W - 200, H - 100, W - 20, H - 20], 12, fill=ROD)
fit(d, (W - 185, H - 90, W - 35, H - 30), "18 ÅR", BL)
done(im, b)
im, d, b = slot("glass", 1040, 1880, 400, 160)
W, H = im.size
for i in range(H):
    d.line([0, i, W, i], fill=(int(70 + 120 * i / H), int(160 + 60 * i / H), 228))
fit(d, (30, 30, 480, 200), "GLASS", BL)
fit(d, (30, 220, 480, 290), "Isbjörnen, sedan 1961", B)
for i, c in enumerate(((250, 180, 200), (120, 70, 40), (250, 240, 200), (170, 210, 110))):
    x = 510 + i * 70
    d.rounded_rectangle([x, 60, x + 56, 190], 26, fill=c)
    d.rectangle([x + 22, 190, x + 34, 250], fill=(220, 180, 120))
done(im, b)
im, d, b = slot("kaffe", 1630, 1310, 200, 260)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(38, 40, 44))
d.rectangle([20, 20, W - 20, 150], fill=(110, 60, 30))
fit(d, (40, 40, W - 40, 130), "KAFFE", BL)
for i, t in enumerate(("Brygg", "Cappuccino", "Choklad", "Te")):
    d.rounded_rectangle([30, 170 + i * 48, 250, 208 + i * 48], 8, fill=(200, 204, 206))
    fit(d, (40, 176 + i * 48, 240, 202 + i * 48), t, B, MORK)
    d.ellipse([270, 172 + i * 48, 304, 206 + i * 48], fill=(60, 200, 90))
d.rectangle([60, 390, W - 60, 500], fill=(12, 12, 12))
d.polygon([(150, 420), (250, 420), (238, 496), (162, 496)], fill=VIT)
done(im, b)
im, d, b = slot("korv", 1630, 1580, 360, 140)
W, H = im.size
d.rectangle([0, 0, W, H], fill=(178, 182, 184))
d.rectangle([20, 20, W - 20, 190], fill=(60, 34, 24))
for i in range(5):
    d.rounded_rectangle([40, 28 + i * 32, W - 40, 52 + i * 32], 12, fill=(170 + i * 6, 74, 40))
    for q in range(70, W - 60, 60):
        d.line([q, 30 + i * 32, q + 14, 50 + i * 32], fill=(90, 40, 24), width=5)
fit(d, (20, 202, W - 20, 266), "NYGRILLAT!", BL, ROD)
done(im, b)


def sign(name, x, y, w, h, bg, fg, *rows):
    im, d, b = slot(name, x, y, w, h)
    W, H = im.size
    d.rectangle([0, 0, W, H], fill=bg)
    d.rectangle([6, 6, W - 7, H - 7], outline=fg, width=6)
    hh = (H - 40) / len(rows)
    for i, t in enumerate(rows):
        fit(d, (30, 20 + i * hh + 6, W - 30, 20 + (i + 1) * hh - 6), t, BL if i == 0 else B, fg)
    done(im, b)


sign("s_wc", 1630, 1730, 180, 90, TEAL, VIT, "TOALETT")
sign("s_personal", 1820, 1730, 220, 90, VIT, MORK, "PERSONAL", "Obehöriga äga ej tillträde")
sign("s_lager", 1630, 1830, 180, 90, VIT, MORK, "LAGER")
sign("s_kassa", 1820, 1830, 220, 90, TEAL, GUL, "KASSA")
sign("s_oppet", 1840, 1310, 200, 260, TEAL, VIT, "ÖPPET", "Mån-fre 06-22", "Lör 07-22", "Sön 08-22", "Julafton: ring på!")
sign("s_luft", 1830, 384, 210, 210, (24, 74, 160), VIT, "LUFT", "& VATTEN", "Gratis!")
sign("s_rok", 1830, 600, 210, 170, VIT, ROD, "RÖKNING", "och öppen eld förbjuden")
sign("s_jobb", 1826, 784, 214, 330, GUL, TEAL2, "JOBB?", "Vi söker dig som", "kan tanka, grilla", "och prata väder.", "Fråga i kassan!")
sign("s_bulle", 490, 830, 280, 380, (250, 236, 210), (120, 60, 24), "FIKA 20:-", "Kaffe + kanelbulle", "Bakat i förrgår,", "gott i dag!")
sign("s_gasol", 1450, 1930, 170, 110, GUL, MORK, "GASOL", "Fråga i kassan")

rgba = atlas.convert("RGBA")
rgba.putalpha(110)             # grovhet: halvblank plast
rgba.save(OUT / "SO_Bensin_Grafik_BCR.tif", compression=None)
atlas.resize((1024, 1024)).save(ROOT / ".tmp/bensin/grafik.png")
json.dump({k: [v[0] / S, 1 - v[3] / S, v[2] / S, 1 - v[1] / S] for k, v in R.items()}, open(HERE / "grafik.json", "w"), indent=1)
# överlappskontroll
n = list(R.items())
for i, (a, p) in enumerate(n):
    for c, q in n[i + 1:]:
        if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
            print("ÖVERLAPP", a, c)
print(len(R), "rutor")
