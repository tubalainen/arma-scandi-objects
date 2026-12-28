r"""Systembolagets varor, hylletiketter och skyltar -> en 4096-textur + varor.json (rutor, mått i meter, profiler).

    python tools\bolag\atlas.py     (läser .tmp\bolag\klipp, skriver .tmp\bolag\ut\SO_Bolag_Varor_BCR.tif)
Alfa = strävhet: glas blankt, papper matt. Skyline-packningen är kopierad ur tools\bensin\varor\atlas.py."""
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
K, UT = ROOT / ".tmp/bolag/klipp", ROOT / ".tmp/bolag/ut"; UT.mkdir(parents=True, exist_ok=True)
N, PAD = 4096, 5
F = "C:/Windows/Fonts/"
font = lambda s, n="arialbd.ttf": ImageFont.truetype(F + n, max(6, int(s)))
VIT, SV, GRON, GUL, KRAM = (236, 234, 226), (28, 28, 28), (0, 98, 52), (246, 200, 30), (228, 222, 204)
# id: höjd (m), namn, ursprung, artikelnummer, volym, pris
S = {l.split("|")[0]: l.split("|")[1:] for l in """r_bell|.302|Château Bellerive|Bordeaux, Frankrike|2134|750 ml|89:-
r_vern|.305|Castello Vernata|Toscana, Italien|2356|750 ml|79:-
r_cerro|.302|Cerro Alado Cabernet|Chile|6513|750 ml|59:-
r_wattle|.302|Wattle Ridge Shiraz|Australien|6422|750 ml|69:-
r_alma|.302|Viña Almadera Crianza|Rioja, Spanien|2711|750 ml|75:-
r_roch|.297|Domaine Rochelle|Bourgogne, Frankrike|5418|750 ml|119:-
r_kaap|.302|Kaapberg Pinotage|Sydafrika|2042|750 ml|62:-
r_masse|.305|Masseria Falcino|Apulien, Italien|2388|750 ml|65:-
v_rhein|.330|Rheinblick Riesling|Rheingau, Tyskland|5811|750 ml|72:-
v_cerro|.297|Cerro Alado Chardonnay|Chile|6541|750 ml|59:-
v_tui|.302|Tui Bay Sauvignon|Nya Zeeland|6370|750 ml|89:-
v_roch|.297|Domaine Rochelle Chablis|Frankrike|5527|750 ml|109:-
v_blau|.330|Blauberg Grüner Veltliner|Österrike|5866|750 ml|74:-
v_kaap|.297|Kaapberg Chenin Blanc|Sydafrika|2077|750 ml|55:-
v_als|.330|Alsheim Gewurztraminer|Alsace, Frankrike|5903|750 ml|85:-
v_luna|.302|Casa Lunetta Pinot Grigio|Italien|2245|750 ml|64:-
b_duval|.318|Duval Fontaine Brut|Champagne, Frankrike|7410|750 ml|249:-
b_arany|.318|Castell d'Arany Cava|Spanien|7702|750 ml|69:-
b_serena|.318|Villa Serena Asti|Italien|7718|750 ml|64:-
b_adler|.318|Fürst Adler Sekt|Tyskland|7745|750 ml|59:-
b_belle|.318|Belle Rose Mousseux|Frankrike|7790|750 ml|79:-
ro_mas|.302|Mas du Sud Rosé|Frankrike|2602|750 ml|62:-
ro_kaap|.302|Kaapberg Rosé|Sydafrika|2615|750 ml|58:-
s_glogg|.290|Tomtens Glögg|Sverige|8054|750 ml|69:-
s_norr|.300|Norrsken Vodka|Sverige|1|700 ml|239:-
s_rim|.295|Rimfrost Vodka|Sverige|12|700 ml|209:-
s_torran|.290|Glen Torran|Skottland|404|700 ml|249:-
s_ard|.290|Ardvannoch 10 år|Skottland|436|700 ml|369:-
s_marsac|.262|De Marsac V.S.|Cognac, Frankrike|518|700 ml|319:-
s_oster|.292|Österlen Akvavit|Sverige|88|700 ml|225:-
s_port|.292|Port Esmeralda|Jamaica|612|700 ml|245:-
s_gin|.265|Whitcombe's Gin|Storbritannien|701|700 ml|235:-
o_nord|.228|Nordbrygg Export|Sverige|1203|330 ml|11:90
o_berg|.228|Bergslagens Pilsner|Sverige|1247|330 ml|12:90
o_kopp|.228|Kopparhammar Porter|Sverige|1302|330 ml|16:90
o_varg|.228|Vargön Mörk Lager|Sverige|1311|330 ml|13:90
o_klost|.228|Klosterbräu Weissbier|Tyskland|1544|330 ml|15:90
o_hoorn|.228|Van Hoorn|Nederländerna|1518|330 ml|12:40
o_abb|.228|Abbaye St. Lambert|Belgien|1610|330 ml|22:90
o_fett|.228|Old Fettler Bitter|England|1583|330 ml|18:90
o_brau|.262|Braugold Märzen|Tyskland|1566|500 ml|17:90
c_nord|.168|Nordbrygg Export|Sverige|1204|500 ml|10:90
c_stark|.168|Nordbrygg Starköl|Sverige|1209|500 ml|14:90
c_varg|.168|Vargön Lager|Sverige|1312|500 ml|12:90
c_smed|.168|Smedens Starköl|Sverige|1330|500 ml|11:90
c_berg|.168|Bergslagens Pilsner|Sverige|1248|500 ml|12:40
c_hoorn|.168|Van Hoorn|Nederländerna|1519|500 ml|14:90
c_kron|.168|Kronvik Ljus Lager|Danmark|1420|500 ml|9:90
c_svart|.168|Svartå Guld|Sverige|1388|500 ml|11:40
k_nord|.115|Nordbrygg Export|Sverige|1205|330 ml|8:90
k_kron|.115|Kronvik Lager|Danmark|1421|330 ml|7:90
k_smed|.115|Smedens Starköl|Sverige|1331|330 ml|9:40
ci_paron|.225|Skogsäng Päroncider|Sverige|1801|330 ml|13:90
ci_hallon|.225|Skogsäng Hallon|Sverige|1807|330 ml|13:90
c_appel|.168|Skogsäng Äppelcider|Sverige|1810|500 ml|15:90
c_paron|.168|Skogsäng Päroncider|Sverige|1811|500 ml|15:90
f_must|.312|Solgården Äppelmust|Sverige|1921|750 ml|39:-
f_vinbar|.300|Solgården Svartvinbär|Sverige|1923|750 ml|35:-
f_vitt|.300|Lättsam Vitt|Tyskland|1930|750 ml|39:-
f_rott|.300|Lättsam Rött|Tyskland|1931|750 ml|39:-
f_ol|.228|Nordbrygg Alkoholfri|Sverige|1950|330 ml|9:90
k_fri|.115|Nordbrygg Alkoholfri|Sverige|1951|330 ml|7:40
f_flader|.312|Solgården Fläder|Sverige|1925|750 ml|39:-
f_vatten|.200|Källtorp|Sverige|1960|330 ml|8:90
l_cream|.262|O'Hanlon's|Irland|8101|700 ml|189:-
l_orange|.255|Arancello|Italien|8117|700 ml|199:-
p_vodka|.190|Rimfrost Vodka|Sverige|13|350 ml|109:-
p_whisky|.190|Glen Torran|Skottland|405|350 ml|129:-
l_port|.292|Quinta Velha Tawny|Portugal|8240|750 ml|99:-
l_punsch|.290|Fjällbrännvin Punsch|Sverige|8133|700 ml|149:-
l_svart|.290|Gammal Svartvik|Sverige|95|700 ml|259:-
x_cerro|.285|Cerro Alado Cabernet|Chile|6514|3 liter|199:-
x_wattle|.285|Wattle Ridge Shiraz|Australien|6424|3 liter|219:-
x_masse|.285|Masseria Falcino|Italien|2389|3 liter|209:-
x_chard|.285|Cerro Alado Chardonnay|Chile|6542|3 liter|199:-
x_rhein|.285|Rheinblick Riesling|Tyskland|5812|3 liter|189:-
x_mas|.285|Mas du Sud Rosé|Frankrike|2603|3 liter|195:-""".splitlines()}
bild, info = {}, {}


def lagg(n, a, w, h, ra=.55, rel=1., **k):
    q = (a.shape[1] / a.shape[0]) / (w / h)
    assert .97 < q < 1.03, (n, "fel proportion", q)
    bild[n] = (np.asarray(a), w * rel, h * rel, ra); info[n] = {"m": [round(w, 4), round(h, 4)], **k}


def profil(m, n=90, tol=.0065):
    """[andel av höjden, halva bredden som andel av hela bredden]"""
    H, W = m.shape; r = []
    for i in range(n + 1):
        x = np.where(m[min(H - 1, int((1 - i / n) * (H - 1)))])[0]; r.append((i / n, (x[-1] - x[0] + 1) / W / 2 if len(x) else .02))
    p = np.array(r, np.float32); p[:, 1] *= W / H
    q = cv2.approxPolyDP(p.reshape(-1, 1, 2), tol, False).reshape(-1, 2)
    return [[round(float(a), 4), round(float(b) * H / W, 4)] for a, b in q]


def text(d, box, t, f, col, mx, an="mm"):
    """Texten krymps med bibehållna proportioner tills den får plats i rutan."""
    x0, y0, x1, y1 = box; z = mx
    while z > 6 and (d.multiline_textbbox((0, 0), t, font=font(z, f), spacing=z * .15)[2] > x1 - x0 or d.multiline_textbbox((0, 0), t, font=font(z, f), spacing=z * .15)[3] > y1 - y0):
        z -= 1
    if an == "l":
        d.text((x0, (y0 + y1) / 2), t, font=font(z, f), fill=col, anchor="lm")
    elif an == "r":
        d.text((x1, (y0 + y1) / 2), t, font=font(z, f), fill=col, anchor="rm")
    else:
        d.multiline_text(((x0 + x1) / 2, (y0 + y1) / 2), t, font=font(z, f), fill=col, anchor="mm", align="center", spacing=z * .15)


for n, (h, *_r) in S.items():
    f = K / f"{n}.png"
    if not f.exists():
        print("SAKNAS", n); continue
    im = np.asarray(Image.open(f)); a, m = im[..., :3].copy(), im[..., 3] > 127; H, W = m.shape; h = float(h)
    if n == "s_glogg":                                     # felstavat i bilden: Starkvinsglogg
        y0, y1 = int(H * .795), int(H * .845); x0, x1 = int(W * .10), int(W * .90)
        a[y0:y1, x0:x1] = cv2.GaussianBlur(np.repeat(a[int(H * .775):int(H * .785), x0:x1].mean(0, keepdims=True), y1 - y0, 0).astype(np.uint8), (31, 1), 0)
        q = Image.fromarray(a); text(ImageDraw.Draw(q), (x0, y0, x1, y1), "Starkvinsglögg 15 %", "georgia.ttf", (240, 226, 200), 44); a = np.asarray(q).copy()
    if n in ("x_chard", "c_kron", "k_kron"):                # helvitt i bilden: bruten vit i stället
        a = (a * np.array([.90, .875, .81])).astype(np.uint8)
    if n[:2] == "x_":
        lagg(n, a, h * W / H, h, .55, .8); continue
    lum = cv2.GaussianBlur(a.astype(np.float32).mean(2), (0, 0), 9) / 255
    ra = .34 if n[:2] in ("c_", "k_") else np.clip(.17 + .42 * np.clip((lum - .35) / .35, 0, 1), 0, 1) if n[:2] in ("r_", "v_", "b_", "o_", "s_", "f_", "l_") else .24
    lagg(n, a, h * W / H, h, ra, prof=profil(m))
for n, w in (("w_nord", .398), ("w_kron", .398), ("w_varg", .398), ("w_bell", .398), ("w_vern", .398), ("w_tom", .398)):
    a = np.asarray(Image.open(K / f"{n}.png"))[..., :3]; lagg(n, a, w, w * a.shape[0] / a.shape[1], .85, .62)
for n in "fisk rott ol sommar ost jul guide fest".split():
    a = np.asarray(Image.open(K / f"t_{n}.png"))[..., :3]; lagg("t_" + n, a, .148, .148 * a.shape[0] / a.shape[1], .35, .9)
# hylletiketter 66 x 38 mm: namn, ursprung, nummer, volym, pris
for n, (_h, namn, ur, nr, vol, pris) in S.items():
    im = Image.new("RGB", (660, 380), VIT); d = ImageDraw.Draw(im); d.rectangle((0, 0, 659, 34), fill=GRON)
    text(d, (24, 50, 636, 140), namn, "arialbd.ttf", SV, 76, "l"); text(d, (24, 140, 636, 196), ur, "arial.ttf", (70, 70, 68), 46, "l")
    text(d, (24, 236, 330, 290), "Nr " + nr, "arial.ttf", SV, 44, "l"); text(d, (24, 296, 330, 350), vol, "arial.ttf", SV, 44, "l"); text(d, (300, 210, 636, 360), pris, "arialbd.ttf", SV, 130, "r")
    lagg("e_" + n, np.asarray(im), .066, .038, .6, 1.25)


def skylt(n, w, h, rita, bg=GRON, ra=.45, rel=1., px=2400):
    im = Image.new("RGB", (int(w * px), int(h * px)), bg); rita(ImageDraw.Draw(im), im.width, im.height, im); lagg(n, np.asarray(im), w, h, ra, rel)


for n, t, u in (("rott", "Rött vin", "Frankrike  Italien  Spanien  Chile"), ("vitt", "Vitt vin", "Tyskland  Frankrike  Nya Zeeland"), ("bubbel", "Mousserande och rosé", "Champagne  Cava  Asti"), ("sprit", "Sprit och likör", "Vodka  Whisky  Akvavit  Cognac"),
                ("ol", "Öl och cider", "Lager  Porter  Ale  Veteöl"), ("fritt", "Alkoholfritt", "Must  Vin  Öl  Vatten"), ("box", "Vin på box", "3 liter")):
    def rita(d, W, H, im, t=t, u=u):
        text(d, (W * .03, H * .08, W * .97, H * .66), t, "ROCKB.TTF", GUL, H * .56); text(d, (W * .03, H * .66, W * .97, H * .94), u, "ROCK.TTF", VIT, H * .20)
    skylt("h_" + n, .62, .125, rita, rel=.8)
mk = Image.open(ROOT / ".tmp/sexhus/marken/systembolaget.png").convert("RGBA")


def marke(im, box):
    x0, y0, x1, y1 = map(int, box); k = min((x1 - x0) / mk.width, (y1 - y0) / mk.height); m = mk.resize((int(mk.width * k), int(mk.height * k)), Image.LANCZOS)
    im.paste(m, (x0 + (x1 - x0 - m.width) // 2, y0 + (y1 - y0 - m.height) // 2), m)


def info_ol(d, W, H, im):
    d.rectangle((0, 0, W, H * .17), fill=GRON); text(d, (W * .06, H * .02, W * .94, H * .15), "Öl på flak", "ROCKB.TTF", GUL, H * .11)
    text(d, (W * .06, H * .21, W * .94, H * .35), "Nordbrygg Export", "ROCKB.TTF", SV, H * .11); text(d, (W * .06, H * .36, W * .94, H * .44), "Sverige, 5,2 %, burk 50 cl", "arial.ttf", (70, 70, 68), H * .06)
    text(d, (W * .06, H * .48, W * .94, H * .72), "10:90", "arialbd.ttf", SV, H * .24); text(d, (W * .06, H * .74, W * .94, H * .81), "Pant 1:- tillkommer. Nr 1204", "arial.ttf", SV, H * .055)
    marke(im, (W * .33, H * .84, W * .67, H * .97))


def info_nytt(d, W, H, im):
    d.rectangle((0, 0, W, H * .17), fill=(120, 26, 36)); text(d, (W * .06, H * .02, W * .94, H * .15), "Nyheter", "ROCKB.TTF", VIT, H * .11)
    text(d, (W * .06, H * .22, W * .94, H * .46), "Viner till\nhöstens grytor", "ROCKB.TTF", SV, H * .10)
    text(d, (W * .06, H * .50, W * .94, H * .78), "Fyllig och kryddig smak.\nServera vid 18 grader.\nFråga oss gärna!", "arial.ttf", (60, 60, 58), H * .055); marke(im, (W * .33, H * .83, W * .67, H * .97))


skylt("i_ol", .297, .42, info_ol, KRAM, .4, .7); skylt("i_nytt", .297, .42, info_nytt, KRAM, .4, .7)


def leg(d, W, H, im):
    d.rectangle((W * .03, H * .04, W * .97, H * .96), outline=GRON, width=int(H * .03)); text(d, (W * .1, H * .10, W * .9, H * .38), "Under 25?", "ROCKB.TTF", SV, H * .24); text(d, (W * .1, H * .42, W * .9, H * .72), "Visa leg!", "ROCKB.TTF", GRON, H * .28)
    text(d, (W * .1, H * .75, W * .9, H * .89), "Vi frågar för din skull", "arial.ttf", (70, 70, 68), H * .09)


skylt("i_leg", .21, .148, leg, KRAM, .35, 1.1)
skylt("i_kasse", .148, .105, lambda d, W, H, im: (text(d, (W * .06, H * .08, W * .94, H * .42), "Kassar", "ROCKB.TTF", GRON, H * .3), text(d, (W * .06, H * .46, W * .94, H * .92), "Papper 2:-\nPlast 2:-", "arialbd.ttf", SV, H * .2)), KRAM, .4, 1.2)
skylt("i_bros", .56, .11, lambda d, W, H, im: text(d, (W * .04, H * .12, W * .96, H * .88), "Ta gärna en broschyr", "ROCKB.TTF", GUL, H * .6), GRON, .45, .8)
skylt("i_nasta", .30, .036, lambda d, W, H, im: text(d, (W * .04, H * .1, W * .96, H * .9), "NÄSTA KUND", "arialbd.ttf", SV, H * .7), (255, 192, 46), .4, 1.2)
skylt("i_kassa", .24, .10, lambda d, W, H, im: text(d, (W * .06, H * .1, W * .94, H * .9), "Kassa", "ROCKB.TTF", GUL, H * .7), GRON, .4)
skylt("i_band", 1.2, .10, lambda d, W, H, im: (d.rectangle((0, H * .82, W, H), fill=GUL), text(d, (W * .03, H * .08, W * .97, H * .78), "Tack för att du visar legitimation", "ROCK.TTF", VIT, H * .52)), GRON, .45, .7)


def skarm(d, W, H, im):
    text(d, (W * .04, H * .02, W * .6, H * .12), "KASSA 1", "consolab.ttf", (190, 230, 255), H * .07, "l"); text(d, (W * .5, H * .02, W * .96, H * .12), "2005-11-18  15:42", "consola.ttf", (190, 230, 255), H * .055, "r"); d.line((W * .04, H * .13, W * .96, H * .13), fill=(90, 130, 170), width=3)
    for i, (t, p) in enumerate((("1 Bellerive Bordeaux", "89,00"), ("1 Rheinblick Riesling", "72,00"), ("6 Nordbrygg Export 50", "65,40"), ("  Pant 6 x 1,00", "6,00"), ("1 Papperskasse", "2,00"))):
        y = H * (.16 + i * .10); text(d, (W * .04, y, W * .72, y + H * .09), t, "consola.ttf", VIT, H * .07, "l"); text(d, (W * .72, y, W * .96, y + H * .09), p, "consola.ttf", VIT, H * .07, "r")
    d.rectangle((W * .03, H * .74, W * .97, H * .94), fill=(220, 200, 60)); text(d, (W * .06, H * .75, W * .5, H * .93), "ATT BETALA", "consolab.ttf", SV, H * .10, "l"); text(d, (W * .5, H * .75, W * .94, H * .93), "234,40", "consolab.ttf", SV, H * .14, "r")


skylt("skarm", .25, .188, skarm, (16, 40, 78), .2, 1.1, 3600)
skylt("lcd", .052, .034, lambda d, W, H, im: text(d, (W * .06, H * .08, W * .94, H * .92), "SÄTT I\nKORTET", "consolab.ttf", (24, 40, 26), H * .36), (150, 178, 130), .25, 1.8, 9000)
skylt("kunddisp", .16, .036, lambda d, W, H, im: text(d, (W * .04, H * .1, W * .96, H * .9), "SUMMA  234,40", "consolab.ttf", (90, 240, 190), H * .62), (10, 24, 26), .2, 1.4, 6000)
for t in "7 8 9 4 5 6 1 2 3 0 00 , X C KORT SUMMA PANT KASSE RETUR ID".split():
    skylt("kn_" + t, .014, .0115, lambda d, W, H, im, t=t: text(d, (W * .06, H * .08, W * .94, H * .92), t, "arialbd.ttf", VIT if t in ("X", "C", "SUMMA") else SV, H * .62), (150, 30, 26) if t in ("X", "C") else (30, 100, 60) if t == "SUMMA" else (206, 202, 188), .5, 2.2, 14000)


def kvitto(d, W, H, im):
    marke(im, (W * .25, H * .02, W * .75, H * .16))
    for i, t in enumerate(("Kassa 1  05-11-18", "Bellerive    89,00", "Rheinblick   72,00", "Nordbrygg    65,40", "Pant          6,00", "SUMMA       234,40", "Tack och", "välkommen åter")):
        text(d, (W * .06, H * (.19 + i * .095), W * .94, H * (.275 + i * .095)), t, "consola.ttf", (60, 60, 70), H * .052)


skylt("kvitto", .076, .15, kvitto, (232, 230, 222), .8, 1.3, 5000)


def kasse(bg, fg):
    def r(d, W, H, im):
        for i in range(0, W, 7):
            d.line((i, 0, i, H), fill=tuple(max(0, c - 5 + (i * 37 % 11)) for c in bg))
        marke(im, (W * .2, H * .34, W * .8, H * .72)); text(d, (W * .1, H * .78, W * .9, H * .88), "Systembolaget", "ROCKB.TTF", fg, H * .07)
    return r


skylt("kasse_p", .30, .36, kasse((178, 140, 96), (40, 60, 40)), (178, 140, 96), .85, .7); skylt("kasse_g", .30, .36, kasse((70, 130, 84), VIT), (70, 130, 84), .35, .5)
# burklock sett uppifrån
q = Image.new("RGB", (512, 512), (150, 152, 152)); d = ImageDraw.Draw(q)
for r, c in ((250, 205), (236, 120), (226, 178), (205, 140), (200, 172)):
    d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), fill=(c, c, c))
d.ellipse((196, 70, 316, 226), outline=(120, 120, 120), width=6); d.rounded_rectangle((210, 200, 302, 390), 44, fill=(196, 196, 196), outline=(110, 110, 110), width=6); d.ellipse((228, 316, 284, 372), fill=(120, 120, 120)); d.ellipse((240, 226, 272, 258), fill=(150, 150, 150))
lagg("lock", np.asarray(q.filter(__import__("PIL.ImageFilter", fromlist=["x"]).GaussianBlur(2))), .056, .056, .35, 1.2)


def packa(sk):
    L = sorted(((n, int(round(b[1] * sk)) + 2 * PAD, int(round(b[2] * sk)) + 2 * PAD) for n, b in bild.items()), key=lambda t: (-t[2], -t[1])); sky = np.zeros(N, int); ut = {}
    for n, w, h in L:
        best = None
        for x0 in np.unique(np.r_[0, np.where(np.diff(sky))[0] + 1]):
            for x in (x0, x0 - w):
                if 0 <= x <= N - w:
                    y = sky[x:x + w].max()
                    if y + h <= N:
                        k = (y, int((y - sky[x:x + w]).sum()))
                        if best is None or k < best[0]:
                            best = (k, x, y)
        if best is None:
            return None
        _, x, y = best; sky[x:x + w] = y + h; ut[n] = (int(x), int(y), w, h)
    return ut


lo, hi = 1000., 4500.
while hi - lo > 20:
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if packa(mid) else (lo, mid)
R = packa(lo); at = np.zeros((N, N, 4), np.uint8); at[..., :3], at[..., 3] = 90, 140
for n, (x, y, w, h) in R.items():
    a, _, _, ra = bild[n]; z = (w - 2 * PAD, h - 2 * PAD); P = ((PAD, PAD), (PAD, PAD))
    at[y:y + h, x:x + w, :3] = np.pad(cv2.resize(a, z, interpolation=cv2.INTER_AREA), (*P, (0, 0)), "edge")
    at[y:y + h, x:x + w, 3] = np.pad((cv2.resize(ra, z, interpolation=cv2.INTER_AREA) * 255).astype(np.uint8), P, "edge") if isinstance(ra, np.ndarray) else int(ra * 255)
    info[n]["uv"] = [round(v, 6) for v in ((x + PAD + .5) / N, 1 - (y + h - PAD - .5) / N, (x + w - PAD - .5) / N, 1 - (y + PAD + .5) / N)]
Image.fromarray(at).save(UT / "SO_Bolag_Varor_BCR.tif", compression="tiff_lzw")
Image.fromarray(at[..., :3]).resize((2048, 2048), Image.LANCZOS).save(UT.parent / "atlas.jpg", quality=90)
(HERE / "varor.json").write_text(json.dumps(info, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
print(f"{len(R)} rutor, {lo:.0f} px/m, fyllt {sum(r[2] * r[3] for r in R.values()) / N / N:.0%}", "profilpunkter", {k: len(v["prof"]) for k, v in info.items() if "prof" in v and k[0] in "rbsc"})
