r"""Verkstädernas grafik.   python tools\nyahus\verkstad\tex.py   -> .tmp\nyahus\in\SO_Verk_Grafik_BCR.tif och verkstad\rutor.json. Firmorna, namnen och varorna är påhittade."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; UT = ROOT / ".tmp/nyahus/in"
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s); HAND = "segoepr"
VIT, SVART, BLA, PAPP, GUL, ROD, HAV, LAND, BLACK = (214, 209, 194), (40, 41, 42), (34, 58, 96), (212, 204, 184), (206, 170, 62), (150, 44, 34), (176, 194, 198), (206, 188, 140), (44, 54, 92)
B, q = {}, np.random.default_rng(25)


def ny(w, h, c=PAPP): im = Image.new("RGB", (w * 2, h * 2), c); return im, ImageDraw.Draw(im)
def in_(n, im, k=.5): B[n] = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
def t(d, xy, s, f, st, c=SVART, ank="mm", mx=None):
    while mx and d.textlength(s, F(f, st)) > mx: st -= 1
    d.text(xy, s, font=F(f, st), fill=c, anchor=ank)


B_BLA, B_ROD, GRAS = (30, 58, 92), (150, 40, 30), (52, 84, 58)
im, d = ny(760, 150, (38, 66, 98)); d.rectangle((10, 10, 1509, 289), outline=VIT, width=7)                                                                   # skylt på verkstaden: däck och namn
for r, c in ((112, (28, 29, 30)), (70, (150, 152, 150)), (58, (92, 94, 94)), (20, (150, 152, 150))): d.ellipse((150 - r, 150 - r, 150 + r, 150 + r), fill=c)
for i in range(28): v = i * math.pi / 14; d.line((150 + 100 * math.cos(v), 150 + 100 * math.sin(v), 150 + 113 * math.cos(v + .05), 150 + 113 * math.sin(v + .05)), fill=(70, 72, 72), width=5)
for i in range(5): v = i * math.tau / 5; d.ellipse((150 + 38 * math.cos(v) - 7, 150 + 38 * math.sin(v) - 7, 150 + 38 * math.cos(v) + 7, 150 + 38 * math.sin(v) + 7), fill=SVART)
t(d, (890, 104), "LILLBERGA", "arialbd", 132, VIT, mx=1080); t(d, (890, 222), "BIL & DÄCK", "arialbd", 92, GUL, mx=1080); in_("s_lillb", im, .5)
im, d = ny(760, 130, (212, 204, 184)); d.rectangle((9, 9, 1510, 250), outline=GRAS, width=8); t(d, (760, 100), "Storängens Mekaniska", "georgiab", 122, GRAS, mx=1380); t(d, (760, 200), "Svets  ·  Smide  ·  Reparationer", "georgia", 60, SVART); in_("s_storang", im, .5)
for n, a, c in (("s_kontor", "Kontor", (38, 66, 98)), ("s_hotell", "Däckhotell", (38, 66, 98))): im, d = ny(300, 74, c); d.rectangle((6, 6, 593, 141), outline=VIT, width=5); t(d, (300, 74), a, "arialbd", 84, VIT, mx=540); in_(n, im)
im, d = ny(250, 330, VIT); d.rectangle((0, 0, 499, 110), fill=(38, 66, 98)); t(d, (250, 56), "Öppet", "arialbd", 78, VIT)
for i, s in enumerate(("Måndag till torsdag", "7.00 till 16.30", "Fredag", "7.00 till 14.00", "Lunch 12 till 13", "", "Ring på klockan")): t(d, (250, 170 + i * 66), s, "arialbd" if i % 2 and i < 4 else "arial", 46)
in_("s_oppet", im)
im, d = ny(230, 230, VIT); d.ellipse((60, 20, 400, 360), outline=ROD, width=34); d.rounded_rectangle((120, 176, 300, 206), 6, fill=SVART); d.rectangle((306, 176, 340, 206), fill=(206, 110, 40)); d.line((112, 72, 348, 308), fill=ROD, width=32); t(d, (230, 410), "Rökning förbjuden", "arialbd", 46, mx=430); in_("s_rok", im)
im, d = ny(230, 230, (34, 70, 120)); d.ellipse((70, 16, 390, 336), fill=VIT); d.rounded_rectangle((110, 130, 222, 206), 26, fill=(34, 70, 120)); d.rounded_rectangle((238, 130, 350, 206), 26, fill=(34, 70, 120)); d.line((214, 160, 246, 160), fill=(34, 70, 120), width=14); d.line((84, 150, 112, 160), fill=(34, 70, 120), width=12); d.line((376, 150, 348, 160), fill=(34, 70, 120), width=12); t(d, (230, 400), "Använd skyddsglasögon", "arialbd", 40, VIT, mx=430); in_("s_glasogon", im)

im, d = ny(330, 450, PAPP); d.rectangle((0, 0, 659, 126), fill=(38, 66, 98)); t(d, (330, 64), "Prislista", "georgiab", 82, VIT)                                      # prislista
for i, (a, b) in enumerate((("Däckskifte", "250:-"), ("Balansering, per hjul", "95:-"), ("Oljebyte med filter", "590:-"), ("Bromskontroll", "350:-"), ("Avgasrör, byte", "från 900:-"), ("Hjulinställning", "750:-"), ("Däckhotell, säsong", "495:-"), ("Felsökning, timme", "640:-"))): y = 190 + i * 74; t(d, (40, y), a, "arial", 38, ank="lm", mx=400); t(d, (620, y), b, "arialbd", 38, ank="rm"); d.line((40, y + 32, 620, y + 32), fill=(160, 152, 134), width=2)
t(d, (330, 820), "Moms ingår. Fråga oss först!", "ariali", 38); in_("p_pris", im)
im, d = ny(330, 450, (176, 194, 198)); d.polygon([(0, 520), (160, 380), (300, 470), (460, 340), (659, 470), (659, 899), (0, 899)], fill=(212, 210, 200)); d.polygon([(270, 899), (330, 470), (350, 470), (560, 899)], fill=(110, 112, 114))                            # affisch vinterdäck
for x, y, h_ in ((60, 560, 190), (150, 500, 130), (560, 520, 180), (630, 600, 230), (470, 470, 90)): d.polygon([(x, y - h_), (x - h_ * .3, y), (x + h_ * .3, y)], fill=(48, 74, 58)); d.polygon([(x, y - h_), (x - h_ * .12, y - h_ * .6), (x + h_ * .1, y - h_ * .62)], fill=(208, 208, 200))
for r, c in ((170, (32, 33, 34)), (104, (156, 158, 156)), (88, (100, 102, 102)), (30, (156, 158, 156))): d.ellipse((200 - r, 690 - r, 200 + r, 690 + r), fill=c)
for i in range(36): v = i * math.pi / 18; d.line((200 + 150 * math.cos(v), 690 + 150 * math.sin(v), 200 + 171 * math.cos(v + .06), 690 + 171 * math.sin(v + .06)), fill=(84, 86, 86), width=8)
t(d, (330, 80), "Snart halt?", "arialbd", 96, B_BLA, mx=600); t(d, (330, 170), "Byt till vinterdäck i tid", "arialbd", 50, B_BLA, mx=600); in_("p_vinter", im)
im, d = ny(300, 420, VIT); d.rectangle((0, 0, 599, 400), fill=(120, 150, 160)); d.polygon([(0, 400), (0, 260), (200, 170), (360, 260), (599, 150), (599, 400)], fill=(74, 100, 74)); d.rounded_rectangle((150, 270, 470, 350), 24, fill=ROD); d.polygon([(210, 270), (260, 210), (380, 210), (430, 270)], fill=ROD); d.polygon([(226, 268), (266, 222), (312, 222), (312, 268)], fill=(190, 204, 206)); d.polygon([(324, 268), (324, 222), (374, 222), (412, 268)], fill=(190, 204, 206)); [d.ellipse((x - 34, 316, x + 34, 384), fill=(30, 31, 32)) for x in (216, 402)]
t(d, (300, 446), "NOVEMBER", "arialbd", 58, ROD)
for i, s in enumerate("MTOTFLS"): t(d, (66 + i * 78, 508), s, "arialbd", 34, SVART if i < 6 else ROD)
for k in range(30): i = (k + 5) % 7; t(d, (66 + i * 78, 562 + (k + 5) // 7 * 52), str(k + 1), "arial", 34, SVART if i < 6 else ROD)
d.ellipse((112, 700, 180, 758), outline=B_BLA, width=5); in_("p_kalender", im)
im, d = ny(330, 230, (54, 84, 116)); W_ = (204, 212, 210)                                                                                                    # ritning på en axel
for a in range(0, 660, 33): d.line((a, 0, a, 459), fill=(64, 94, 126)); d.line((0, a, 659, a), fill=(64, 94, 126))
for x0, x1, h_ in ((60, 170, 34), (170, 330, 56), (330, 460, 78), (460, 600, 42)): d.rectangle((x0, 210 - h_, x1, 210 + h_), outline=W_, width=4)
d.line((30, 210, 630, 210), fill=W_, width=2); d.line((60, 340, 600, 340), fill=W_, width=2); t(d, (330, 322), "540", "arial", 30, W_); [d.line((x, 326, x, 354), fill=W_, width=2) for x in (60, 170, 330, 460, 600)]; t(d, (500, 420), "Axel, vedkap   1:5", "arial", 32, W_); t(d, (110, 40), "Ritn. 37", "arialbd", 34, W_); in_("p_ritning", im)
for namn, rader in (("p_order", (("Kund", "Lind"), ("Bil", "röd kombi"), ("Mätare", "184 300"), ("Jobb", "avgasrör"), ("", "bromsar bak"), ("", "däckskifte"), ("Klar", "torsdag"))), ("p_order2", (("Kund", "Åkerman"), ("Bil", "vit skåpbil"), ("Mätare", "97 650"), ("Jobb", "olja, filter"), ("", "ny kilrem"), ("", ""), ("Klar", "13 nov"))), ("p_order3", (("Kund", "Berg"), ("Bil", "traktor"), ("Mätare", "4 120 h"), ("Jobb", "startar ej"), ("", "byt batteri"), ("", "laddar? kolla"), ("Klar", "ring först")))):
  im, d = ny(210, 290, (222, 216, 196)); t(d, (210, 44), "Arbetsorder", "arialbd", 50)                                                                                     # arbetsorder
  for i, (a, b) in enumerate(rader): y = 112 + i * 62; t(d, (24, y), a, "arial", 32, ank="lm"); d.line((150, y + 22, 396, y + 22), fill=(130, 128, 118), width=2); t(d, (158, y), b, HAND, 34, BLACK, "lm", 240)
  in_(namn, im)
KUND = ("Lind", "Holm", "Åkerman", "Berg", "Norén", "Ek", "Wallin", "Sund", "Dahl", "Hedman", "Nyström", "Falk", "Ström", "Öberg", "Lundin", "Viklund", "Backe", "Sjögren", "Granat", "Moberg", "Hägg", "Rosén", "Björk", "Edin", "Fors", "Kvist", "Lång", "Nord", "Palm", "Rask", "Sandin", "Törn", "Uddén", "Vall", "Westin", "Zander", "Alm", "Bohm", "Ceder", "Dalin", "Engman", "Frisk", "Glad", "Hult", "Isaks", "Jonasson", "Karlberg", "Ljung")
for r in range(4):
    im, d = ny(130, 40, (214, 208, 190)); d.rectangle((0, 0, 259, 79), outline=(120, 116, 104), width=3); t(d, (130, 41), f"Hylla {'ABCD'[r]}", "arialbd", 52, B_BLA); in_("hylla_" + "ABCD"[r], im)
    for j in range(14): im, d = ny(62, 31, ((218, 212, 194), (214, 204, 170), (206, 208, 200))[(j * 5 + r) % 3]); t(d, (8, 20), f"{'ABCD'[r]}{j + 1}", "arialbd", 26, SVART, "lm"); t(d, (116, 21), ("vinter", "sommar")[(j + r) % 5 == 0], "arial", 15, (90, 88, 80), "rm"); t(d, (62, 46), KUND[(r * 14 + j) % len(KUND)], HAND, 27, BLACK, mx=112); in_(f"lapp_{'ABCD'[r]}{j}", im)
im, d = ny(300, 210, PAPP); d.line((300, 0, 300, 419), fill=(150, 144, 130), width=4)
for i, s in enumerate(("Mån", "8 Lind avgasrör", "10 Holm däck", "13 Åkerman olja", "Tis", "8 traktor, Berg", "12 Norén broms", "15 släpkärra")): t(d, (22, 34 + i * 50), s, HAND if s[0] in "18" else "arialbd", 28, BLACK if s[0] in "18" else SVART, "lm", 260)
for i, s in enumerate(("Ons", "8 besiktning x2", "13 Ek däck", "Tor", "9 Wallin fjäder", "14 städa pannrum")): t(d, (322, 34 + i * 50), s, HAND if s[0] in "189" else "arialbd", 28, BLACK if s[0] in "189" else SVART, "lm", 260)
in_("bokning", im)
for n, a, b, c, c2 in (("e_motor", "MOTOROLJA", "10W-40", (150, 40, 30), VIT), ("e_spolar", "SPOLAR", "VÄTSKA", (44, 90, 140), VIT), ("e_fett", "FETT", "Universal", (206, 170, 62), SVART), ("e_kylar", "KYLAR", "GLYKOL", (56, 104, 70), VIT)): im, d = ny(120, 130, c); d.rectangle((8, 8, 231, 251), outline=c2, width=5); t(d, (120, 90), a, "arialbd", 46, c2, mx=200); t(d, (120, 170), b, "arialbd", 44, c2, mx=200); in_(n, im)
for n, a in (("r_1", "LBK 417"), ("r_2", "HÄS 083")): im, d = ny(260, 58, VIT); d.rounded_rectangle((4, 4, 515, 111), 12, outline=SVART, width=6); t(d, (260, 60), a, "arialbd", 96, SVART, mx=440); in_(n, im)                    # gamla plåtar på väggen
im, d = ny(300, 200, (212, 204, 184)); d.rectangle((0, 0, 599, 76), fill=B_ROD); t(d, (300, 40), "Första hjälpen vid ögonskada", "arialbd", 38, VIT, mx=560)
for i, s in enumerate(("1. Skölj genast med vatten", "2. Håll ögat öppet", "3. Skölj i minst 15 minuter", "4. Åk till vårdcentralen")): t(d, (36, 130 + i * 66), s, "arial", 38, ank="lm", mx=530)
in_("p_oga", im)

S = 1024; R = {}; rs = np.random.default_rng(3)
def packa(namn):
    L = {}
    for n in namn:
        w, h = B[n].size; V = list(L.values()); fri = lambda x, y: x + w <= S and all(x >= c or x + w + 6 <= a or y >= d_ or y + h + 6 <= b for a, b, c, d_ in V)
        y, x = min((y, x) for x in {0, *(v[2] for v in V)} for y in {0, *(v[3] for v in V)} if fri(x, y)); L[n] = (x, y, x + w + 6, y + h + 6)
    return L, max(v[3] for v in L.values()) - 6
yta = sum(b.size[0] * b.size[1] for b in B.values()); k = (S * S * .80 / yta) ** .5; print("skala", round(k, 2)); B = {n: b.resize((round(b.size[0] * k), round(b.size[1] * k)), Image.LANCZOS) for n, b in B.items()}
LAGE, hh = packa(sorted(B, key=lambda n: -B[n].size[1]))
for i in range(4000):
    if hh <= S: break
    L_, h_ = packa(sorted(B, key=lambda n: -(B[n].size[1] + B[n].size[0] * .3) * rs.uniform(.6, 1.4)))
    if h_ < hh: LAGE, hh = L_, h_
print("höjd", hh); assert hh <= S, hh
A = np.zeros((S, S, 3), "f4") + 120
for n, im in B.items():
    (x, y), (w, h) = LAGE[n][:2], im.size; a = np.asarray(im, "f4"); br = G(q.normal(size=(h, w)), 14); fl = np.clip(G(q.normal(size=(h, w)), 26) * 60 - .5, 0, 1); a = a * (1 + br / br.std() * .03 - .10 * fl)[..., None] * (.985, .965, .91); A[y:y + h, x:x + w] = a; R[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S]
# läggs i en ledig yta efteråt, så att de andra bilderna inte flyttas och modellerna slipper byggas om
im, d = ny(120, 130, (208, 204, 190)); d.rectangle((0, 0, 239, 84), fill=(36, 62, 104)); t(d, (120, 43), "BATTERI", "arialbd", 50, VIT, mx=210); t(d, (120, 134), "12 V  60 Ah", "arialbd", 38, mx=200); t(d, (120, 184), "Laddat 3/11", HAND, 32, BLACK, mx=200); t(d, (52, 232), "–", "arialbd", 50); t(d, (188, 230), "+", "arialbd", 50, B_ROD)
for f in np.arange(1, .4, -.04):                                                     # största storlek som får plats
    w, h = round(120 * k * f), round(130 * k * f); upp = np.ones((S, S), bool)
    for n in B: (x, y), (bw, bh) = LAGE[n][:2], B[n].size; upp[max(y - h - 6, 0):y + bh + 6, max(x - w - 6, 0):x + bw + 6] = False
    upp[S - h:] = False; upp[:, S - w:] = False
    if upp.any(): break
print("batteri", w, h); im = im.resize((w, h), Image.LANCZOS); y, x = np.argwhere(upp)[0]; A[y:y + h, x:x + w] = np.asarray(im, "f4") * (.95, .93, .87) * (1 + G(q.normal(size=(h, w)), 9) * .5)[..., None]; R["e_batteri"] = [(x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S]
A = np.minimum(A, 214); Image.fromarray(np.dstack([A, np.full((S, S), .66 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Verk_Grafik_BCR.tif"); Image.fromarray(A.clip(0, 255).astype("uint8")).save(ROOT / ".tmp/nyahus/a_verk.jpg", quality=90)
(HERE / "rutor.json").write_text(json.dumps(R, indent=1)); print(len(R), "rutor", {n: round(b.size[0] / b.size[1], 3) for n, b in B.items()})

# Storängens rum: spelets färgkarta har en brun bröstning inbakad. Skuggorna behålls, färgen tas bort.
import sys; sys.path.insert(0, str(HERE.parent)); import spelmat  # noqa: E401,E402
M = np.asarray(Image.open(spelmat.edds("Assets/Structures/Industrial/Houses/Workshop_02/Data/workshop_02_interior_MCR.edds"))).astype(float); F = M[..., :3]; brun = np.clip((F.max(2) - F.min(2) - 8) / 14, 0, 1)
L = F @ (.299, .587, .114); L = np.minimum(L * (1 + brun * .48), 140); Image.fromarray(np.dstack([L, L, L, M[..., 3]]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Verk_Rum_MCR.tif")
