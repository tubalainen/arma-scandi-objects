r"""Grafikatlas för korvkioskens inredning: menytavla, etiketter, displayer, knappsatser, lappar. Alla märken är påhittade.
    python tools\kioskinrede\grafik.py [mapp]   -> SO_Smaobjekt_InredGrafik_BCR.tif + grafik.json (här)
Alfa = strävhet."""
import json, random, sys
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".tmp/kioskinrede/ut"
OUT.mkdir(parents=True, exist_ok=True)
S = 4096
random.seed(7)
ROD, MROD, GUL, VIT, MORK, BLA, GRON = (176, 26, 28), (110, 14, 18), (244, 186, 34), (240, 236, 224), (24, 25, 28), (24, 66, 130), (28, 96, 52)
BL, BA, BB, KO, HA, HB = "ariblk.ttf", "bahnschrift.ttf", "arialbd.ttf", "consolab.ttf", "segoepr.ttf", "segoeprb.ttf"
atlas, rough = Image.new("RGB", (S, S), (90, 90, 90)), Image.new("L", (S, S), 130)
R, cur = {}, [0, 0, 0]
KS, MO = ROOT / "tools/smaobjekt/kalla", ROOT / "tools/butik/motiv"


def F(n, s):
    return ImageFont.truetype(f"C:/Windows/Fonts/{n}", max(6, int(s)))


def fit(d, box, text, font=BL, fill=VIT, align="c", maxs=400):
    x0, y0, x1, y1 = box
    s = maxs
    while True:
        b = d.textbbox((0, 0), text, font=F(font, s))
        if s <= 8 or (b[2] - b[0] <= x1 - x0 and b[3] - b[1] <= y1 - y0):
            break
        s -= max(1, s // 40)
    w, h = b[2] - b[0], b[3] - b[1]
    x = x0 if align == "l" else x1 - w if align == "r" else x0 + (x1 - x0 - w) / 2
    d.text((x - b[0], y0 + (y1 - y0 - h) / 2 - b[1]), text, font=F(font, s), fill=fill)


def ruta(namn, w, h, rita, bg=VIT, ro=120, smuts=.5):
    """Hyllpackning. rita(im, d, W, H) ritar i dubbel storlek; smuts = fläckar och ojämn ton."""
    if cur[0] + w > S:
        cur[0], cur[1], cur[2] = 0, cur[1] + cur[2] + 8, 0
    x, y = cur[0], cur[1]
    assert y + h <= S, namn
    cur[0] += w + 8
    cur[2] = max(cur[2], h)
    im = Image.new("RGB", (w * 2, h * 2), bg)
    rita(im, ImageDraw.Draw(im), w * 2, h * 2)
    im = im.resize((w, h), Image.LANCZOS)
    if smuts:
        g = np.random.default_rng(len(R)).random((max(2, h // 40 + 2), max(2, w // 40 + 2)))
        n = np.asarray(Image.fromarray((g * 255).astype("uint8")).resize((w, h), Image.BICUBIC), float) / 255
        f = (1 - .22 * smuts * np.clip(n * 1.5 - .4, 0, 1))[..., None] * (1 - smuts * np.array([.0, .03, .10]) * n[..., None])
        im = Image.fromarray((np.asarray(im, float) * f).clip(0, 255).astype("uint8"))
    atlas.paste(im, (x, y))
    rough.paste(ro, (x, y, x + w, y + h))
    R[namn] = [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]


mat = Image.open(KS / "meny_nb3.png").convert("RGB")
q = mat.width // 2
FOTO = [mat.crop((i % 2 * q + 40, i // 2 * q + 40, i % 2 * q + q - 40, i // 2 * q + q - 40)) for i in range(4)]


def bild(im, f, box):
    """Fyll rutan med bilden, beskuren mitt."""
    f = Image.open(f).convert("RGB") if not isinstance(f, Image.Image) else f
    w, h = box[2] - box[0], box[3] - box[1]
    k = max(w / f.width, h / f.height)
    f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1), Image.LANCZOS)
    a, b = (f.width - w) // 2, (f.height - h) // 2
    im.paste(f.crop((a, b, a + w, b + h)), (box[0], box[1]))


# ---- menytavla: tre fält med lösa plastbokstäver
MENY = [("KOKT KORV MED BRÖD", "12:-"), ("GRILLAD KORV MED BRÖD", "15:-"), ("MED MOS", "25:-"), ("MOSBRICKA 2 GRILLADE", "39:-"), ("TUNNBRÖDSRULLE", "38:-"), ("HALV SPECIAL", "22:-"), ("HEL SPECIAL", "32:-"),
        ("HAMBURGARE 90 G", "25:-"), ("OSTBURGARE", "29:-"), ("MEAL MED POMMES", "49:-"), ("KÖTTBULLAR MED MOS", "42:-"), ("POMMES FRITES", "18:-"), ("RÄKSALLAD", "8:-"), ("ROSTAD LÖK, GURKA", "0:-"),
        ("LÄSK 33 CL", "12:-"), ("LÄSK 50 CL", "17:-"), ("KAFFE", "10:-"), ("VARM CHOKLAD", "12:-"), ("GLASS FRÅN", "8:-")]


def meny(im, d, W, H):
    d.rectangle([0, 0, W, 190], fill=ROD)
    fit(d, (40, 26, W * .62, 164), "GLADKORVEN", BL, GUL)
    fit(d, (W * .65, 60, W - 40, 150), "VARMT & GOTT SEDAN 1974", BA)
    for i, f in enumerate((0, 2, 3)):
        x = 30 + i * (W - 60) // 3
        bild(im, FOTO[f], (x + 10, 215, x + (W - 60) // 3 - 10, 560))
    for i, (n, p) in enumerate(MENY):
        k, r = (0, i) if i < 7 else (1, i - 7) if i < 14 else (2, i - 14)
        w = (W - 60) // 3
        x, y = 30 + k * w, 600 + r * 78
        d.line([x + 14, y + 70, x + w - 14, y + 70], fill=(52, 53, 58), width=4)
        j = random.randint(-2, 2)
        fit(d, (x + 18, y + 12 + j, x + w - 150, y + 60 + j), n, BA, VIT, "l", 46)
        fit(d, (x + w - 140, y + 12, x + w - 20, y + 60), p, BL, GUL, "r", 42)
    d.rectangle([(W - 60) // 3 * 2 + 50, 1010, W - 50, H - 30], outline=GUL, width=6)
    fit(d, ((W - 60) // 3 * 2 + 70, 1020, W - 70, H - 40), "FRÅGA OM ALLERGIER", BA, GUL)


ruta("meny", 1200, 580, meny, MORK, 90, .4)


# ---- drycker: etikett runt flaska/burk (två fram- och baksidor)
def dryck(namn, bg, fg, rand, under):
    def rita(im, d, W, H):
        for y in range(H):
            t = y / H
            d.line([0, y, W, y], fill=tuple(int(c * (1.12 - .3 * t)) if c * 1.12 < 255 else c for c in bg))
        for k in range(2):
            x = k * W // 2
            d.polygon([(x, H * .72), (x + W // 2, H * .56), (x + W // 2, H * .70), (x, H * .86)], fill=rand)
            fit(d, (x + 24, H * .16, x + W // 2 - 24, H * .56), namn, "BRITANIC.TTF", fg)
            fit(d, (x + 60, H * .87, x + W // 2 - 60, H * .97), under, BA, fg)
    return rita


DR = [("Colina", (172, 20, 24), VIT, GUL, "COLADRYCK 50 CL"), ("Apelso", (232, 116, 18), VIT, (250, 206, 60), "APELSINLÄSK"), ("Päronia", (120, 158, 40), VIT, (230, 226, 120), "PÄRONLÄSK"),
      ("Sockerfri", (188, 192, 198), (150, 20, 26), (40, 42, 48), "COLADRYCK LIGHT"), ("Källan", (32, 92, 168), VIT, (150, 206, 240), "NATURLIGT KOLSYRAT VATTEN"), ("Hallonbus", (150, 24, 84), VIT, (244, 170, 200), "HALLONLÄSK")]
for i, a in enumerate(DR):
    ruta(f"dryck{i}", 420, 150, dryck(*a), a[1], 75, .15)


def huvud(im, d, W, H):
    bild(im, MO / "pant.png", (0, 0, W, H))
    fit(d, (W * .36, 30, W - 40, H - 30), "ISKALL LÄSK", BL)


ruta("kylhuvud", 640, 170, huvud, BLA, 70, .1)


# ---- etiketter
def etik(rad1, rad2, bg, fg, motiv=None):
    def rita(im, d, W, H):
        d.rectangle([0, 0, W, H], fill=bg)
        d.rectangle([12, 12, W - 12, H - 12], outline=fg, width=6)
        if motiv is not None:
            bild(im, motiv, (int(W * .08), int(H * .42), int(W * .92), int(H * .80)))
        fit(d, (40, H * .10, W - 40, H * (.40 if motiv is not None else .60)), rad1, BL, fg)
        fit(d, (40, H * .82 if motiv is not None else H * .66, W - 40, H * .95 if motiv is not None else H * .86), rad2, BA, fg)
    return rita


ruta("senap", 220, 260, etik("SENAP", "SVENSK STARK 5 KG", (236, 178, 30), (96, 20, 14)), ro=95)
ruta("ketchup", 220, 260, etik("KETCHUP", "TOMATKETCHUP 5 KG", (164, 20, 18), VIT), ro=95)
ruta("gurka", 300, 200, etik("BOSTONGURKA", "10 KG", (54, 110, 44), VIT), ro=110)
ruta("lok", 300, 200, etik("ROSTAD LÖK", "2,5 KG  KROSSFRI", (206, 152, 60), (70, 30, 10)), ro=110)
ruta("mos", 300, 300, etik("POTATISMOS", "PULVER 5 KG", (240, 214, 120), (150, 22, 20)), ro=140)
ruta("frityr", 300, 300, etik("FRITYROLJA", "10 LITER", (232, 190, 60), (30, 70, 40)), ro=100)
ruta("korvkartong", 380, 260, etik("GRILLKORV", "60 ST  FRYSVARA -18°", (196, 160, 112), (120, 20, 18), FOTO[0]), ro=190)
ruta("brodpase", 300, 220, etik("KORVBRÖD", "30 PACK  BAGARNS", (236, 214, 170), (150, 40, 20)), ro=90)
ruta("diskmedel", 130, 170, etik("DISK", "CITRON", (60, 150, 70), VIT), ro=80, smuts=.2)
ruta("sprit", 130, 170, etik("YTSPRIT", "45 %", (70, 130, 190), VIT), ro=80, smuts=.2)
ruta("kaffe", 240, 240, etik("KAFFE", "MELLANROST 500 G", (72, 34, 20), GUL, MO / "kaffe.png"), ro=110)


# ---- godis och snacks: framsidor
def godis(namn, bg, fg, st):
    def rita(im, d, W, H):
        for i in range(0, W, 26):
            d.line([i, 0, i, 14], fill=(210, 210, 214), width=8); d.line([i, H - 14, i, H], fill=(210, 210, 214), width=8)
        d.polygon([(0, H * .75), (W, H * .45), (W, H * .75), (0, H)], fill=st)
        fit(d, (24, H * .18, W - 24, H * .70), namn, BL, fg)
    return rita


for i, a in enumerate([("NÖTTO", (170, 30, 24), GUL, (110, 14, 14)), ("KEXMAN", (24, 70, 150), VIT, (210, 40, 40)), ("LAKRO", (20, 20, 24), (240, 240, 240), (200, 30, 90)), ("KOLA", (222, 160, 40), (90, 30, 10), (240, 210, 130)),
                       ("MINTY", (30, 140, 100), VIT, (180, 230, 210)), ("JORDY", (214, 60, 110), VIT, (250, 190, 210))]):
    ruta(f"godis{i}", 260, 90, godis(*a), a[1], 70, .1)
ruta("chips", 260, 340, etik("KNAPER", "SALTADE CHIPS 200 G", (188, 30, 28), GUL, FOTO[3]), ro=70, smuts=.1)
ruta("chips2", 260, 340, etik("KNAPER", "GRILLCHIPS 200 G", (36, 82, 46), GUL, FOTO[2]), ro=70, smuts=.1)


# ---- paneler
def knapp(d, x, y, w, h, t, bg, fg, f=BB, r=8):
    d.rounded_rectangle([x, y, x + w, y + h], r, fill=bg)
    if t:
        fit(d, (x + w * .1, y + h * .2, x + w * .9, y + h * .8), t, f, fg)


def mikropanel(im, d, W, H):
    d.rounded_rectangle([20, 24, W - 20, H * .17], 10, fill=(8, 16, 14))
    fit(d, (40, 44, W - 40, H * .15), "12:07", KO, (90, 240, 190))
    for i, t in enumerate(("KORV", "BRÖD", "RULLE", "TINA", "MOS", "KAFFE")):
        knapp(d, 20 + i % 2 * (W - 30) // 2, H * .20 + i // 2 * H * .075, (W - 60) // 2, H * .06, t, (84, 88, 92), VIT)
    for i, t in enumerate("123456789"):
        knapp(d, 20 + i % 3 * (W - 30) // 3, H * .45 + i // 3 * H * .085, (W - 72) // 3, H * .068, t, (120, 124, 128), (20, 20, 22))
    knapp(d, 20 + (W - 30) // 3, H * .705, (W - 72) // 3, H * .068, "0", (120, 124, 128), (20, 20, 22))
    knapp(d, 20, H * .80, (W - 60) // 2, H * .075, "STOPP", (150, 30, 28), VIT)
    knapp(d, 20 + (W - 30) // 2, H * .80, (W - 60) // 2, H * .075, "START", (40, 120, 60), VIT)
    fit(d, (30, H * .90, W - 30, H * .97), "NORDVÅG 1400 W", BA, (190, 192, 196))


ruta("mikropanel", 230, 560, mikropanel, (42, 44, 47), 110, .5)


def kassadisplay(im, d, W, H):
    fit(d, (30, 20, W - 30, H * .30), "KASSA 1      10:42", KO, (20, 40, 26), "l")
    fit(d, (30, H * .32, W - 30, H * .50), "2 GRILL M BRÖD   30,00", KO, (20, 40, 26), "l")
    fit(d, (30, H * .50, W - 30, H * .66), "1 LÄSK 33       12,00", KO, (20, 40, 26), "l")
    fit(d, (30, H * .70, W - 30, H * .96), "ATT BETALA  42,00", KO, (10, 24, 14), "l")


ruta("lcd", 380, 170, kassadisplay, (142, 176, 120), 60, 0)
ruta("kunddisplay", 380, 90, lambda im, d, W, H: fit(d, (30, 24, W - 30, H - 24), "SUMMA    42,00", KO, (110, 255, 200)), (6, 18, 16), 60, 0)
ruta("korttext", 200, 150, lambda im, d, W, H: [fit(d, (20, 24, W - 20, H * .45), "VÄLKOMMEN", KO, (16, 30, 20)), fit(d, (20, H * .55, W - 20, H * .85), "DRA KORTET", KO, (16, 30, 20))], (150, 170, 130), 70, 0)
KN = ["KORV", "GRILL", "MOS", "RULLE", "HAMB", "OST", "POMM", "SALLAD", "LÄSK", "KAFFE", "GLASS", "GODIS"]
for i, t in enumerate(KN + list("7894561230") + ["00", ",", "C", "X", "SUBT", "KORT", "KONTANT"]):
    bg, fg = ((214, 206, 188), (30, 30, 32)) if i < 12 else ((226, 222, 212), (20, 20, 22)) if i < 24 else ((170, 40, 34), VIT) if t in "CX" else ((60, 110, 70), VIT) if t == "KONTANT" else ((70, 96, 140), VIT)
    ruta(f"kn_{t}", 64, 56, lambda im, d, W, H, t=t, fg=fg: fit(d, (12, 24, W - 12, H - 24), t, BB, fg, maxs=64), bg, 120, .5)


def skala(rubrik, tal, bg=(58, 60, 64), fg=(214, 212, 204)):
    """Vredskala: siffror runt en cirkel, vredet är modellerat."""
    def rita(im, d, W, H):
        import math
        for i, t in enumerate(tal):
            a = math.radians(-220 + 260 * i / (len(tal) - 1))
            x, y = W / 2 + math.cos(a) * W * .38, H * .56 + math.sin(a) * W * .38
            fit(d, (x - 30, y - 22, x + 30, y + 22), t, BB, fg)
        fit(d, (20, 6, W - 20, H * .13), rubrik, BB, fg)
    return rita


ruta("vred_temp", 150, 170, skala("TEMP °C", ["0", "60", "90", "120", "150", "180", "200"]), (58, 60, 64), 100, .6)
ruta("vred_effekt", 150, 170, skala("EFFEKT", ["0", "1", "2", "3", "4", "5", "6"]), (58, 60, 64), 100, .6)


# ---- lappar på väggen
def lapp(rubrik, rader, bg=VIT, fg=(26, 26, 30), rf=BL, tf=BA, bred=60):
    def rita(im, d, W, H):
        d.rectangle([0, 0, W, H], fill=bg)
        fit(d, (40, 36, W - 40, H * .20), rubrik, rf, fg)
        h = (H * .74) / len(rader)
        s = min(min(int(h * .62), 70), 70)
        for i, r in enumerate(rader):
            fit(d, (44, H * .23 + i * h, W - 44, H * .23 + (i + .8) * h), r, tf, fg, "l", s)
    return rita


ruta("tvatta", 300, 420, lapp("TVÄTTA HÄNDERNA!", ["Före arbetet", "Efter toalettbesök", "Efter pengar", "Efter rått kött", "", "Miljökontoret"], (210, 232, 240), (18, 56, 110)), ro=90)
ruta("schema", 420, 300, lambda im, d, W, H: ([d.line([40, 110 + i * 62, W - 40, 110 + i * 62], fill=(90, 90, 100), width=3) for i in range(8)], [d.line([40 + i * (W - 80) // 8, 110, 40 + i * (W - 80) // 8, 544], fill=(90, 90, 100), width=3) for i in range(9)],
     fit(d, (40, 20, W - 40, 96), "SCHEMA V. 27", HB, (30, 40, 90), "l"),
     [fit(d, (46 + (k + 1) * (W - 80) // 8, 116, 126 + (k + 1) * (W - 80) // 8, 168), t, BA, MORK) for k, t in enumerate(("MÅN", "TIS", "ONS", "TOR", "FRE", "LÖR", "SÖN"))],
     [fit(d, (46, 180 + r * 62, 136, 228 + r * 62), n, HA, (30, 40, 90), "l") for r, n in enumerate(("Lena", "Micke", "Jossan", "Ahmed", "Britt", "Extra"))],
     [fit(d, (52 + (k + 1) * (W - 80) // 8, 182 + r * 62, 128 + (k + 1) * (W - 80) // 8, 226 + r * 62), ("10-17", "17-22", "17-03")[(r + k) % 3], HA, (30, 40, 90)) for r in range(6) for k in range(7) if (r * 3 + k * 2) % 5 < 2]), (238, 236, 226), 170, .7)
ruta("alder", 300, 200, lapp("18 ÅR", ["TOBAK SÄLJS EJ TILL MINDERÅRIGA", "Legitimation krävs"], (244, 206, 40)), ro=100)
ruta("egenkontroll", 300, 420, lapp("EGENKONTROLL", ["Kyl +4     OK  /LS", "Frys -20   OK  /LS", "Varmhållning +64  OK", "Fritös bytt 12/6", "Fläktfilter 1/7", "Golvbrunn  OK /M"], (236, 238, 232), (20, 40, 110), BB, HA), ro=170)
for i, (t, r, c) in enumerate([("OBS!", ["Brödet kommer kl 9", "Kvittera!  /Lena"], (250, 232, 110)), ("Ring", ["Grossisten", "0554-137 20"], (250, 232, 110)), ("LÅNA EJ", ["nyckeln till", "förrådet!!"], (244, 170, 190))]):
    ruta(f"notis{i}", 170, 170, lapp(t, r, c, (30, 36, 96), HB, HA), ro=190, smuts=.3)
ruta("bong", 130, 330, lapp("BONG 114", ["2 GRILL BRÖD", "1 RULLE", "  - LÖK", "1 POMMES", "1 LÄSK", "", "10:38"], (232, 230, 220), (50, 50, 60), KO, KO), ro=170, smuts=.3)
ruta("kvitto", 130, 520, lapp("GLADKORVEN", ["STORGATAN 1", "", "2 GRILL  30,00", "1 LÄSK   12,00", "", "SUMMA    42,00", "KONTANT  50,00", "TILLB     8,00", "", "TACK & VÄLKOMMEN", "2004-07-02 10:42"], (236, 234, 226), (50, 50, 64), KO, KO), ro=170, smuts=.1)


RUT = Image.open(KS / "lappar_nb3.png").convert("RGB")                      # 3 x 3 foton
cell = lambda i: RUT.crop((i % 3 * 672 + 66, i // 3 * 672 + 66, i % 3 * 672 + 636, i // 3 * 672 + 636))
STUGA = Image.open(KS / "lappar2_nb3.png").convert("RGB").crop((1040, 60, 1980, 980))


def kalender(im, d, W, H):
    bild(im, cell(3), (0, 0, W, int(H * .5)))
    fit(d, (40, H * .515, W - 40, H * .59), "JULI 2004", BL, ROD)
    for i in range(31):
        k = (i + 3) % 7
        r = (i + 3) // 7
        x, y = 40 + k * (W - 80) / 7, H * .61 + r * H * .074
        fit(d, (x + 10, y + 6, x + (W - 80) / 7 - 10, y + H * .06), str(i + 1), BA, ROD if k == 6 else MORK)
        if i < 1:
            d.line([x + 8, y + 6, x + 80, y + 60], fill=(30, 40, 120), width=6)


ruta("kalender", 320, 480, kalender, (240, 238, 230), 110, .4)


def lopsedel(im, d, W, H):
    d.rectangle([0, 0, W, H * .16], fill=ROD)
    fit(d, (30, 16, W - 30, H * .15), "BYGDEBLADET", BL)
    for i, t in enumerate(("ÄLG", "RUSADE IN", "I KORV-", "KIOSKEN")):
        fit(d, (30, H * (.19 + i * .17), W - 30, H * (.34 + i * .17)), t, "impact.ttf", (16, 16, 18))
    fit(d, (30, H * .89, W - 30, H * .97), "Lena, 54: \"Den ville ha mos\"", BB, (16, 16, 18))


ruta("lopsedel", 420, 600, lopsedel, (246, 214, 40), 170, .5)
ruta("dansband", 360, 540, lambda im, d, W, H: bild(im, KS / "affisch_Dansband.png", (0, 0, W, H)), ro=120)
ruta("glass", 420, 526, lambda im, d, W, H: (bild(im, MO / "glass.png", (0, 0, W, H)), fit(d, (40, 30, W - 40, H * .17), "GLASS FRÅN 8:-", BL, ROD)), ro=80)
for i, l in enumerate((cell(0), cell(3), cell(5), STUGA, cell(7), cell(2))):
    ruta(f"vykort{i}", 210, 140, lambda im, d, W, H, l=l: (bild(im, l, (12, 12, W - 12, H - 12))), (240, 238, 230), 90, .3)
ruta("tidning", 420, 300, lambda im, d, W, H: (fit(d, (30, 16, W - 30, 110), "BYGDEBLADET", "BRITANIC.TTF", MORK), bild(im, cell(5), (30, 130, W // 2, 420)),
     [d.line([W // 2 + 24 + (k % 2) * (W // 4 - 8), 140 + k // 2 * 18, W // 2 + (1 + k % 2) * (W // 4 - 8) - 8, 140 + k // 2 * 18], fill=(110, 110, 112), width=7) for k in range(46)],
     [d.line([30 + k % 2 * W // 4, 440 + k // 2 * 18, 6 + (1 + k % 2) * W // 4, 440 + k // 2 * 18], fill=(110, 110, 112), width=7) for k in range(14)]), (216, 212, 200), 190, .6)
ruta("elskylt", 120, 120, lapp("400 V", ["LIVSFARA"], (244, 206, 40)), ro=110)
ruta("dekal", 220, 110, etik("KORT TAGES", "MINST 50:-", (240, 240, 236), BLA), ro=80)
ruta("marke", 240, 60, lambda im, d, W, H: (d.rectangle([4, 4, W - 5, H - 5], outline=(120, 122, 126), width=4), fit(d, (30, 24, W - 30, H - 24), "NORDVÅG", BL, (200, 202, 206))), (44, 46, 50), 80, .3)
ruta("cig", 420, 130, lambda im, d, W, H: [(d.rectangle([i * W // 10 + 4, 6, (i + 1) * W // 10 - 4, H - 6], fill=c), d.rectangle([i * W // 10 + 4, 110, (i + 1) * W // 10 - 4, 170], fill=VIT), fit(d, (i * W // 10 + 10, 34, (i + 1) * W // 10 - 10, 90), n, BB, VIT)) for i, (n, c) in enumerate(
    [("BLÅ", BLA), ("NORR", GRON), ("ROLF", ROD), ("LJUS", (150, 150, 156)), ("GULD", (180, 140, 50))] * 2)], (60, 50, 40), 90, .2)

atlas = Image.merge("RGB", [c.point(lambda v, f=f: round(v * f)) for c, f in zip(atlas.split(), (.92, .885, .80))])       # gulnat papper, inget kritvitt
if __name__ == "__main__":
    a = atlas.copy()
    a.putalpha(rough)
    a.save(OUT / "SO_Smaobjekt_InredGrafik_BCR.tif")
    json.dump(R, open(HERE / "grafik.json", "w"), indent=0)
    atlas.resize((1600, 1600), Image.LANCZOS).save(OUT.parent / "grafik_kontroll.png")
    print("GRAFIK OK", len(R), "rutor, höjd", cur[1] + cur[2])
