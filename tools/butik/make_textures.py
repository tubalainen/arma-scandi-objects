r"""Butiken CIPCA: ritar varuatlas (8x8 påhittade varor) och skyltatlas. RGB = färg, alfa = råhet.
    python tools\butik\make_textures.py      -> Assets/.../Lanthandel/Data/*_BCR.tif + tools/butik/atlas.json
Alla namn och motiv är påhittade, inga riktiga varumärken."""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Commercial/Nordic/Lanthandel/Data"
OUT.mkdir(parents=True, exist_ok=True)
R = random.Random(7)


def font(sz, name="arialbd.ttf"):
    return ImageFont.truetype("C:/Windows/Fonts/" + name, sz)


def fit(d, box, text, fill, name="arialbd.ttf", mx=400, stroke=0, sf=None):
    x0, y0, x1, y1 = box
    s = mx
    while s > 8:
        f = font(s, name)
        b = d.multiline_textbbox((0, 0), text, font=f, align="center", spacing=s * .15, stroke_width=stroke)
        if b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0:
            break
        s -= 2
    d.multiline_text(((x0 + x1 - b[2] - b[0]) / 2, (y0 + y1 - b[3] - b[1]) / 2), text, font=f, fill=fill, align="center",
                     spacing=s * .15, stroke_width=stroke, stroke_fill=sf)


def moose(d, cx, cy, s, col):
    """Älghuvud framifrån, enkel siluett (egen teckning). s = halva bredden."""
    P = lambda pts: [(cx + x * s, cy + y * s) for x, y in pts]
    d.polygon(P([(-.16, -.15), (.16, -.15), (.2, .15), (.13, .55), (.17, .8), (.08, .95), (-.08, .95), (-.17, .8), (-.13, .55), (-.2, .15)]), fill=col)
    for g in (-1, 1):
        d.polygon(P([(g * .16, .0), (g * .42, .02), (g * .2, .16)]), fill=col)
        d.polygon(P([(g * .1, -.12), (g * .34, -.22), (g * .5, -.2), (g * .52, -.5), (g * .62, -.3), (g * .72, -.62), (g * .8, -.35),
                     (g * .95, -.55), (g * .93, -.2), (g * .75, .05), (g * .5, .0), (g * .3, -.08), (g * .12, .0)]), fill=col)


# ------------------------------------------------------------------ varor
N, C = 8, 256
atlas = Image.new("RGB", (N * C, N * C), (128, 128, 128))
ad = ImageDraw.Draw(atlas)
ROWS = [
    ("box", ["KNÄCKE\nBRÖD", "HAVRE\nGRYN", "MÜSLI", "CORN\nFLAKES", "SPAGETTI", "MAKA\nRONER", "PANN\nKAKSMIX", "RIS"]),
    ("box", ["KAFFE\nBRYGG", "KAFFE\nMÖRK", "TE", "O'BOY\n".replace("O'BOY\n", "KAKAO"), "SOCKER", "VETE\nMJÖL", "RÅG\nMJÖL", "STRÖ\nBRÖD"]),
    ("can", ["ÄRTSOPPA", "KROSSADE\nTOMATER", "MAJS", "VITA\nBÖNOR", "RAVIOLI", "ANANAS", "KATT\nMAT", "FISK\nBULLAR"]),
    ("box", ["HAVRE\nKAKOR", "KANEL\nBULLAR", "PEPPAR\nKAKOR", "SKORPOR", "CHIPS", "CHOKLAD", "LÖS\nGODIS", "KEX"]),
    ("box", ["TVÄTT\nMEDEL", "DISK\nMEDEL", "SÅPA", "TOALETT\nPAPPER", "HUSHÅLLS\nPAPPER", "SCHAMPO", "TVÅL", "BLÖJOR"]),
    ("milk", ["MJÖLK\n3,0", "MELLAN\nMJÖLK", "LÄTT\nMJÖLK", "FIL", "YOGHURT\nBLÅBÄR", "GRÄDDE", "SMÖR", "OST"]),
    ("can", ["COLA", "SOCKER\nDRICKA", "PÄRON\nSODA", "LÄTTÖL", "FOLKÖL", "JUL\nMUST", "VATTEN", "SAFT"]),
    ("fruit", ["apple", "banana", "orange", "tomato", "cucumber", "potato", "lettuce", "carrot"]),
]
PAL = [(200, 40, 35), (20, 80, 150), (240, 190, 40), (40, 120, 60), (235, 225, 205), (120, 60, 30), (230, 120, 30), (90, 40, 110),
       (240, 240, 240), (30, 140, 150)]
MILK = [(200, 30, 40), (40, 150, 70), (50, 110, 190), (240, 200, 60), (90, 80, 170), (235, 130, 40), (240, 210, 90), (240, 180, 50)]


def lum(c):
    return .3 * c[0] + .59 * c[1] + .11 * c[2]


for r, (kind, names) in enumerate(ROWS):
    for c, nm in enumerate(names):
        x0, y0 = c * C, r * C
        im = Image.new("RGB", (C, C))
        d = ImageDraw.Draw(im)
        if kind == "fruit":
            base, hi, rad = {"apple": ((170, 30, 25), (225, 80, 60), 26), "banana": ((225, 190, 50), (245, 220, 100), 0),
                             "orange": ((225, 120, 20), (250, 160, 60), 27), "tomato": ((195, 35, 20), (235, 90, 70), 22),
                             "cucumber": ((40, 95, 40), (80, 140, 70), 0), "potato": ((165, 130, 80), (195, 165, 115), 22),
                             "lettuce": ((90, 150, 50), (150, 200, 90), 40), "carrot": ((225, 110, 30), (245, 145, 70), 0)}[nm]
            d.rectangle((0, 0, C, C), fill=tuple(v // 4 for v in base))
            for _ in range(420 if rad else 260):
                x, y = R.uniform(-10, C + 10), R.uniform(-10, C + 10)
                j = R.uniform(.82, 1.1)
                b = tuple(min(255, int(v * j)) for v in base); h = tuple(min(255, int(v * j)) for v in hi)
                if rad:
                    q = rad * R.uniform(.85, 1.1)
                    d.ellipse((x - q - 2, y - q - 2, x + q + 2, y + q + 2), fill=tuple(v // 3 for v in b))
                    d.ellipse((x - q, y - q, x + q, y + q), fill=b)
                    d.ellipse((x - q * .6, y - q * .7, x + q * .2, y + q * .1), fill=h)
                else:
                    a = R.uniform(-.25, .25); l = 60
                    dx, dy = l * math.cos(a), l * math.sin(a)
                    d.line((x - dx, y - dy, x + dx, y + dy), fill=tuple(v // 3 for v in b), width=24)
                    d.line((x - dx, y - dy, x + dx, y + dy), fill=b, width=19)
                    d.line((x - dx * .9, y - dy * .9 - 4, x + dx * .9, y + dy * .9 - 4), fill=h, width=5)
        else:
            col = MILK[c] if kind == "milk" else PAL[(c * 3 + r * 2) % len(PAL)]
            acc = PAL[(c * 5 + r + 3) % len(PAL)]
            if abs(lum(acc) - lum(col)) < 50:
                acc = (250, 245, 230) if lum(col) < 130 else (40, 40, 60)
            if kind == "milk":
                d.rectangle((0, 0, C, C), fill=(244, 244, 240))
                d.rectangle((0, 0, C, 46), fill=col); d.rectangle((0, 200, C, C), fill=col)
                for k in range(5):
                    d.line((k * 60 - 20, 200, k * 60 + 30, 160), fill=col, width=7)
                fit(d, (16, 56, 240, 150), nm, col, mx=70)
            else:
                d.rectangle((0, 0, C, C), fill=col)
                m = (c + r) % 3
                if m == 0:
                    d.ellipse((28, 110, 228, 290), fill=acc)
                elif m == 1:
                    d.rectangle((0, 150, C, 215), fill=acc)
                else:
                    d.polygon([(0, C), (C, 120), (C, C)], fill=acc)
                t = (255, 255, 250) if lum(col) < 140 else (30, 30, 40)
                fit(d, (18, 22, 238, 118), nm, t, mx=70)
                for _ in range(9):
                    x, y = R.randint(70, 180), R.randint(165, 235)
                    q = R.randint(6, 13)
                    d.ellipse((x - q, y - q, x + q, y + q), fill=PAL[R.randrange(len(PAL))])
            if kind == "milk" or (c + r) % 2 == 0:         # kedjans egna märke
                for i, ch in enumerate("CIPCA"):
                    a = 150 + i * 19; b = 216 if kind == "milk" else 222
                    d.rectangle((a, b, a + 17, b + 26), fill=(22, 84, 52) if i % 2 == 0 else (190, 30, 35), outline=(250, 250, 250))
                    fit(d, (a + 2, b + 3, a + 15, b + 23), ch, (255, 255, 255), mx=22)
            if kind == "can":
                d.rectangle((0, 0, C, 12), fill=(190, 190, 190)); d.rectangle((0, C - 12, C, C), fill=(180, 180, 180))
            d.rectangle((0, 0, C - 1, C - 1), outline=tuple(v // 2 for v in col), width=3)
        atlas.paste(im, (x0, y0))


def save(im, name, rough):
    im = im.convert("RGB"); im.putalpha(Image.new("L", im.size, rough))
    im.save(OUT / f"{name}_BCR.tif", compression="tiff_lzw")
    im.convert("RGB").save(ROOT / f".tmp/butik/{name}.png")


# Varuatlasen SO_Butik_Varor görs i make_varor.py sedan 2026-12-28. Den gamla ritade sparas inte: den skulle skriva över den nya.

# ------------------------------------------------------------------ skyltar
S = 2048
sk = Image.new("RGB", (S, S), (230, 230, 225))
d = ImageDraw.Draw(sk)
REG = {}
GREEN, YEL, WHITE, RED = (22, 84, 52), (250, 205, 60), (248, 248, 242), (190, 30, 35)


def reg(name, x, y, w, h):
    REG[name] = [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S, w, h]      # u0 v0 u1 v1 (v uppåt)
    return x, y, w, h


def ordbild(box, mx):
    """CIPCA: påhittad kedja, en blandning av två. Egen ordbild med vanligt typsnitt, inga riktiga logotyper."""
    x0, y0, x1, y1 = box
    n, g = 5, (x1 - x0) * .012
    w = (x1 - x0 - 4 * g) / n
    for i, t in enumerate("CIPCA"):
        a = x0 + i * (w + g)
        d.rounded_rectangle((a, y0, a + w, y1), radius=(y1 - y0) * .16, fill=GREEN if i % 2 == 0 else RED)
        fit(d, (a + w * .1, y0 + (y1 - y0) * .1, a + w * .9, y1 - (y1 - y0) * .1), t, WHITE, mx=mx)


x, y, w, h = reg("huvud", 0, 0, 2048, 420)
d.rectangle((x, y, x + w, y + h), fill=WHITE)
d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=GREEN, width=12)
d.ellipse((50, 40, 390, 380), fill=GREEN); moose(d, 220, 215, 150, WHITE)
ordbild((440, 40, 1990, 285), 300)
fit(d, (440, 305, 1990, 385), "LIVS  ·  POST  ·  OMBUD", GREEN, mx=90)

x, y, w, h = reg("gavel", 0, 420, 900, 450)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=WHITE); d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=GREEN, width=10)
ordbild((50, 480, 850, 660), 200)
d.ellipse((50, 685, 210, 845), fill=GREEN); moose(d, 130, 768, 70, WHITE)
fit(d, (240, 700, 850, 830), "ÖPPET ALLA DAGAR", RED, mx=110)

x, y, w, h = reg("oppet", 900, 420, 380, 540)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=WHITE); d.rectangle((x, y, x + w - 1, y + 110), fill=GREEN)
fit(d, (x + 20, y + 15, x + w - 20, y + 95), "ÖPPETTIDER", WHITE, mx=60)
for i, (a, b) in enumerate((("Mån–fre", "9–19"), ("Lördag", "9–16"), ("Söndag", "11–16"), ("Helgdag", "stängt"))):
    d.text((x + 24, y + 145 + i * 72), a, font=font(40), fill=(30, 30, 30))
    tw = d.textlength(b, font=font(40)); d.text((x + w - 24 - tw, y + 145 + i * 72), b, font=font(40), fill=(30, 30, 30))
fit(d, (x + 20, y + 450, x + w - 20, y + 520), "Välkommen in!", GREEN, mx=50)

x, y, w, h = reg("extrapris", 1280, 420, 380, 540)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=YEL); d.rectangle((x, y, x + w - 1, y + 130), fill=RED)
fit(d, (x + 20, y + 20, x + w - 20, y + 115), "EXTRAPRIS", WHITE, mx=80)
fit(d, (x + 20, y + 150, x + w - 20, y + 240), "BRYGGKAFFE 500 g", (30, 30, 30), mx=60)
fit(d, (x + 20, y + 250, x + w - 20, y + 440), "19:90", RED, mx=200)
fit(d, (x + 20, y + 460, x + w - 20, y + 525), "Max 2 köp/hushåll", (30, 30, 30), mx=40)

x, y, w, h = reg("falukorv", 1660, 420, 388, 540)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=WHITE); d.rectangle((x, y, x + w - 1, y + 130), fill=RED)
fit(d, (x + 20, y + 20, x + w - 20, y + 115), "VECKANS KAP", WHITE, mx=80)
d.arc((x + 90, y + 160, x + 300, y + 330), 0, 360, fill=(190, 60, 40), width=38)
fit(d, (x + 20, y + 340, x + w - 20, y + 400), "FALUKORV", (30, 30, 30), mx=60)
fit(d, (x + 20, y + 405, x + w - 20, y + 525), "25:-/ring", RED, mx=110)

HANG = ["MEJERI", "BRÖD & KAFFEBRÖD", "FRUKT & GRÖNT", "KONSERVER", "SKAFFERI", "HUSHÅLL", "FRYST", "KASSA 1", "KASSA 2", "PERSONAL", "UTGÅNG", "KIOSK & DRICKA"]
for i, t in enumerate(HANG):
    x, y, w, h = reg("h:" + t, (i % 4) * 512, 960 + (i // 4) * 160, 512, 160)
    bg = RED if t in ("KASSA 1", "MEJERI", "KONSERVER", "FRYST", "KIOSK & DRICKA") else GREEN
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=bg); d.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), outline=WHITE, width=5)
    fit(d, (x + 26, y + 26, x + w - 26, y + h - 26), t, WHITE, mx=90)

x, y, w, h = reg("etikett", 0, 1440, 2048, 64)        # hyllkantens prislappar
d.rectangle((x, y, x + w - 1, y + h - 1), fill=(225, 225, 220))
for i in range(12):
    q = i * 170 + 25
    d.rectangle((q, y + 8, q + 110, y + 56), fill=YEL if i % 4 == 1 else WHITE, outline=(120, 120, 120))
    d.text((q + 12, y + 14), f"{R.randint(5, 49)}:{R.choice(['90', '50', '00'])}", font=font(34), fill=(20, 20, 20))

x, y, w, h = reg("anslag", 0, 1504, 760, 544)         # anslagstavla
d.rectangle((x, y, x + w - 1, y + h - 1), fill=(120, 85, 50)); d.rectangle((x + 14, y + 14, x + w - 15, y + h - 15), fill=(186, 146, 96))
for i, t in enumerate(["LOPPIS\nLÖRDAG", "KATT\nBORTSPRUNGEN", "VED SÄLJES", "BINGO\nBYGDEGÅRDEN", "BARNVAKT\nSÖKES", "TRAKTOR\nKÖPES", "ÄLGJAKT\nMÖTE 14/9", "SYJUNTA\nTORSDAGAR"]):
    px, py = 34 + (i % 4) * 176 + R.randint(-6, 6), 1534 + (i // 4) * 250 + R.randint(-6, 10)
    d.rectangle((px, py, px + 155, py + 215), fill=R.choice([(250, 250, 240), (250, 240, 170), (210, 230, 250), (250, 215, 215)]))
    fit(d, (px + 8, py + 12, px + 147, py + 90), t, (30, 30, 40), mx=40)
    for k in range(5):
        d.line((px + 14, py + 110 + k * 18, px + R.randint(90, 142), py + 110 + k * 18), fill=(110, 110, 110), width=3)
    d.ellipse((px + 72, py + 2, px + 84, py + 14), fill=RED)

x, y, w, h = reg("ombud", 760, 1504, 520, 272)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=(30, 70, 130)); d.rectangle((x + 8, y + 8, x + w - 9, y + h - 9), outline=WHITE, width=6)
fit(d, (x + 30, y + 30, x + w - 30, y + 150), "PAKETOMBUD", WHITE, mx=120); fit(d, (x + 30, y + 165, x + w - 30, y + 240), "Spel · Tidningar · Frimärken", YEL, mx=60)
x, y, w, h = reg("dorr", 760, 1776, 520, 272)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=WHITE); fit(d, (x + 20, y + 20, x + w - 20, y + h - 20), "VARUINTAG\nParkering förbjuden", RED, mx=90)
x, y, w, h = reg("skarm", 1280, 1504, 260, 200)        # kassaskärm
d.rectangle((x, y, x + w - 1, y + h - 1), fill=(20, 40, 35)); fit(d, (x + 20, y + 20, x + w - 20, y + h - 20), "SUMMA\n127:50", (120, 240, 150), mx=70)
x, y, w, h = reg("tangent", 1280, 1704, 260, 344)
d.rectangle((x, y, x + w - 1, y + h - 1), fill=(60, 60, 62))
for i in range(24):
    a, b = x + 16 + (i % 4) * 58, y + 16 + (i // 4) * 54
    d.rectangle((a, b, a + 46, b + 40), fill=RED if i == 23 else (215, 215, 205))
x, y, w, h = reg("cigg", 1540, 1504, 508, 544)         # hyllan bakom kassan: påhittade paket
d.rectangle((x, y, x + w - 1, y + h - 1), fill=(35, 35, 38))
for r in range(6):
    for c in range(9):
        a, b = x + 14 + c * 54, y + 12 + r * 88
        col = PAL[R.randrange(len(PAL))]
        d.rectangle((a, b, a + 46, b + 72), fill=col); d.rectangle((a + 4, b + 40, a + 42, b + 58), fill=WHITE)
    d.rectangle((x, y + 12 + r * 88 + 72, x + w - 1, y + 12 + r * 88 + 80), fill=(150, 150, 150))
save(sk, "SO_Butik_Skylt", 130)
(HERE / "atlas.json").write_text(json.dumps(REG, indent=1), encoding="utf-8")
print("OK", len(REG))
