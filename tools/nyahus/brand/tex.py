r"""Brandstationens grafik och tyger.   python tools\nyahus\brand\tex.py   -> .tmp\nyahus\in\SO_Bst_{Grafik,Larm}_{BCR,NMO}.tif och tools\nyahus\rutor.json
Påhittat ortnamn och eget märke: inga riktiga räddningstjänster eller myndighetsemblem. BCR: alfa = strävhet. NMO: R/G = normal, B = metall, alfa = AO."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; UT = ROOT / ".tmp/nyahus/in"; UT.mkdir(parents=True, exist_ok=True)
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s)
ROD, MORK, CREME, GUL, GRA, BLA, GRON, PAPP = (150, 34, 28), (38, 40, 42), (228, 221, 203), (222, 170, 52), (120, 122, 120), (46, 78, 122), (62, 104, 70), (222, 218, 206)
B, q = {}, np.random.default_rng(14)


def ny(w, h, c=PAPP): im = Image.new("RGB", (w * 2, h * 2), c); return im, ImageDraw.Draw(im)
def in_(n, im): B[n] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
def t(d, xy, s, f, st, c=MORK, ank="mm", mx=None):
    while mx and d.textlength(s, F(f, st)) > mx: st -= 1
    d.text(xy, s, font=F(f, st), fill=c, anchor=ank)


# skyltar ute
im, d = ny(1500, 210, ROD); d.rectangle((14, 14, 2985, 405), outline=CREME, width=8); t(d, (1500, 208), "BRANDSTATION", "bahnschrift", 270, CREME, mx=2700); in_("skylt", im)
im, d = ny(620, 120, CREME); d.rectangle((8, 8, 1231, 231), outline=ROD, width=8); t(d, (620, 122), "BJÖRKÅSA RÄDDNINGSVÄRN", "bahnschrift", 100, ROD, mx=1130); in_("skylt_ort", im)
im, d = ny(440, 300, (214, 172, 40)); d.rounded_rectangle((14, 14, 865, 585), 30, outline=MORK, width=12); t(d, (440, 175), "UTRYCKNINGSVÄG", "arialbd", 110, mx=780); t(d, (440, 330), "Parkering förbjuden", "arialbd", 78, mx=780); t(d, (440, 460), "Håll fritt framför portarna", "arial", 60, mx=780); in_("utryck", im)
im, d = ny(420, 420, CREME); d.ellipse((6, 6, 833, 833), fill=(200, 152, 50)); d.ellipse((30, 30, 809, 809), fill=ROD); d.ellipse((150, 150, 689, 689), fill=CREME)
for s in (-1, 1):                                                                                                                     # eget märke: stege och låga, ortens namn runt om
    d.line((420 + s * 62, 200, 420 + s * 62, 640), fill=MORK, width=22)
for y in range(235, 640, 62): d.line((358, y, 482, y), fill=MORK, width=16)
fl = [(420, 250), (490, 350), (530, 430), (520, 540), (470, 610), (420, 630), (370, 610), (320, 540), (310, 430), (360, 410), (372, 330)]; d.polygon(fl, fill=(206, 84, 30)); d.polygon([(425, 400), (468, 480), (470, 560), (420, 612), (372, 560), (376, 500), (404, 470)], fill=GUL)


def runt(im, s, r, a0, f, st, c, inat=False):
    L = [ImageDraw.Draw(im).textlength(k, F(f, st)) + 6 for k in s]; tot = sum(L); a = a0 - tot / 2 / r * (1 if not inat else -1)
    for k, l in zip(s, L):
        a += l / 2 / r * (1 if not inat else -1); lager = Image.new("L", (st * 2, st * 2), 0); ImageDraw.Draw(lager).text((st, st), k, font=F(f, st), fill=255, anchor="mm")
        lager = lager.rotate(-np.degrees(a) + (180 if inat else 0), Image.BICUBIC); x, y = 420 + r * np.sin(a), 420 - r * np.cos(a); im.paste(c, (int(x - st), int(y - st)), lager); a += l / 2 / r * (1 if not inat else -1)


runt(im, "BJÖRKÅSA", 330, 0, "bahnschrift", 92, CREME); runt(im, "RÄDDNINGSVÄRN", 332, np.pi, "bahnschrift", 72, CREME, True); in_("marke", im)
for i in (1, 2, 3): im, d = ny(120, 120, CREME); t(d, (120, 124), str(i), "bahnschrift", 210, ROD); in_(f"nr{i}", im)
for i, n in enumerate("BERGQVIST LINDH ÅKERMAN HOLM NORDIN SJÖBERG WALLIN EK".split()): im, d = ny(170, 40, CREME); d.rectangle((3, 3, 336, 76), outline=GRA, width=3); t(d, (170, 41), n, "arialbd", 50, mx=310); in_(f"namn{i + 1}", im)
for n, s in (("d_larm", "LARMSTÄLL"), ("d_dag", "DAGRUM"), ("d_led", "LEDNINGSRUM"), ("d_wc", "DUSCH  WC"), ("d_torn", "SLANGTORN"), ("d_hall", "VAGNHALL")): im, d = ny(260, 60, (58, 74, 92)); t(d, (260, 62), s, "bahnschrift", 72, CREME, mx=470); in_(n, im)
for n, s in (("h42", "42 mm"), ("h63", "63 mm"), ("h76", "76 mm"), ("ren", "RENT"), ("smuts", "SMUTSIGT")): im, d = ny(150, 44, CREME); t(d, (150, 45), s, "arialbd", 60, mx=270); in_(n, im)
# karta över det påhittade utryckningsområdet
W, H = 900, 640; yy, xx = np.mgrid[0:H * 2, 0:W * 2]; f1 = G(q.normal(size=(H * 2, W * 2)), 120); f1 /= f1.std(); f2 = G(q.normal(size=(H * 2, W * 2)), 60); f2 /= f2.std(); a = np.zeros((H * 2, W * 2, 3), "f4"); a[:] = (228, 222, 190); a[f1 > -.2] = (190, 208, 158); a[f2 > 1.5] = (166, 198, 214)
hv = np.abs((f1 * 5) % 1 - .5) < .035; a[hv & (f2 <= 1.5)] *= .88; im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
for p, w, c in (([(0, 860), (420, 760), (900, 700), (1300, 420), (1800, 330)], 16, (176, 60, 44)), ([(900, 700), (980, 1000), (900, 1280)], 10, (196, 120, 60)), ([(900, 700), (700, 380), (760, 0)], 10, (196, 120, 60)), ([(420, 760), (300, 1000), (360, 1280)], 6, (90, 90, 90)), ([(1300, 420), (1420, 800), (1800, 980)], 6, (90, 90, 90))): d.line(p, fill=c, width=w, joint="curve")
for x, y in q.normal((900, 700), (90, 70), (60, 2)): d.rectangle((x, y, x + 12, y + 9), fill=(60, 56, 54))
for x, y, s in ((900, 610, "Björkåsa"), (360, 700, "Näs"), (1330, 360, "Kvarnby"), (1450, 860, "Södra Ed"), (700, 250, "Tallmon"), (940, 1130, "Hagen")): t(d, (x, y), s, "arialbd", 54)
for k, r in enumerate((200, 400, 620)): d.ellipse((900 - r, 700 - r, 900 + r, 700 + r), outline=(150, 40, 32), width=5)
for x, y in ((900, 700), (520, 520), (1240, 900), (1500, 360)): d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(178, 40, 32), outline=CREME, width=4)
d.rectangle((0, 0, W * 2 - 1, 90), fill=CREME); t(d, (30, 48), "UTRYCKNINGSOMRÅDE  5  10  15 min", "bahnschrift", 64, ank="lm"); in_("karta", im)
# whiteboard
im, d = ny(900, 560, (214, 216, 212)); hand = "segoepr" if Path("C:/Windows/Fonts/segoepr.ttf").exists() else "comic"
t(d, (60, 80), "Vecka 38", hand, 90, BLA, "lm"); d.line((60, 140, 1740, 140), fill=BLA, width=6)
for i, (a_, b_, c_) in enumerate((("Mån", "Kontroll luftpaket", "Lindh"), ("Tis", "Övning: rökdykning", "alla"), ("Ons", "Tvätta slang 42 mm", "Holm"), ("Tor", "Brandposter i Näs", "Ek"), ("Fre", "Tanka + provkör pump", "Nordin"))):
    y = 220 + i * 108; t(d, (60, y), a_, hand, 66, ROD, "lm"); t(d, (260, y), b_, hand, 62, MORK, "lm"); t(d, (1060, y), c_, hand, 62, GRON, "lm")
t(d, (60, 800), "Kaffet är slut!! /Sjöberg", hand, 66, BLA, "lm"); d.ellipse((1260, 620, 1700, 1040), outline=ROD, width=8); t(d, (1480, 780), "Fika", hand, 90, ROD); t(d, (1480, 900), "fre 14.00", hand, 70, ROD); in_("whiteboard", im)


def blad(n, rub, rader, w=300, h=424, c=PAPP, rc=ROD, fot=None, bildf=None):
    im, d = ny(w, h, c); d.rectangle((0, 0, w * 2, 120), fill=rc); t(d, (w, 62), rub, "bahnschrift", 76, CREME, mx=w * 2 - 50); y = 160
    if bildf: y = bildf(d, w, y)
    for r in rader: t(d, (36, y + 26), r, "arial", 36, ank="lm", mx=w * 2 - 70); y += 56
    if fot: t(d, (w, h * 2 - 46), fot, "arialbd", 38, rc, mx=w * 2 - 50)
    in_(n, im)


def larmbild(d, w, y): d.ellipse((w - 130, y, w + 130, y + 260), fill=(206, 200, 184), outline=GRA, width=8); d.ellipse((w - 26, y + 104, w + 26, y + 156), fill=ROD); [d.arc((w - r, y + 130 - r, w + r, y + 130 + r), -50, 50, fill=ROD, width=10) for r in (170, 210, 250)]; return y + 290
def tabell(d, w, y):
    for i in range(9): d.line((36, y + i * 58, w * 2 - 36, y + i * 58), fill=GRA, width=3)
    for i, x in enumerate(np.linspace(36, w * 2 - 36, 6)): d.line((x, y, x, y + 464), fill=GRA, width=3)
    for i in range(8):
        for j in range(5): t(d, (36 + (w * 2 - 72) / 5 * (j + .5), y + 29 + i * 58), ("Vecka A B C D".split()[j] if not i else str(37 + i) if not j else ("Jour" if (i + j) % 4 == 0 else "Ledig" if (i + j) % 4 == 2 else "Dag")), "arialbd" if not i else "arial", 28)
    return y + 490


blad("p_varnare", "Fungerar varnaren?", ["Tryck på knappen en gång", "i månaden. Byt batteri", "första advent."], bildf=larmbild, fot="Björkåsa räddningsvärn")
blad("p_schema", "Jourlista hösten", ["Byten: skriv i pärmen.", "Lindh ansvarar v 37-40"], rc=BLA, bildf=tabell)
blad("p_luft", "Andningsskydd", ["1  Kontrollera trycket", "2  Prova masken tät", "3  Öppna ventilen helt", "4  Lyssna på varningen", "5  Skriv upp namn och tid", "", "Under 270 bar:", "byt flaska."], rc=GRON, fot="Används aldrig ensam")
blad("p_larm", "Vid larm", ["1  Kvittera i ledningsrummet", "2  Larmställ, hjälm, stövlar", "3  Port 1 öppnas av föraren", "4  Avfärd inom 5 minuter", "", "Återsamling vid flaggan."], fot="Spring inte i vagnhallen")
blad("p_slang", "Slangtvätt", ["Skölj direkt efter övning.", "Häng med mitten överst.", "Torktid cirka två dygn.", "Rulla dubbelt, märk smutsig", "slang med knut."], rc=BLA)
blad("p_oppet", "Öppet hus", ["Lördag 14 september", "kl 10 till 14", "", "Prova strålröret", "Titta på bilarna", "Korv och saft"], c=(226, 206, 150), fot="Alla barn är välkomna")
im, d = ny(300, 420, PAPP); t(d, (300, 70), "SEPTEMBER", "bahnschrift", 90, ROD); [t(d, (60 + k % 7 * 80, 180 + k // 7 * 110), str(k - 1) if 2 <= k <= 31 else "", "arialbd", 52, ROD if k % 7 == 6 else MORK) for k in range(35)]; [d.line((60 + k % 7 * 80 - 26, 180 + k // 7 * 110 - 24, 60 + k % 7 * 80 + 26, 180 + k // 7 * 110 + 24), fill=BLA, width=5) for k in range(2, 17)]; in_("kalender", im)
im, d = ny(200, 140, (40, 44, 46)); [d.rounded_rectangle((20 + i * 62, 20, 70 + i * 62, 60), 6, fill=c) for i, c in enumerate(((150, 40, 30), (190, 150, 50), (70, 120, 70), (120, 124, 122), (120, 124, 122), (120, 124, 122)))]; d.rectangle((20, 90, 250, 250), fill=(92, 112, 84)); [d.line((34, y, 34 + 180 * ((y * 7) % 5 + 3) / 8, y), fill=(26, 38, 24), width=8) for y in range(110, 245, 24)]; [d.ellipse((285 + i % 2 * 50, 95 + i // 2 * 52, 317 + i % 2 * 50, 127 + i // 2 * 52), fill=GRA) for i in range(6)]; in_("radio", im)
# pärmryggar och böcker
im, d = ny(480, 200, MORK); x = 0
for i, (c, s) in enumerate((((40, 60, 96), "Övning"), ((150, 40, 32), "Larm"), ((40, 60, 96), "Fordon"), ((62, 104, 70), "Slang"), ((190, 150, 60), "Objekt"), ((90, 92, 92), "Personal"), ((40, 60, 96), "Kartor"), ((150, 40, 32), "Rapport"), ((90, 92, 92), "Kvitton"), ((62, 104, 70), "Utbildn")) ):
    d.rectangle((x + 3, 6, x + 93, 399), fill=c); d.rectangle((x + 16, 60, x + 80, 290), fill=PAPP); l = Image.new("RGB", (230, 64), PAPP); t(ImageDraw.Draw(l), (115, 32), s, "arialbd", 44, mx=215); im.paste(l.rotate(90, expand=True), (x + 16, 60)); d.ellipse((x + 36, 320, x + 60, 344), outline=(20, 20, 20), width=5); x += 96
in_("parmar", im)


def vav(c, n=512, st=.10):
    y, x = np.mgrid[0:n, 0:n]; a = 1 + st * np.sin(x * np.pi / 2) * np.sin(y * np.pi / 2) + G(q.normal(size=(n, n)), 3, mode="wrap") * .22 + G(q.normal(size=(n, n)), 30, mode="wrap") * .9
    return (np.array(c, "f4") * a[..., None])


def tyg(n, a): B[n] = Image.fromarray(a.clip(0, 255).astype("uint8"))


a = vav((206, 198, 176)); x = np.arange(512); s = ((x // 32) % 8); a[:, s == 0] *= (.70, .42, .36); a[:, s == 3] *= (.50, .62, .74); a[:, s == 5] *= (.86, .80, .62); tyg("t_rand", a)
a = vav((196, 190, 168)); y, x = np.mgrid[0:512, 0:512]
for i in range(26):
    cx, cy, v = q.uniform(0, 512), q.uniform(0, 512), q.uniform(0, 3.14)
    for ox in (-512, 0, 512):
        for oy in (-512, 0, 512):
            u, w = (x - cx - ox) * np.cos(v) + (y - cy - oy) * np.sin(v), -(x - cx - ox) * np.sin(v) + (y - cy - oy) * np.cos(v); m = (u / 46) ** 2 + (w / (15 * (1.05 - np.clip(u, -46, 46) / 70))) ** 2 < 1; a[m] = np.array(((104, 124, 82), (150, 128, 66), (84, 106, 98))[i % 3]) * (.92 + .16 * (np.abs(w[m]) < 1.6))[:, None]
tyg("t_blad", a)
tyg("t_soffa", vav((74, 88, 100), st=.16)); tyg("t_handduk", vav((150, 158, 160), st=.2)); a = vav((56, 74, 96)); a[60:90] = (200, 196, 180); a[400:430] = (200, 196, 180); tyg("t_filt", a)
# reflexband och slang (vävd)
im = np.zeros((128, 512, 3), "f4"); im[:] = (196, 190, 50); im[34:94] = (176, 180, 180); im *= (1 + .10 * (np.indices((128, 512)).sum(0) % 8 < 3))[..., None]; tyg("reflex", im)
for n, c in (("s_vit", (196, 188, 166)), ("s_rod", (156, 52, 40)), ("s_gul", (196, 158, 58))):
    a = vav(c, 256, .16); a[:, 120:136] *= .72; a *= (1 - .25 * np.clip(G(q.normal(size=(256, 256)), 18) * 30, 0, 1))[..., None]; tyg(n, a)
for n, c, c2 in (("h_vit", (186, 178, 156), (96, 84, 70)), ("h_rod", (146, 54, 42), (188, 176, 150)), ("h_gul", (188, 152, 62), (60, 62, 64))):       # platt vävd slang: längs med x, rand längs mitten, fläckar av mark och vatten
    a = vav(c, 512, .20)[:128]; a[52:58] = a[52:58] * .25 + np.array(c2) * .75; a[70:76] = a[70:76] * .25 + np.array(c2) * .75; f = G(q.normal(size=(128, 512)), (14, 34), mode="wrap"); f /= f.std(); g = G(q.normal(size=(128, 512)), (3, 10), mode="wrap"); g /= g.std()
    a *= (1 - .10 * np.clip(f, 0, 2) - .05 * np.clip(g - .8, 0, 2))[..., None]; a[:6] *= .80; a[-6:] *= .80; tyg(n, a)
# packas i hyllor
S = 4096; A = np.zeros((S, S, 3), "f4") + 120; R = {}; x = y = hh = 0
for n, im in sorted(B.items(), key=lambda k: -k[1].size[1]):
    w, h = im.size
    if x + w + 8 > S: x, y, hh = 0, y + hh + 8, 0
    A[y:y + h, x:x + w] = np.asarray(im, "f4"); R[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S]; x += w + 8; hh = max(hh, h)
print("fyllt till", y + hh, "av", S)
H = 2048 if y + hh <= 2048 else S; k = S / H
A = A[:H]; R = {n: [a, 1 - (1 - b) * k, c, 1 - (1 - e) * k] for n, (a, b, c, e) in R.items()}
p = G(q.normal(size=(H, S)), 24); A = A * (.97 + .02 * p / p.std())[..., None]                                                          # blekt och lite ojämnt, aldrig rent vitt
Image.fromarray(np.dstack([A, np.full(A.shape[:2], .62 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Bst_Grafik_BCR.tif")
# larmställens tyg: tät mörk väv som får färgen av materialet
n = 1024; v = np.sin(np.arange(n) * np.pi / 4)[None] * np.sin(np.arange(n) * np.pi / 4)[:, None]; v = v + (((np.arange(n)[None] + np.arange(n)[:, None]) % 8) < 3) * .8; f = G(q.normal(size=(n, n)), (40, 14), mode="wrap"); f /= f.std(); s = G(q.normal(size=(n, n)), 50, mode="wrap"); s /= s.std()
a = 188 * (1 + v * .035 + f * .045 + s * .05); h = v * .4 + f * 1.4; dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; L = np.sqrt(dx * dx + dy * dy + 1)
Image.fromarray(np.dstack([a, a * .99, a * .97, np.full((n, n), 225)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Bst_Larm_BCR.tif"); Image.fromarray((np.dstack([-dx / L * .5 + .5, dy / L * .5 + .5, np.zeros((n, n)), np.ones((n, n))]) * 255).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Bst_Larm_NMO.tif")
FR = json.loads((ROOT / "tools/forskola/rutor.json").read_text())                                                                   # färgkartan och slitagedekalerna är förskolans
(HERE.parent / "rutor.json").write_text(json.dumps({**{k: v for k, v in FR.items() if k.startswith(("farg_", "slit_", "kruka_", "tyg_", "lek_"))}, **R}, indent=0)); Image.fromarray(A.clip(0, 255).astype("uint8")).resize((2000, 2000 * H // S)).save(ROOT / ".tmp/nyahus/a_grafik.jpg"); print(len(R), "rutor", A.shape)
