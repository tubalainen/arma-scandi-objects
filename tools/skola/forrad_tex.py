r"""Ytorna på sakerna i skolans förråd: kartonger, pappersbuntar, pärmar, rullar och etiketter. Alla märken är påhittade.

    python tools\skola\forrad_tex.py [provbild.png]      skriver forrad.json och SO_Skola_Forrad_BCR.tif i mod\
En enda atlas, 2048 x 1024. Ritas i dubbel storlek och förminskas. Använt men helt: dova färger, lite damm, mjuka veck och nötta kanter, inget helvitt."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom
HERE = Path(__file__).resolve().parent; MOD = HERE.parents[1] / "mod/SkandinaviskaObjekt"; D = MOD / "Assets/Structures/Houses/Nordic/Skola/Inredning/Data"
W, H, S, M = 2048, 1024, 2, 6                                                     # M = marginal runt varje ruta, samma färg som kanten
r = np.random.default_rng(1968); F = "C:/Windows/Fonts/"
typ = lambda n, h: ImageFont.truetype(F + {"b": "arialbd.ttf", "a": "arial.ttf", "h": "segoepr.ttf", "k": "Inkfree.ttf", "s": "georgiab.ttf"}[n], int(h * S))          # noqa: E731
BILD, MATT, RUT = Image.new("RGB", (W * S, H * S), (150, 145, 135)), np.full((H * S, W * S), 190, "f4"), {}
MARK = [M, M, 0]


def brus(h, w, korn, s=0):
    """Mjukt brus -1..1 i flera storlekar."""
    ut, k, a = np.zeros((h, w)), korn, 1.
    while k > 2:
        q = np.random.default_rng(int(s * 97 + k * 7)).normal(size=(int(h / k) + 4, int(w / k) + 4)); ut += a * zoom(q, ((h + 2) / (q.shape[0] - 3), (w + 2) / (q.shape[1] - 3)), order=1)[:h, :w]; k, a = k / 2.2, a * .6
    return np.clip(ut / (ut.std() * 2.4 + 1e-9), -1, 1)


def ruta(namn, w, h, farg, rita, matt=190, smuts=.5, korn=90, pos=None):
    """Lägger en ruta i atlasen: bottenfärg, teckning, sedan ojämn ton, damm och nötta kanter."""
    if MARK[0] + w + M > W: MARK[0], MARK[1], MARK[2] = M, MARK[1] + MARK[2] + 2 * M, 0
    if pos: x, y = pos
    else: x, y = MARK[0], MARK[1]; MARK[0] += w + 2 * M; MARK[2] = max(MARK[2], h)
    assert x + w + M <= W; assert y + h + M <= H, (namn, y + h)
    im = Image.new("RGB", (w * S, h * S), farg); rita(ImageDraw.Draw(im), lambda *p: [int(round(q * S)) for q in p], im) if rita else None
    a = np.asarray(im, "f4"); nr = len(RUT); hh, ww = a.shape[:2]; ton, fin = brus(hh, ww, korn * S, nr), brus(hh, ww, 7, nr + 50)
    yy, xx = np.mgrid[0:hh, 0:ww]; kant = np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy)) / S; no = np.exp(-kant / 3.2) * (.45 + .55 * brus(hh, ww, 30, nr + 9))
    a = a * (1 + .055 * ton + .022 * fin)[..., None]; a += (np.array((128, 112, 90)) - a) * (np.clip(ton - .15, 0, 1) * .30 * smuts + .10 * smuts)[..., None]; a += (np.array((140, 126, 106)) - a) * np.clip(no * .75 * smuts, 0, .6)[..., None]
    b = np.pad(np.clip(a, 0, 214), ((M * S, M * S), (M * S, M * S), (0, 0)), "edge"); BILD.paste(Image.fromarray(b.astype("uint8")), ((x - M) * S, (y - M) * S)); MATT[(y - M) * S:(y + h + M) * S, (x - M) * S:(x + w + M) * S] = np.pad(np.clip(matt + 14 * ton, 0, 255), M * S, "edge")
    RUT[namn] = [x, y, w, h]


def bruk(im, niva, frö):
    """Spår av användning på kartong: fuktfläckar med mörkare rand, skavda ljusa hörn och kanter, repor och små veck."""
    a = np.asarray(im, "f4").copy(); h, w = a.shape[:2]; q = np.random.default_rng(frö); yy, xx = np.mgrid[0:h, 0:w]; n = brus(h, w, 60, frö)
    for _ in range(int(niva > 1 or frö in (12, 25))):                                # bara några är fläckiga: använt, inte skräpigt
        cx, cy, R = q.uniform(0, w), q.uniform(.45, 1.05) * h, q.uniform(.12, .26) * h; e = np.hypot((xx - cx) / 1.5, yy - cy) / R + .35 * n
        a *= (1 - .08 * (1 / (1 + np.exp((e - 1) * 14))) - .11 * np.exp(-((e - 1) / .05) ** 2))[..., None]
    k = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / S; hn = np.hypot(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / S; g = np.clip(.5 + .9 * brus(h, w, 22, frö + 3), 0, 1)
    m = np.clip(np.exp(-k / (2.2 + niva)) * g + np.exp(-hn / (7 + 5 * niva)) * (.35 + .6 * g), 0, .85)[..., None]; a = a * (1 - m) + np.array((184, 158, 121)) * m
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype("uint8"))); d = ImageDraw.Draw(im)
    for _ in range(4 * niva):
        x, y, v, l = q.uniform(0, w), q.uniform(0, h), q.uniform(-.5, .5) + (q.random() < .3) * 1.5, q.uniform(.05, .22) * w; X, Y = x + l * np.cos(v), y + l * np.sin(v)
        d.line([(x, y), (X, Y)], fill=(176, 149, 111), width=int(q.integers(1, 4)))
        if q.random() < .4: d.line([(x, y + 4), (X, Y + 4)], fill=(118, 92, 62), width=2)


def text(d, p, xy, t, f, c, mitt=True): d.text(p(*xy), t, font=f, fill=c, anchor="mm" if mitt else "lm")


KRAFT, TRYCK, TUSCH = (154, 122, 84), (66, 52, 40), (38, 38, 46)


def kartong(rubrik, rad, motiv, niva=1, frö=1):
    def f(d, p, im):
        for i in range(0, im.size[0], 9): d.line([(i, 0), (i, im.size[1])], fill=(150, 118, 81))      # wellens ränder
        d.rectangle(p(10, 12, 290, 54), outline=TRYCK, width=3); text(d, p, (150, 33), rubrik, typ("b", 25 if len(rubrik) < 16 else 22), TRYCK); text(d, p, (22, 78), rad[0], typ("a", 15), TRYCK, False); text(d, p, (22, 98), rad[1], typ("a", 15), TRYCK, False)
        motiv(d, p); d.rounded_rectangle(p(118, 128, 182, 148), 18, fill=(70, 52, 36))                  # bärhål
        for k in range(2): d.line(p(252 + k * 18, 172, 252 + k * 18, 146) , fill=TRYCK, width=5), d.polygon(p(246 + k * 18, 150, 258 + k * 18, 150, 252 + k * 18, 140), fill=TRYCK)      # pilar: denna sida upp
        bruk(im, niva, frö)
    return f


def ark_m(d, p):
    for k in range(3): d.polygon(p(214 - k * 5, 70 + k * 7, 262 - k * 5, 70 + k * 7, 274 - k * 5, 104 + k * 7, 226 - k * 5, 104 + k * 7), fill=KRAFT, outline=TRYCK)


def rull_m(d, p):
    for k in range(3): x = 200 + k * 30; d.ellipse(p(x, 72, x + 28, 84), outline=TRYCK, width=3), d.line(p(x, 78, x, 108), fill=TRYCK, width=3), d.line(p(x + 28, 78, x + 28, 108), fill=TRYCK, width=3), d.arc(p(x, 102, x + 28, 114), 0, 180, fill=TRYCK, width=3), d.ellipse(p(x + 10, 76, x + 18, 80), fill=TRYCK)


def hand_m(d, p):
    for k in range(4): d.polygon(p(200 + k * 7, 110 - k * 9, 262 + k * 7, 110 - k * 9, 270 + k * 7, 101 - k * 9, 208 + k * 7, 101 - k * 9), fill=KRAFT, outline=TRYCK)


def lapp(rader, niva=1, frö=1, riven=False):
    """Gavel med påklistrad lapp, skriven för hand."""
    def f(d, p, im):
        for i in range(0, im.size[0], 9): d.line([(i, 0), (i, im.size[1])], fill=(150, 118, 81))
        d.rectangle(p(88, 0, 112, 46), fill=(163, 137, 98)); d.polygon(p(34, 66, 166, 63, 168, 130, 36, 132), fill=(196, 190, 172))
        for i, t in enumerate(rader): text(d, p, (101, 98 + (i - (len(rader) - 1) / 2) * 27), t, typ("h", 19), TUSCH)
        if riven: d.polygon(p(168, 130, 138, 131, 146, 118, 156, 114, 168, 101), fill=(146, 115, 78)), d.line(p(138, 131, 146, 118, 156, 114, 168, 101), fill=(208, 202, 186), width=4)
        bruk(im, niva, frö)
    return f


def topp(d, p, im):
    for i in range(0, im.size[1], 9): d.line([(0, i), (im.size[0], i)], fill=(150, 118, 81))
    d.line(p(0, 100, 300, 100), fill=(92, 70, 46), width=4); d.rectangle(p(0, 86, 300, 114), fill=(165, 139, 99)); d.line(p(0, 100, 300, 100), fill=(140, 115, 80), width=3); bruk(im, 1, 77)
def topp_damm(d, p, im):
    topp(d, p, im); a = np.asarray(im, "f4"); h, w = a.shape[:2]; n = np.clip(.52 + .3 * brus(h, w, 130, 81) + .12 * brus(h, w, 9, 82), .1, .8)[..., None]       # damm, med ett avtryck där något stått
    yy, xx = np.mgrid[0:h, 0:w]; n = n * (1 - .7 * ((abs(xx - .68 * w) < .17 * w) & (abs(yy - .42 * h + .1 * (xx - .68 * w)) < .2 * h)))[..., None]; im.paste(Image.fromarray((a * (1 - n) + np.array((150, 143, 131)) * n).astype("uint8")))


def ris(namn, c, c2):
    """Pappersbuntens långsida och ovansida."""
    ruta(namn + "_sida", 240, 42, c, lambda d, p, im: (d.rectangle(p(0, 29, 240, 42), fill=c2), text(d, p, (70, 15), "FURUSUND", typ("b", 17), c2), text(d, p, (186, 15), "A4  80 g  500 ark", typ("a", 11), c2)), 120, .35)
    ruta(namn + "_topp", 150, 212, c, lambda d, p, im: (d.rectangle(p(0, 130, 150, 212), fill=c2), d.ellipse(p(38, 26, 112, 100), outline=c2, width=6), d.polygon(p(75, 34, 56, 84, 94, 84), fill=c2), text(d, p, (75, 117), "FURUSUND", typ("b", 15), c2), text(d, p, (75, 160), "Kopieringspapper", typ("a", 14), c), text(d, p, (75, 184), "A4  80 g", typ("b", 15), c)), 120, .35)


for i, a in enumerate((("KOPIERINGSPAPPER", ("A4  80 g/m²", "5 x 500 ark"), ark_m), ("TOALETTPAPPER", ("64 rullar", "2-lagers, oblekt"), rull_m), ("PAPPERSHANDDUKAR", ("20 x 200 st", "vikta, natur"), hand_m))): ruta(f"kart{i}", 300, 200, KRAFT, kartong(*a, frö=11 + i), 205, .8)
for i, t in enumerate((("Gamla prov", "1998-2001"), ("Julpynt",), ("Lånevantar", "+ mössor"), ("Teater-", "kläder"), ("Diabilder", "geografi"))): ruta(f"lapp{i}", 200, 200, KRAFT, lapp(t, frö=21 + i), 205, .8)
ruta("topp", 300, 200, KRAFT, topp, 205, .9)
ris("ris0", (176, 180, 176), (44, 84, 118)), ris("ris1", (182, 176, 158), (126, 58, 44))
def nott(rita, frö):
    """Pärm- och boxryggar: blekta upptill av ljuset, skavda kanter och hörn."""
    def f(d, p, im):
        rita(d, p, im); a = np.asarray(im, "f4"); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; g = np.clip(.5 + brus(h, w, 24, frö + 300), 0, 1); k = np.minimum(xx, w - 1 - xx) / S; z = np.minimum(yy, h - 1 - yy) / S
        bl = (.05 + .17 * (1 - yy / h) * (.5 + (frö * 37 % 10) / 10))[..., None]; a = a * (1 - bl) + np.array((150, 146, 136)) * bl; m = np.clip(np.exp(-k / 1.2) * g * .7 + np.exp(-z / 1.6) * (.2 + .5 * g) + np.exp(-np.hypot(k, z) / 4) * .5, 0, .7)[..., None]
        im.paste(Image.fromarray((a * (1 - m) + np.array((158, 150, 134)) * m).astype("uint8")))
    return f


for i, (t, c, y) in enumerate((("Matematik åk 4", (52, 60, 66), 0), ("Svenska åk 5-6", (52, 60, 66), 0), ("Fakturor 2003", (52, 60, 66), 0), ("NO-lab", (116, 42, 38), 1), ("Schema HT", (40, 70, 104), 1), ("Skyddsrond", (52, 60, 66), 0), ("Friluftsdag", (48, 84, 62), 1), ("Inventarier", (52, 60, 66), 0))):
    def rygg(d, p, im, t=t, c=c):
        d.rectangle(p(12, 46, 52, 156), fill=(186, 181, 164), outline=(120, 116, 104), width=2); e = Image.new("L", (110 * S, 40 * S)); ImageDraw.Draw(e).text((55 * S, 20 * S), t, font=typ("h", 13), fill=255, anchor="mm"); e = e.rotate(90, expand=True)
        im.paste(TUSCH, (12 * S, 46 * S), e); d.ellipse(p(20, 196, 44, 220), fill=(126, 126, 122)), d.ellipse(p(24, 200, 40, 216), fill=(20, 20, 20))
    ruta(f"parm{i}", 64, 250, c, nott(rygg, i), 130, .7)
def marmor(d, p, im):
    q = brus(im.size[1], im.size[0], 26, 31); v = np.exp(-(q * 7) ** 2)[..., None]; im.paste(Image.fromarray(((1 - v) * (72, 76, 80) + v * (132, 134, 132)).astype("uint8")))          # gråmarmorerad pärm
ruta("marmor", 200, 250, (72, 76, 80), marmor, 140, .35)
def blad(d, p, im):
    for i in range(0, im.size[1], 3): d.line([(0, i), (im.size[0], i)], fill=tuple(int(v) for v in np.array((178, 172, 156)) * r.uniform(.84, 1.03)), width=2)
ruta("blad", 200, 60, (178, 172, 156), blad, 215, .3)
ruta("etikettlos", 90, 126, (181, 175, 159), None, 215, .3)                         # blankt ark
def rulle(d, p, im):
    for x in range(0, 200, 7):
        for y in range(0, 90, 7): d.ellipse(p(x + 2 + 3.5 * (y // 7 % 2), y + 2, x + 4 + 3.5 * (y // 7 % 2), y + 4), fill=(166, 160, 146))
    d.line(p(60, 0, 60, 90), fill=(150, 144, 130), width=3)
ruta("rulle", 200, 90, (181, 175, 160), rulle, 225, .25)
def ande(d, p, im):
    for q in range(4, 50, 2): d.ellipse(p(50 - q, 50 - q, 50 + q, 50 + q), outline=(160, 153, 138) if q % 4 else (186, 180, 166), width=2)
    d.ellipse(p(29, 29, 71, 71), fill=(128, 104, 76)), d.ellipse(p(32, 32, 68, 68), fill=(44, 38, 32))
ruta("ande", 100, 100, (181, 175, 160), ande, 225, .2)
def etikett(namn, rad, c, tc=(190, 186, 172), ram=None):
    ruta("et_" + namn, 150, 90, c, lambda d, p, im: (d.rectangle(p(0, 0, 150, 7), fill=ram or tc), d.rectangle(p(0, 83, 150, 90), fill=ram or tc), text(d, p, (75, 34), namn_[namn], typ("b", 19), tc), text(d, p, (75, 60), rad, typ("a", 12), tc)), 120, .35)
namn_ = dict(sapa="SÅPA", glans="GLANS", allrent="ALLRENT", lim="HOBBYLIM", farg="SKOLFÄRG")
etikett("sapa", "Golv och trä  1 liter", (150, 112, 46)), etikett("glans", "Fönsterputs", (52, 96, 128)), etikett("allrent", "Rengöring  5 liter", (48, 104, 74)), etikett("lim", "Vattenbaserat", (184, 178, 160), (150, 52, 40)), etikett("farg", "Täckfärg  500 ml", (184, 178, 160), (54, 54, 60))
ruta("krita", 150, 90, (52, 92, 76), lambda d, p, im: (d.rectangle(p(8, 8, 142, 82), outline=(190, 186, 170), width=4), text(d, p, (75, 34), "TAVELKRITA", typ("b", 18), (190, 186, 170)), text(d, p, (75, 60), "vit  100 st", typ("a", 14), (190, 186, 170))), 190, .5)
ruta("pennor", 150, 90, (168, 132, 48), lambda d, p, im: (d.rectangle(p(0, 58, 150, 90), fill=(120, 44, 38)), text(d, p, (75, 30), "Blyertspennor", typ("s", 18), (46, 40, 36)), text(d, p, (75, 74), "HB   144 st", typ("b", 14), (190, 184, 168))), 180, .5)
for i, (t, c) in enumerate((("Ritningar", (92, 98, 94)), ("Elevarkiv A-K", (92, 98, 94)), ("Elevarkiv L-Ö", (92, 98, 94)))):
    ruta(f"arkiv{i}", 90, 230, c, nott(lambda d, p, im, t=t: (d.rectangle(p(10, 34, 80, 84), fill=(186, 181, 164)), [text(d, p, (45, 50 + 20 * j), q, typ("h", 11), TUSCH) for j, q in enumerate(t.split())], d.ellipse(p(33, 166, 57, 190), fill=(26, 26, 26))), i + 20), 195, .7)
ruta("gra", 90, 90, (92, 98, 94), None, 195, .4), ruta("kraft", 90, 90, KRAFT, None, 205, .8)
# ---- förbrukat: andra exemplar av kartongerna, damm, brutna buntar, öppnad kritask, flaskor med färgrinn
for i, a in enumerate((("KOPIERINGSPAPPER", ("A4  80 g/m²", "5 x 500 ark"), ark_m), ("TOALETTPAPPER", ("64 rullar", "2-lagers, oblekt"), rull_m), ("PAPPERSHANDDUKAR", ("20 x 200 st", "vikta, natur"), hand_m))): ruta(f"kart{i}b", 300, 200, (147, 117, 82), kartong(*a, 2, 41 + i), 205, 1.1)
ruta("topp_damm", 300, 200, KRAFT, topp_damm, 225, 1.)
for i, t in ((1, ("Julpynt",)), (3, ("Teater-", "kläder"))): ruta(f"lapp{i}b", 200, 200, (147, 117, 82), lapp(t, 2, 51 + i, True), 205, 1.1)
PX = [318]
def rad2(namn, w, h, farg, rita, *a): ruta(namn, w, h, farg, rita, *a, pos=(PX[0], 940)); PX[0] += w + 2 * M
def spill(c, niva, lager):
    """En flaska utbredd, botten nederst: innehållet skymtar genom plasten, torkade rinn från korken."""
    def f(d, p, im):
        a = np.asarray(im, "f4"); h, w = a.shape[:2]; q = np.random.default_rng(int(sum(c))); yy, xx = np.mgrid[0:h, 0:w]; c_ = np.array(c, "f4"); n = brus(h, w, 30, int(sum(c)))
        m = (.72 * (yy > h * (1 - niva) + 3 * n) + .16 * np.clip(n + .2, 0, 1) * (yy < h * (1 - niva)))[..., None]; a = a * (1 - m) + c_ * m; im.paste(Image.fromarray(a.astype("uint8"))); d = ImageDraw.Draw(im); m2 = tuple(int(v * .93) for v in c)
        d.rectangle([0, 0, w, int(h * .13)], fill=m2)
        for _ in range(lager):
            x, l, b = q.uniform(.05, .95) * w, q.uniform(.12, .5) * h, int(q.integers(8, 17)); d.line([(x, 0), (x + q.uniform(-3, 3), l)], fill=m2, width=b); d.ellipse([x - b * .8, l - b, x + b * .8, l + b], fill=m2)
    return f
for n, c, v, k in (("rod", (136, 44, 38), .78, 4), ("bla", (44, 74, 118), .30, 3), ("gul", (176, 134, 44), .60, 5), ("gron", (54, 98, 64), .12, 3), ("lim", (202, 196, 180), .66, 3)): rad2("spill_" + n, 110, 78, (172, 167, 151), spill(c, v, k), 120, .5)
for n, c in (("farg1", (136, 44, 38)), ("farg2", (44, 74, 118))):
    def kl(d, p, im, c=c): d.rectangle(p(0, 0, 150, 6), fill=(54, 54, 60)), d.rectangle(p(0, 72, 150, 78), fill=(54, 54, 60)), text(d, p, (75, 29), "SKOLFÄRG", typ("b", 18), (54, 54, 60)), text(d, p, (75, 52), "Täckfärg  500 ml", typ("a", 12), (54, 54, 60)), [(d.line(p(x, 0, x + 1, l), fill=c, width=w), d.ellipse(p(x - w / 3, l - w / 3, x + 1 + w / 3, l + w / 2), fill=c)) for x, l, w in ((18, 50, 8), (27, 22, 5), (112, 68, 9), (134, 30, 6))]
    rad2("et_" + n, 150, 78, (184, 178, 160), kl, 120, .6)
def kritor(d, p, im):
    for x in range(8, 142, 9):
        for y in (8, 42):
            if (x * 7 + y) % 5: d.rounded_rectangle(p(x, y, x + 7, y + 29), 6, fill=(186, 182, 170), outline=(120, 118, 110))
rad2("krita_oppen", 150, 78, (70, 72, 66), kritor, 220, .5)
rad2("tejp", 100, 30, (170, 145, 104), lambda d, p, im: [d.line(p(x, 0, x + 6, 30), fill=(152, 127, 90), width=2) for x in range(5, 100, 17)], 110, .6)
for n, c, c2 in (("ris0", (176, 180, 176), (44, 84, 118)), ("ris1", (182, 176, 158), (126, 58, 44))):
    def brutet(d, p, im, c=c, c2=c2):
        d.rectangle(p(0, 29, 240, 42), fill=c2), text(d, p, (70, 17), "FURUSUND", typ("b", 17), c2); q = np.random.default_rng(c2[0]); K = [(x, 9 + q.uniform(-4, 5) + 8 * (150 < x < 215)) for x in range(0, 246, 6)]
        d.polygon(p(0, 0, *[v for k in K for v in k], 240, 0), fill=(178, 172, 156)); [d.line(p(0, y, 240, y), fill=(158, 152, 137), width=1) for y in range(1, 9, 2)]; d.line(p(*[v for k in K for v in k]), fill=(206, 202, 190), width=4)
    rad2(n + "_bruten", 240, 42, c, brutet, 150, .5)
im = BILD.resize((W, H), Image.LANCZOS); m = Image.fromarray(MATT.clip(0, 255).astype("uint8")).resize((W, H), Image.LANCZOS)
ut = im.copy(); ut.putalpha(m); ut.save(D / "SO_Skola_Forrad_BCR.tif"); (HERE / "forrad.json").write_text(json.dumps(RUT, indent=1)); print(len(RUT), "rutor, slutar på rad", MARK[1] + MARK[2])
if len(sys.argv) > 1: im.save(sys.argv[1])
