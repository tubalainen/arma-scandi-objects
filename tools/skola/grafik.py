r"""Skolans dörrskyltar, skrivtavlor och anslag på ett ark (2048 x 4096). Skriver .tif och grafik.json (rutorna, 0-1, v uppåt).

    python tools\skola\grafik.py [bild.jpg]
Inga helvita ytor, lätt använt: papper gulnar, tavlorna är dåligt utsuddade, skyltarna har fläckar och repor."""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent
UT = HERE.parents[1] / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Skola/Inredning/Data/SO_Skola_Grafik_BCR.tif"
W, H = 2048, 4096
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s)
SKYLTAR = [("Klassrum %d" % i, "klass%d" % i) for i in range(1, 17)] + [(t, n) for t, n in (
    ("Expedition", "expedition"), ("Matsal", "matsal"), ("Skolsköterska", "skoterska"), ("Förråd", "forrad"), ("Kopiering", "kopiering"), ("Lärarrum", "lararrum"), ("Pentry", "pentry"),
    ("Vaktmästare", "vaktmastare"), ("Material", "material"), ("Bibliotek", "bibliotek"), ("Grupprum", "grupprum"), ("Kurator", "kurator"), ("Musiksal", "musiksal"), ("Bildsal", "bildsal"),
    ("Träslöjd", "traslojd"), ("Textilslöjd", "textilslojd"), ("NO-sal", "nosal"), ("Arbetsrum", "arbetsrum"), ("Toaletter", "toaletter"), ("Omklädning", "omkladning"))]
RUM = {"kopiering": "Knacka före", "lararrum": "Endast personal", "skoterska": "Mottagning 8.00–12.00", "vaktmastare": "Ring vid behov", "matsal": "Lunch 10.45–12.30", "bibliotek": "Öppet 8.00–15.30", "expedition": "Öppet 7.30–16.00"}
ark, R = Image.new("RGB", (W, H), (120, 116, 106)), {}
rnd = np.random.default_rng(1974)


def lagg(im, namn, x, y, w, h):
    ark.paste(im.resize((w, h), Image.LANCZOS), (x, y))
    R[namn] = [round((x + 2) / W, 6), round(1 - (y + h - 2) / H, 6), round((x + w - 2) / W, 6), round(1 - (y + 2) / H, 6)]


def text(d, x, y, t, f, s, c, ank="mm", maxb=None):
    while maxb and d.textlength(t, font=F(f, s)) > maxb:
        s -= 2
    d.text((x, y), t, font=F(f, s), fill=c, anchor=ank)


def fukt(im, k=10, sb=60):
    a = np.asarray(im, np.float32)
    b = G(rnd.normal(size=a.shape[:2]).astype(np.float32), sb); b /= b.std() + 1e-6
    return Image.fromarray((a + (b * k * .5)[..., None] * (1, 1, .8)).clip(6, 226).astype("uint8"))


# ---------------------------------------------------------------- dörrskyltar 504 x 146, graverad plast
for i, (t, n) in enumerate(SKYLTAR):
    im = Image.new("RGB", (1008, 292), (58, 74, 84)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 14, 994, 278), 18, outline=(150, 156, 152), width=5)
    u = RUM.get(n)
    text(d, 504, 112 if u else 146, t, "calibrib", 128, (214, 212, 198), maxb=880)
    if u:
        text(d, 504, 218, u, "calibri", 62, (182, 184, 174), maxb=880)
    for _ in range(9):                                                              # repor och tumavtryck
        x, y, v, l = rnd.integers(30, 970), rnd.integers(20, 270), rnd.random() * 3, rnd.integers(20, 110)
        d.line((x, y, x + l * math.cos(v), y + l * math.sin(v)), fill=(86, 100, 108), width=2)
    lagg(fukt(im, 9, 40), "skylt_" + n, i % 4 * 512 + 4, i // 4 * 150 + 2, 504, 146)

# ---------------------------------------------------------------- skrivtavlor 1016 x 484, grön tavla med krita
KRITA, GULK, BLAK = (206, 208, 196), (214, 190, 96), (130, 168, 190)


def tavla(rita):
    s = 2
    grund = np.zeros((484 * s, 1016 * s, 3), np.float32) + (44, 74, 60)
    damm = G(rnd.normal(size=grund.shape[:2]).astype(np.float32), (14, 90)); damm /= damm.std()             # svepen efter sudden
    grund += (damm.clip(-1, 2.5) * 6 + 7)[..., None]
    lag = Image.new("RGBA", (1016 * s, 484 * s), (0, 0, 0, 0)); rita(ImageDraw.Draw(lag))
    a = np.asarray(lag, np.float32)
    korn = G(rnd.normal(size=grund.shape[:2]).astype(np.float32), 1.1); korn /= korn.std()
    al = (a[..., 3] / 255 * (.80 + korn * .22)).clip(0, .95)[..., None]
    return Image.fromarray((grund * (1 - al) + a[..., :3] * al).clip(0, 222).astype("uint8"))


def T(d, x, y, t, s=84, c=KRITA, f="Inkfree", ank="lm"):
    d.text((x, y), t, font=F(f, s), fill=c + (255,), anchor=ank, stroke_width=2, stroke_fill=c + (255,))


def matte(d):
    T(d, 90, 110, "Bråk och procent", 110, GULK); d.line((90, 178, 860, 184), fill=GULK + (255,), width=7)
    for i, r in enumerate(("1/2 + 1/4 = 3/4", "3/5 = 60 %", "25 % av 80 = 20")):
        T(d, 110, 300 + i * 150, r, 100)
    T(d, 110, 840, "Läxa till fredag: sidan 34–35", 84, BLAK)
    d.ellipse((1380, 200, 1840, 660), outline=KRITA + (255,), width=8); d.line((1610, 200, 1610, 660), fill=KRITA + (255,), width=8); d.line((1380, 430, 1840, 430), fill=KRITA + (255,), width=8)
    for k in range(9):
        d.line((1400 + k * 24, 420, 1600, 230 + k * 22), fill=GULK + (255,), width=5)
    T(d, 1610, 760, "1/4", 100, ank="mm")


def svenska(d):
    T(d, 90, 110, "Starka verb", 110, GULK); d.line((90, 178, 640, 182), fill=GULK + (255,), width=7)
    for i, r in enumerate(("springa – sprang – sprungit", "skriva – skrev – skrivit", "dricka – drack – druckit", "flyga – flög – flugit")):
        T(d, 110, 290 + i * 128, r, 92)
    T(d, 110, 850, "Skriv en berättelse: En dag i skogen", 84, BLAK); T(d, 1890, 110, "Torsdag", 80, ank="rm")


def engelska(d):
    T(d, 90, 110, "English", 110, GULK); T(d, 1890, 110, "Glosor v. 38", 84, ank="rm"); d.line((90, 180, 470, 184), fill=GULK + (255,), width=7)
    for i, (a, b) in enumerate((("forest", "skog"), ("lake", "sjö"), ("neighbour", "granne"), ("weather", "väder"), ("always", "alltid"))):
        T(d, 130, 290 + i * 120, a, 92); T(d, 820, 290 + i * 120, "= " + b, 92)
    T(d, 1330, 380, "I am", 88); T(d, 1330, 500, "You are", 88); T(d, 1330, 620, "She is", 88)


def natur(d):
    T(d, 90, 100, "Vattnets kretslopp", 110, GULK)
    d.line([(60 + i * 40, 800 + 14 * math.sin(i)) for i in range(26)], fill=BLAK + (255,), width=9); T(d, 420, 880, "sjö", 84, BLAK)
    d.line([(1080, 800), (1360, 520), (1500, 640), (1700, 420), (1960, 800)], fill=KRITA + (255,), width=9)
    for x, y, r in ((900, 260, 70), (1000, 230, 90), (1110, 265, 70), (1500, 230, 66), (1600, 205, 84), (1700, 240, 64)):
        d.arc((x - r, y - r, x + r, y + r), 170, 370, fill=KRITA + (255,), width=8)
    d.line((840, 290, 1180, 290), fill=KRITA + (255,), width=8); d.line((1440, 268, 1760, 268), fill=KRITA + (255,), width=8)
    for x in (380, 470, 560):
        d.line((x, 760, x, 420), fill=BLAK + (255,), width=7); d.line((x - 24, 460, x, 416, x + 24, 460), fill=BLAK + (255,), width=7)
    for x in range(1480, 1760, 56):
        d.line((x, 300, x - 26, 390), fill=BLAK + (255,), width=7)
    T(d, 100, 340, "avdunstning", 80); T(d, 860, 370, "moln", 80); T(d, 1790, 340, "regn", 80); T(d, 1150, 880, "bäckar och grundvatten", 80)


def sverige(d):
    T(d, 90, 110, "Sveriges största sjöar", 110, GULK); d.line((90, 180, 1010, 186), fill=GULK + (255,), width=7)
    for i, r in enumerate(("1. Vänern", "2. Vättern", "3. Mälaren", "4. Hjälmaren")):
        T(d, 120, 310 + i * 125, r, 98)
    T(d, 1120, 310, "Landsdelar:", 92, BLAK)
    for i, r in enumerate(("Norrland", "Svealand", "Götaland")):
        T(d, 1160, 440 + i * 125, r, 98)


def slojd(d):
    T(d, 90, 110, "Skärbräda", 110, GULK); d.line((90, 180, 520, 184), fill=GULK + (255,), width=7)
    for i, r in enumerate(("1. Rita av mallen", "2. Såga längs strecket", "3. Raspa och fila", "4. Slipa: 80, 120, 180", "5. Olja in")):
        T(d, 120, 290 + i * 122, r, 92)
    d.rounded_rectangle((1300, 330, 1820, 660), 40, outline=KRITA + (255,), width=9); d.ellipse((1720, 460, 1780, 520), outline=KRITA + (255,), width=8)
    T(d, 1560, 740, "30 cm", 80, BLAK, ank="mm"); T(d, 1190, 495, "18", 80, BLAK, ank="lm")


y0 = 1354
for i, (n, f) in enumerate((("matte", matte), ("svenska", svenska), ("engelska", engelska), ("natur", natur), ("sverige", sverige), ("slojd", slojd))):
    lagg(tavla(f), "tavla_" + n, i % 2 * 1024 + 4, y0 + i // 2 * 490, 1016, 484)

# ---------------------------------------------------------------- anslag 404 x 600 (2 x 5)
PAPPER, MORK, GRON, ROD, BLA, GUL = (214, 206, 182), (44, 46, 44), (47, 84, 62), (150, 54, 42), (52, 84, 124), (206, 158, 62)


def blad(rubrik, farg, rader, s=50, under=None):
    im = Image.new("RGB", (808, 1200), PAPPER); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 808, 190), fill=farg); text(d, 404, 98, rubrik, "georgiab", 92, PAPPER, maxb=730)
    y = 270
    for r in rader:
        text(d, 60, y, r, "calibri", s, MORK, "lm", 700); y += s * 1.62
    if under:
        text(d, 404, 1130, under, "calibrii", 44, farg, maxb=720)
    return im, d


def tabell():
    im, d = blad("Multiplikation", BLA, [])
    for r in range(11):
        for k in range(11):
            t = "·" if r == k == 0 else str(r or k) if r * k == 0 else str(r * k)
            x, y = 64 + k * 68, 262 + r * 80
            if r * k == 0:
                d.rectangle((x - 33, y - 38, x + 33, y + 38), fill=(182, 186, 176))
            text(d, x, y, t, "calibrib" if r * k == 0 else "calibri", 40, MORK)
    return im


PSYS = [("H", 1, 1), ("He", 18, 1), *[(e, 1 + i if i < 2 else 11 + i, 2) for i, e in enumerate("Li Be B C N O F Ne".split())], *[(e, 1 + i if i < 2 else 11 + i, 3) for i, e in enumerate("Na Mg Al Si P S Cl Ar".split())],
        *[(e, 1 + i, 4) for i, e in enumerate("K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr".split())], *[(e, 1 + i, 5) for i, e in enumerate("Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe".split())],
        *[(e, 1 + i, 6) for i, e in enumerate("Cs Ba La Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn".split())]]


def grundamnen():
    """Liggande, 1200 x 808."""
    im = Image.new("RGB", (1200, 808), PAPPER); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1200, 130), fill=GRON); text(d, 600, 66, "Grundämnenas periodiska system", "georgiab", 60, PAPPER)
    for e, g, p in PSYS:
        x, y = 24 + (g - 1) * 64, 170 + (p - 1) * 98
        c = (196, 150, 112) if g < 3 and e != "H" else (178, 186, 190) if 3 <= g <= 12 else (160, 184, 150) if g < 18 else (190, 164, 190)
        d.rectangle((x, y, x + 60, y + 92), fill=c, outline=(110, 106, 96), width=2); text(d, x + 30, y + 48, e, "calibrib", 36, MORK)
    return im


def brand():
    im, d = blad("Vid brand", ROD, [])
    for i, (a, b) in enumerate((("1. Rädda", "den som är i fara"), ("2. Varna", "alla i byggnaden"), ("3. Larma", "ring 112"), ("4. Släck", "om du kan"))):
        text(d, 70, 290 + i * 200, a, "georgiab", 82, ROD, "lm"); text(d, 130, 370 + i * 200, b, "calibri", 54, MORK, "lm")
    text(d, 404, 1130, "Återsamling: flaggstången", "calibrib", 50, GRON, maxb=720)
    return im


def fargcirkel():
    im, d = blad("Färgcirkeln", (96, 72, 110), [])
    C = [(206, 176, 52), (208, 134, 48), (198, 98, 44), (172, 62, 46), (150, 52, 62), (120, 54, 92), (86, 60, 118), (58, 74, 134), (48, 98, 144), (52, 122, 116), (70, 128, 74), (138, 154, 60)]
    for i, c in enumerate(C):
        d.pieslice((84, 270, 724, 910), i * 30 - 105, i * 30 - 75, fill=c, outline=PAPPER, width=5)
    d.ellipse((264, 450, 544, 730), fill=PAPPER)
    for i, r in enumerate(("Mitt emot varandra i cirkeln:", "komplementfärger")):
        text(d, 404, 990 + i * 70, r, "calibri", 52, MORK)
    return im


def schema():
    im, d = blad("Schema", GRON, [])
    dag = "Mån Tis Ons Tor Fre".split()
    amn = [["Svenska", "Matte", "Idrott", "Svenska", "Matte"], ["Matte", "Engelska", "Idrott", "NO", "Svenska"], ["NO", "Slöjd", "Svenska", "Matte", "Bild"], ["Lunch"] * 5, ["SO", "Slöjd", "Musik", "Engelska", "SO"], ["Bild", "Svenska", "SO", "NO", "Klassråd"]]
    for k, t in enumerate(dag):
        text(d, 180 + k * 130, 240, t, "calibrib", 44, MORK)
    for r, rad in enumerate(amn):
        text(d, 60, 340 + r * 135, ("8.10", "9.20", "10.20", "11.30", "12.30", "13.30")[r], "calibri", 36, MORK)
        for k, t in enumerate(rad):
            x, y = 180 + k * 130, 340 + r * 135
            d.rectangle((x - 62, y - 62, x + 62, y + 62), fill=[(188, 176, 140), (160, 178, 186), (190, 152, 130), (164, 182, 150), (180, 164, 184)][(sum(map(ord, t))) % 5]); text(d, x, y, t, "calibri", 34, MORK, maxb=114)
    return im


A = [("regler", blad("Trivselregler", BLA, ["Vi visar hänsyn och respekt.", "Vi kommer i tid.", "Vi lyssnar när någon talar.", "Vi hjälper varandra.", "Mobilen är avstängd", "på lektionen.", "Vi går i korridoren.", "Vi är rädda om skolans saker.", "Alla får vara med."], 52, "Elevrådet")[0]),
     ("tabell", tabell()), ("brand", brand()), ("fargcirkel", fargcirkel()), ("schema", schema()),
     ("bibliotek", blad("Biblioteket", GRON, ["Låna: 3 veckor, högst 5 böcker.", "Lämna i lådan vid disken.", "Här läser vi tyst.", "Ingen mat eller dryck.", "", "Månadens boktips", "hittar du på hyllan", "närmast fönstret."], 54, "Välkommen in!")[0]),
     ("matsal", blad("I matsalen", (140, 92, 40), ["Tvätta händerna före maten.", "Ta det du orkar äta upp.", "Ta om hellre en gång till.", "Torka av bordet efter dig.", "Skjut in stolen.", "", "Tallrikar: vagnen", "Glas: korgen", "Matrester: hinken"], 54, "Smaklig måltid!")[0]),
     ("slojd", blad("Säkert i slöjden", ROD, ["Sätt upp långt hår.", "Använd skyddsglasögon.", "Hörselskydd vid maskinerna.", "Fråga före bandsågen.", "Spring aldrig i salen.", "Lägg tillbaka verktygen.", "Sopa din plats."], 56, "Städa fem minuter före slut")[0]),
     ("vatten", blad("Tvätta händerna", BLA, ["1. Skölj med ljummet vatten.", "2. Ta tvål.", "3. Gnugga i 20 sekunder.", "4. Skölj ordentligt.", "5. Torka med papper.", "6. Släng i korgen."], 56, "Glöm inte att stänga kranen")[0])]
for i, (n, im) in enumerate(A):
    d = ImageDraw.Draw(im)
    for x in (30, 778):                                                              # häftstift
        d.ellipse((x - 11, 18, x + 11, 40), fill=(116, 112, 104))
    lagg(fukt(im, 11, 70), "blad_" + n, i % 5 * 409 + 2, 2830 + i // 5 * 606, 404, 600)
lagg(fukt(grundamnen(), 11, 70), "blad_grundamnen", 1640, 3438, 404, 272)

a = np.asarray(ark, np.float32)
rough = np.full((H, W), .74, np.float32); rough[:1354] = .52; rough[1354:2826] = .86
UT.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray(np.dstack([a, rough * 255]).clip(0, 255).astype("uint8"), "RGBA").save(UT, compression=None)
(HERE / "grafik.json").write_text(json.dumps(R, indent=1))
print(UT, len(R), "rutor")
if len(sys.argv) > 1:
    ark.resize((1024, 2048), Image.LANCZOS).save(sys.argv[1], quality=88)
