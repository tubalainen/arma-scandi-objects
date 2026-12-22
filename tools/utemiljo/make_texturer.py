r"""Texturer för utemiljön: grafikatlas (hållplats, återvinning, lekplats, dass) och svenska flaggan/vimpeln till vanillas flaggduk.

    python tools\utemiljo\make_texturer.py   -> .tmp\utemiljo\in\Data\*.tif + tools\utemiljo\grafik.json
Alla namn är påhittade; telefonnummer ur fiktionsserien 0980-319 2xx. Foton: ..\smaobjekt\kalla\*_nb3.png.
"""
import json, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
KALLA = HERE.parent / "smaobjekt/kalla"
OUT = HERE.parents[1] / ".tmp/utemiljo/in/Data"          # läggs in i modden först i den egna Workbench-turen
OUT.mkdir(parents=True, exist_ok=True)
S = 2048
VIT, MORK, BLA, GUL, ROD, GRON = (246, 246, 242), (26, 28, 32), (0, 84, 160), (250, 200, 30), (190, 30, 32), (24, 110, 62)
BL, BA, AB, AR, GI, SE = "ariblk.ttf", "bahnschrift.ttf", "arialbd.ttf", "arial.ttf", "georgiai.ttf", "segoepr.ttf"
random.seed(7)
rng = np.random.default_rng(7)
R, cur = {}, [0, 0, 0]
atlas = Image.new("RGB", (S, S), (128, 128, 128))


def F(n, s):
    return ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)


def fit(d, box, text, font=AB, fill=MORK, align="c", maxs=400):
    x0, y0, x1, y1 = box
    s = maxs
    while True:
        b = d.textbbox((0, 0), text, font=F(font, s))
        if s <= 8 or (b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0):
            break
        s -= 2
    w, h = b[2] - b[0], b[3] - b[1]
    x = x0 if align == "l" else x1 - w if align == "r" else x0 + (x1 - x0 - w) / 2
    d.text((x - b[0], y0 + (y1 - y0 - h) / 2 - b[1]), text, font=F(font, s), fill=fill)


def slot(name, w, h, bg=VIT):
    if cur[0] + w > S:
        cur[0], cur[1], cur[2] = 0, cur[1] + cur[2] + 6, 0
    x, y = cur[0], cur[1]
    assert y + h <= S, name
    cur[0] += w + 6
    cur[2] = max(cur[2], h)
    R[name] = [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]
    im = Image.new("RGB", (w * 2, h * 2), bg)
    return im, ImageDraw.Draw(im), (x, y, w, h)


def done(im, b):
    atlas.paste(im.resize(b[2:], Image.LANCZOS), b[:2])


def ark(fil, n):
    s = Image.open(KALLA / fil).convert("RGB")
    q = s.width / n
    return [s.crop([int(v) for v in (i % n * q + q * .06, i // n * q + q * .06, i % n * q + q * .94, i // n * q + q * .94)]) for i in range(n * n)]


FOTO = ark("lappar_nb3.png", 3) + ark("lappar2_nb3.png", 2)


def foto(im, i, box):
    x0, y0, x1, y1 = map(int, box)
    f, w, h = FOTO[i], x1 - x0, y1 - y0
    k = max(w / f.width, h / f.height)
    f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1), Image.LANCZOS)
    im.paste(f.crop(((f.width - w) // 2, (f.height - h) // 2, (f.width - w) // 2 + w, (f.height - h) // 2 + h)), (x0, y0))


def buss(d, x, y, w, h, c):
    """Buss från sidan."""
    d.rounded_rectangle([x, y, x + w, y + h * .82], h * .12, fill=c)
    for i in range(5):
        d.rounded_rectangle([x + w * (.05 + i * .185), y + h * .13, x + w * (.20 + i * .185), y + h * .42], 6, fill=VIT)
    for q in (.22, .78):
        d.ellipse([x + w * q - h * .17, y + h * .66, x + w * q + h * .17, y + h], fill=c, outline=VIT, width=6)


# ---------------------------------------------------------------- buss
im, d, b = slot("hallplats", 380, 500, BLA)
W, H = im.size
d.rounded_rectangle([14, 14, W - 14, H - 14], 40, outline=VIT, width=12)
d.rectangle([90, 110, W - 90, 640], fill=VIT)
buss(d, 130, 230, W - 260, 300, MORK)
fit(d, (60, 700, W - 60, 800), "NÄSBUSS", BL, VIT)
fit(d, (60, 830, W - 60, 930), "22   41   70", AB, GUL)
done(im, b)
im, d, b = slot("hpl_namn", 560, 90, BLA)
fit(d, (40, 30, 1080, 150), "Näsbro skola", AB, VIT)
done(im, b)
im, d, b = slot("tidtabell", 420, 590)
W, H = im.size
d.rectangle([0, 0, W, 130], fill=BLA)
fit(d, (30, 20, W - 30, 110), "TIDTABELL  LINJE 22", BL, VIT)
fit(d, (30, 145, W - 30, 200), "Näsbro centrum – Älgsjö station", AB)
for i, (h, m) in enumerate((("05", "42"), ("06", "12  42"), ("07", "02  22  42"), ("08", "12  42"), ("09", "42"), ("10", "42"), ("11", "42"), ("12", "42"), ("13", "42"), ("14", "12  42"), ("15", "02  22  42"),
                            ("16", "02  22  42"), ("17", "12  42"), ("18", "42"), ("20", "12"), ("22", "12"))):
    y = 230 + i * 50
    if i % 2:
        d.rectangle([20, y, W - 20, y + 50], fill=(222, 232, 242))
    fit(d, (40, y + 8, 110, y + 42), h, AB, BLA, "l")
    fit(d, (150, y + 8, 440, y + 42), m, AR, MORK, "l")
    if i in (2, 3, 4, 9, 11, 13):
        fit(d, (500, y + 8, W - 40, y + 42), m.split()[0], AR, MORK, "l")
fit(d, (30, H - 90, W - 30, H - 30), "Trafikupplysning 0980-319 240", AR)
done(im, b)
im, d, b = slot("reklam", 440, 660, (30, 60, 90))
W, H = im.size
foto(im, 3, (0, 0, W, 880))
fit(d, (60, 60, W - 60, 220), "Kom till Näsbro!", GI, VIT)
fit(d, (60, 910, W - 60, 1010), "SOMMAREN ÄR HÄR", BL, GUL)
fit(d, (40, 1040, W - 40, 1110), "Bad  Bryggdans  Hembygdsgård  Våfflor", AR, VIT)
fit(d, (60, 1160, W - 60, 1270), "Näsbro kommun", GI, VIT)
done(im, b)
# ---------------------------------------------------------------- återvinning
for n, c, rub, und in (("papper", (30, 110, 180), "PAPPERSFÖRPACKNINGAR", "Kartonger, mjölkpaket, wellpapp"), ("plast", (236, 120, 30), "PLASTFÖRPACKNINGAR", "Flaskor, burkar, påsar, folie"),
                       ("metall", (110, 116, 122), "METALLFÖRPACKNINGAR", "Konservburkar, tuber, kapsyler"), ("tidning", (24, 110, 62), "TIDNINGAR", "Tidningar, reklam, kataloger"),
                       ("fglas", (40, 90, 50), "FÄRGAT GLAS", "Flaskor och burkar av färgat glas"), ("oglas", (120, 170, 190), "OFÄRGAT GLAS", "Flaskor och burkar av klart glas")):
    im, d, b = slot("av_" + n, 440, 270)
    W, H = im.size
    d.rectangle([0, 0, W, 170], fill=c)
    fit(d, (30, 34, W - 30, 136), rub, BL, VIT)
    fit(d, (30, 200, W - 30, 256), und, AR)
    cx, cy, k = W * .24, 400, 1.0
    if "glas" in n:
        d.polygon([(cx - 40, 500), (cx - 40, 390), (cx - 16, 350), (cx - 16, 300), (cx + 16, 300), (cx + 16, 350), (cx + 40, 390), (cx + 40, 500)], fill=c)
        d.rounded_rectangle([cx + 80, 380, cx + 170, 500], 12, fill=c)
    elif n == "papper":
        d.polygon([(cx - 60, 500), (cx - 60, 360), (cx, 300), (cx + 60, 360), (cx + 60, 500)], fill=c)
        d.rectangle([cx + 90, 400, cx + 210, 500], fill=c)
    elif n == "metall":
        for q in (0, 130):
            d.rounded_rectangle([cx - 50 + q, 330, cx + 50 + q, 500], 14, fill=c)
            d.ellipse([cx - 50 + q, 316, cx + 50 + q, 350], fill=(170, 176, 182))
    elif n == "plast":
        d.rounded_rectangle([cx - 46, 350, cx + 46, 500], 20, fill=c)
        d.rectangle([cx - 18, 310, cx + 18, 352], fill=c)
        d.rounded_rectangle([cx + 80, 400, cx + 200, 500], 30, fill=c)
    else:
        for q in range(4):
            d.rectangle([cx - 90 + q * 8, 470 - q * 40, cx + 130 + q * 8, 500 - q * 40], fill=c)
    for i, t in enumerate(("Töm och skölj ur.", "Lägg inget bredvid behållaren.", "Full? Ring 0980-319 250")):
        fit(d, (W * .52, 320 + i * 66, W - 30, 364 + i * 66), t, AR, MORK, "l", 38)
    done(im, b)
im, d, b = slot("av_tavla", 640, 460, (20, 92, 56))
W, H = im.size
fit(d, (50, 40, W - 50, 180), "ÅTERVINNINGSSTATION", BL, VIT)
d.rectangle([40, 210, W - 40, H - 40], fill=VIT)
for i, t in enumerate(("Här lämnar hushållen förpackningar och tidningar.", "Grovsopor och farligt avfall lämnas på", "Näsbro återvinningscentral, Industrivägen 4.", "Det är förbjudet att lämna skräp på marken.",
                       "Städas måndag och torsdag.", "Telefon 0980-319 250")):
    fit(d, (80, 250 + i * 98, W - 80, 312 + i * 98), t, AB if i in (3, 5) else AR, ROD if i == 3 else MORK, "l", 50)
done(im, b)
# ---------------------------------------------------------------- lekplats
im, d, b = slot("lek_skylt", 440, 560, (20, 104, 170))
W, H = im.size
fit(d, (40, 40, W - 40, 170), "LEKPLATS", BL, GUL)
d.ellipse([W * .18, 230, W * .18 + 90, 320], fill=VIT)
d.line([(W * .18 + 45, 320), (W * .18 + 60, 470), (W * .18 + 10, 590)], fill=VIT, width=34, joint="curve")
d.line([(W * .18 + 55, 360), (W * .18 + 170, 300)], fill=VIT, width=28)
d.line([(W * .18 + 60, 470), (W * .18 + 160, 560)], fill=VIT, width=34)
d.ellipse([W * .66, 500, W * .66 + 120, 620], fill=GUL)
d.rectangle([30, 670, W - 30, H - 30], fill=VIT)
for i, t in enumerate(("Lekplatsen sköts av Näsbro kommun.", "Barn leker i vuxnas sällskap.", "Hundar är inte tillåtna.", "Fel eller skada? Ring 0980-319 260", "Nödsituation: ring 112")):
    fit(d, (56, 700 + i * 74, W - 56, 746 + i * 74), t, AB if i > 2 else AR, MORK, "l", 44)
done(im, b)
# ---------------------------------------------------------------- dass
im, d, b = slot("dass_regler", 330, 470, (238, 228, 200))
W, H = im.size
d.rectangle([14, 14, W - 14, H - 14], outline=(120, 80, 40), width=8)
fit(d, (50, 50, W - 50, 140), "Dassregler", GI, (120, 40, 30))
for i, t in enumerate(("Sitt en stund.", "Strö en skopa bark", "efter varje besök.", "Lägg på locket.", "Haspa dörren", "när du går.", "Hälsa getingarna.")):
    fit(d, (50, 180 + i * 96, W - 50, 240 + i * 96), t, SE, (60, 50, 40), "c", 56)
done(im, b)
im, d, b = slot("dass_almanacka", 300, 430, VIT)
W, H = im.size
foto(im, 0, (0, 0, W, 430))
fit(d, (30, 446, W - 30, 516), "JULI 2004", AB, ROD)
for i in range(31):
    x, y = (i + 3) % 7, (i + 3) // 7
    fit(d, (24 + x * 80, 540 + y * 60, 84 + x * 80, 584 + y * 60), str(i + 1), AR, ROD if x == 6 else MORK, "c", 40)
done(im, b)
for i, (n, f, c) in enumerate((("BYBLADET", 5, ROD), ("Stugliv", 0, GRON), ("Fisketid", 3, BLA))):
    im, d, b = slot(f"tidning{i}", 210, 290, VIT)
    W, H = im.size
    foto(im, f, (0, 120, W, H))
    d.rectangle([0, 0, W, 120], fill=c)
    fit(d, (20, 16, W - 20, 104), n, BL if i == 0 else GI, VIT)
    done(im, b)
im, d, b = slot("vit", 60, 60)
done(im, b)
a = np.asarray(atlas).astype(float) * (1 + rng.normal(0, .012, (S, S, 1)))
rgba = Image.fromarray(a.clip(0, 255).astype("uint8")).convert("RGBA")
rgba.putalpha(Image.new("L", (S, S), 150))
rgba.save(OUT / "SO_Utemiljo_Grafik_BCR.tif", compression=None)
atlas.save(HERE / "grafik_kontroll.png")
(HERE / "grafik.json").write_text(json.dumps(R, indent=1), encoding="utf-8")

# ---------------------------------------------------------------- flaggor på vanillas duk Flag_1_2 (1 x 2 m): duken ligger i u 0-1, y .047-.5605, remsan överst är band/lina
N, Y0, Y1 = 1024, 48, 574
HOJD = Y1 - Y0
BLA_F, GUL_F = (0, 82, 147), (254, 203, 0)


def duk(namn, rita):
    im, m = Image.new("RGB", (N, N), (148, 148, 148)), Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).rectangle([0, 0, N, Y0 - 1], fill=255)
    rita(ImageDraw.Draw(im), ImageDraw.Draw(m))
    v = 1 + rng.normal(0, .035, (N, N, 1))
    v += (np.sin(np.arange(N) * np.pi)[None, :, None] + np.sin(np.arange(N) * np.pi / 2)[:, None, None]) * .03
    c = Image.fromarray((np.asarray(im) * v * .86).clip(0, 255).astype("uint8")).convert("RGBA")
    c.putalpha(Image.new("L", (N, N), 215))
    c.save(OUT / f"SO_Utemiljo_{namn}_BCR.tif", compression=None)
    m = Image.fromarray(np.roll(np.asarray(m), round(.109 * N), axis=1))        # masken läses med materialets GlobalMapsUVTransform OffsetU 0.109
    m.convert("RGB").save(OUT / f"SO_Utemiljo_{namn}_A.tif", compression=None)


def flagga(d, m):
    L = HOJD * 1.6                                                      # 5:8, korset 5:2:9 och 4:2:4
    d.rectangle([0, Y0, N, Y1], fill=BLA_F)
    d.rectangle([L * 5 / 16, Y0, L * 7 / 16, Y1], fill=GUL_F)
    d.rectangle([0, Y0 + HOJD * .4, N, Y0 + HOJD * .6], fill=GUL_F)
    m.rectangle([0, Y0, L, Y1], fill=255)


def vimpel(d, m):
    h, y = HOJD * .24, Y0 + HOJD * .5                                    # lång spets: blå över gul
    d.rectangle([0, Y0, N, y], fill=BLA_F)
    d.rectangle([0, y, N, Y1], fill=GUL_F)
    m.rectangle([0, 0, N, N], fill=0)
    m.polygon([(0, y - h / 2), (N - 6, y - 3), (N - 6, y + 3), (0, y + h / 2)], fill=255)


duk("Flagga", flagga)
duk("Vimpel", vimpel)
print("TEXTURER OK, atlas fylld till", cur[1] + cur[2])
