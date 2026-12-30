r"""Fyrarnas grafik.   python tools\nyahus\fyr\tex.py   -> .tmp\nyahus\in\SO_Fyr_Grafik_BCR.tif och fyr\rutor.json. Fyrarna, platserna, namnen och sjökortet är påhittade."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; UT = ROOT / ".tmp/nyahus/in"
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s); HAND = "segoepr"
VIT, SVART, BLA, PAPP, GUL, ROD, HAV, LAND, BLACK = (214, 209, 194), (40, 41, 42), (34, 58, 96), (212, 204, 184), (206, 170, 62), (150, 44, 34), (176, 194, 198), (206, 188, 140), (44, 54, 92)
B, q = {}, np.random.default_rng(24)


def ny(w, h, c=PAPP): im = Image.new("RGB", (w * 2, h * 2), c); return im, ImageDraw.Draw(im)
def in_(n, im, k=.5): B[n] = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
def t(d, xy, s, f, st, c=SVART, ank="mm", mx=None):
    while mx and d.textlength(s, F(f, st)) > mx: st -= 1
    d.text(xy, s, font=F(f, st), fill=c, anchor=ank)


for n, a, b in (("s_tarn", "TÄRNHOLMEN", "Fyren tänd 1874"), ("s_krak", "KRÅKSKÄR", "Fyren tänd 1891")):
    im, d = ny(560, 190, SVART if n == "s_tarn" else BLA); d.rounded_rectangle((12, 12, 1107, 367), 14, outline=VIT, width=6); t(d, (560, 150), a, "georgiab", 150, VIT, mx=980); t(d, (560, 290), b, "georgia", 66, VIT); in_(n, im)
for n, a in (("s_mask", "MÅSKLIPPAN"), ("s_lill", "LILLHÄLLAN")): im, d = ny(360, 84, VIT); d.rectangle((8, 8, 711, 159), outline=SVART, width=6); t(d, (360, 84), a, "arialbd", 92, mx=640); in_(n, im)
im, d = ny(300, 190, GUL); d.rounded_rectangle((9, 9, 590, 370), 14, outline=SVART, width=7); t(d, (300, 100), "Obehöriga äga", "arialbd", 66, mx=530); t(d, (300, 184), "ej tillträde", "arialbd", 66); t(d, (300, 290), "Fallrisk", "arialbd", 72, ROD); in_("s_obeh", im)
im, d = ny(300, 400, VIT); d.rectangle((0, 0, 599, 118), fill=BLA); t(d, (300, 60), "Välkommen upp!", "arialbd", 66, VIT, mx=540)                                      # öppettider
for i, s in enumerate(("Lördag och söndag", "11 till 15", "juni till augusti", "", "98 steg till toppen", "Håll barnen i handen", "Stäng dörren efter dig")): t(d, (300, 190 + i * 76), s, "arialbd" if i < 2 else "arial", 56 if i < 2 else 46, mx=540)
t(d, (300, 745), "Kråkskärs fyrvänner", "georgiai", 46); in_("s_oppet", im)

im, d = ny(560, 400, HAV); rs = np.random.default_rng(7)                                          # sjökort över en påhittad skärgård
def o(cx, cy, r, c, n=26, s=.28): v = np.linspace(0, 2 * np.pi, n, endpoint=False); k = 1 + s * np.sin(3 * v + rs.uniform(0, 6)) * .6 + s * np.sin(5 * v + rs.uniform(0, 6)) * .4 + rs.normal(0, .05, n); return [(cx + r * a * math.cos(b), cy + r * a * .75 * math.sin(b)) for a, b in zip(k, v)]
for x, y, r in ((120, 160, 210), (930, 640, 260), (540, 330, 80), (700, 210, 50), (420, 560, 60), (830, 330, 36), (300, 480, 30), (610, 620, 34)):
    st = rs.bit_generator.state; d.polygon(o(x, y, r * 1.42 + 16, None), fill=(196, 210, 210)); rs.bit_generator.state = st; d.polygon(o(x, y, r, None), fill=LAND, outline=(96, 84, 60))
for i in range(120): x, y = rs.integers(40, 1080), rs.integers(40, 760); p = im.getpixel((int(x), int(y))); p != LAND and t(d, (x, y), str(rs.integers(3, 48)), "ariali", 19, (92, 104, 112))
for x, y, s in ((540, 330, "Tärnholmen"), (700, 210, "Kråkskär"), (420, 560, "Måsklippan"), (830, 330, "Lillhällan"), (140, 150, "Björkön"), (930, 660, "Norrlandet")): t(d, (x, y + 34), s, "georgiai", 30); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ROD); d.polygon([(x, y), (x + 34, y - 26), (x + 44, y - 10)], fill=(150, 70, 120))
for a in range(0, 1120, 160): d.line((a, 0, a, 799), fill=(140, 156, 160), width=1); d.line((0, a, 1119, a), fill=(140, 156, 160), width=1)
d.line((70, 700, 480, 470, 660, 380, 1080, 150), fill=(120, 60, 110), width=3); d.rectangle((10, 10, 1109, 789), outline=SVART, width=5); d.rectangle((760, 26, 1094, 112), fill=PAPP, outline=SVART, width=3); t(d, (927, 56), "SJÖKORT 214", "arialbd", 36); t(d, (927, 92), "Björkö skärgård", "arial", 28); in_("sjokort", im)

im, d = ny(420, 290, (220, 213, 194)); d.line((420, 0, 420, 580), fill=(150, 144, 130), width=4); t(d, (210, 40), "Fyrjournal", "georgiab", 44)
for s_ in (0, 420): [d.line((s_ + 24, 110 + i * 44, s_ + 396, 110 + i * 44), fill=(150, 170, 186), width=2) for i in range(11)]
for i, s in enumerate(("2/10 SV 7 m/s, klart", "3/10 Lampa provad, ua", "5/10 Dimma till kl 10", "6/10 Bytt batteri 2", "9/10 V 14 m/s, regn", "10/10 Putsat linsen", "12/10 NV 9 m/s", "15/10 Oljat gångjärn")): t(d, (30, 92 + i * 44), s, HAND, 27, BLACK, "lm", 370)
for i, s in enumerate(("18/10 Kuling 17 m/s", "19/10 Ruta kollad, tät", "22/10 Lugnt, sikt god")): t(d, (450, 92 + i * 44), s, HAND, 27, BLACK, "lm", 370)
in_("journal", im)
im, d = ny(420, 290, (220, 213, 194)); d.line((420, 0, 420, 580), fill=(150, 144, 130), width=4); t(d, (210, 40), "Gästbok", "georgiab", 44)
for i, (s, c) in enumerate((("Vilken utsikt! Familjen Lind", BLACK), ("98 steg, vi räknade 97 :)", ROD), ("Tack för kaffet! Siv & Olle", BLACK), ("Blåste rejält idag. Nils", SVART), ("Jag såg en säl! Elsa 7 år", (40, 90, 60)))): t(d, (30, 120 + i * 88), s, HAND, 31, c, "lm", 380)
for i, (s, c) in enumerate((("Hit kommer vi igen. Åsa", SVART), ("Bästa fyren på kusten!", BLACK), ("Hälsn. scoutkåren", (40, 90, 60)))): t(d, (450, 100 + i * 96), s, HAND, 31, c, "lm", 370)
in_("gastbok", im)

im, d = ny(200, 200, (120, 84, 44)); d.ellipse((14, 14, 385, 385), fill=(190, 150, 70)); d.ellipse((36, 36, 363, 363), fill=VIT)                                              # barometer
for i in range(31): v = math.radians(225 - i * 9); a, b, r = math.cos(v), -math.sin(v), 124 if i % 5 else 112; d.line((200 + 142 * a, 200 + 142 * b, 200 + r * a, 200 + r * b), fill=SVART, width=4)
for s, v in (("STORM", 200), ("REGN", 145), ("VACKERT", 40), ("TORRT", -20)): t(d, (200 + 84 * math.cos(math.radians(v)), 200 - 84 * math.sin(math.radians(v))), s, "arialbd", 20)
v = math.radians(72); d.line((200 - 40 * math.cos(v), 200 + 40 * math.sin(v), 200 + 122 * math.cos(v), 200 - 122 * math.sin(v)), fill=SVART, width=7); d.ellipse((186, 186, 214, 214), fill=(150, 116, 50)); in_("barometer", im)


def foto(n, w, h, rita, text=None):
    """Gammalt svartvitt foto, tecknat och suddat."""
    im = Image.new("L", (w * 2, h * 2), 176); d = ImageDraw.Draw(im)
    for y in range(h * 2): d.line((0, y, w * 2, y), fill=int(188 - 26 * y / h / 2))
    rita(d, w * 2, h * 2); a = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), "f4"); a = a + G(q.normal(size=a.shape), 1.1) * 14; yy, xx = np.mgrid[:h * 2, :w * 2]; a *= 1 - .28 * (((xx / w - 1) ** 2 + (yy / h - 1) ** 2) / 2); c = np.stack([a * 1.0, a * .93, a * .80], -1).clip(24, 214).astype("uint8")
    u = Image.new("RGB", (w * 2 + 40, h * 2 + (90 if text else 40)), (212, 204, 184)); u.paste(Image.fromarray(c), (20, 20)); text and t(ImageDraw.Draw(u), (w + 20, h * 2 + 54), text, "georgiai", 34, mx=w * 2 - 10); in_(n, u)


FARG = ((196, 190, 172), SVART, ROD, (92, 40, 34), ROD)
def klippor(d, w, h, y, m=58): d.polygon([(0, h), (0, y + 20)] + [(x, y + 26 * math.sin(x / 47) + 12 * math.sin(x / 13)) for x in range(0, w + 20, 14)] + [(w, h)], fill=m)
def torn(d, x, y, r, H, band, c=(206, 48, 40, 70, 34)): d.polygon([(x - r, y), (x + r, y), (x + r * .68, y - H), (x - r * .68, y - H)], fill=c[0]); band and d.polygon([(x - r * .87, y - H * .40), (x + r * .87, y - H * .40), (x + r * .79, y - H * .68), (x - r * .79, y - H * .68)], fill=c[1]); d.rectangle((x - r, y - H - 9, x + r, y - H), fill=c[2]); d.rectangle((x - r * .5, y - H - 58, x + r * .5, y - H - 9), fill=c[3]); d.polygon([(x - r * .62, y - H - 58), (x + r * .62, y - H - 58), (x, y - H - 98)], fill=c[4])
def gubbe(d, x, y, s, m=44): d.ellipse((x - 9 * s, y - 96 * s, x + 9 * s, y - 74 * s), fill=140); d.rectangle((x - 10 * s, y - 101 * s, x + 10 * s, y - 92 * s), fill=26); d.rounded_rectangle((x - 17 * s, y - 74 * s, x + 17 * s, y - 30 * s), 8, fill=m); d.rectangle((x - 13 * s, y - 32 * s, x - 2 * s, y), fill=m - 12); d.rectangle((x + 2 * s, y - 32 * s, x + 13 * s, y), fill=m - 12)
def b1(d, w, h): d.rectangle((0, h * .62, w, h), fill=120); torn(d, w * .55, h * .74, 46, h * .48, True); klippor(d, w, h, h * .74); d.rectangle((w * .16, h * .62, w * .36, h * .75), fill=150); d.polygon([(w * .14, h * .62), (w * .38, h * .62), (w * .26, h * .52)], fill=60)
def b2(d, w, h): d.rectangle((0, 0, w, h * .8), fill=160); d.rectangle((w * .36, h * .12, w * .64, h * .84), fill=60); klippor(d, w, h, h * .84, 90); [gubbe(d, w * x, h * .93, s) for x, s in ((.2, 1.75), (.42, 1.9), (.66, 1.8), (.84, 1.5))]
def b3(d, w, h): d.rectangle((0, h * .5, w, h), fill=112); [d.line((0, h * (.55 + i * .06), w, h * (.55 + i * .06) + 8 * (-1) ** i), fill=138, width=4) for i in range(7)]; d.polygon([(w * .22, h * .66), (w * .80, h * .62), (w * .70, h * .78), (w * .30, h * .78)], fill=38); d.line((w * .5, h * .66, w * .5, h * .16), fill=30, width=8); d.polygon([(w * .52, h * .18), (w * .52, h * .58), (w * .76, h * .56)], fill=200); [gubbe(d, w * x, h * .70, 1.0) for x in (.36, .44)]
foto("foto1", 300, 210, b1, "Fyrplatsen omkring 1910"); foto("foto2", 210, 270, b2, "Fyrmästare Holm med folk"); foto("foto3", 270, 190, b3, "Lotsbåten kommer med post")
im, d = ny(330, 450, PAPP); t(d, (330, 60), "Ljuset på skäret", "georgiab", 66, BLA, mx=580); d.line((60, 104, 600, 104), fill=BLA, width=4)                                     # väggtavla om fyren
for i, s in enumerate(("Kråkskärs fyr tändes första", "gången hösten 1891. Lampan", "brann med fotogen till 1934", "då fyren fick elektriskt ljus.", "", "Fyrmästaren bodde här med", "familj, en ko och två getter.", "Sedan 1972 sköter fyren sig", "själv. Vi fyrvänner målar,", "lagar och håller öppet.")): t(d, (60, 150 + i * 46), s, "georgia", 36, ank="lm")
torn(d, 330, 850, 44, 150, False, FARG); in_("p_historia", im)
im, d = ny(330, 450, PAPP); t(d, (330, 60), "Fyren på Tärnholmen", "georgiab", 60, BLA, mx=580); d.line((60, 104, 600, 104), fill=BLA, width=4)
for i, s in enumerate(("Tornet murades sommaren", "1874 av folk från Björkön.", "Det svarta bandet målades", "1902 så att fyren syns även", "mot snö och ljus himmel.", "", "Här har sex fyrmästare", "bott. Den siste flyttade i", "land 1969. Nu sköts lyktan", "på distans och ses till", "två gånger om året.")): t(d, (60, 150 + i * 46), s, "georgia", 36, ank="lm")
torn(d, 330, 866, 40, 120, True); in_("p_historia_t", im)
for n, a, rad in (("p_karaktar", "Tärnholmens fyr", ("Vit blixt var 10:e sekund", "Höjd över havet 31 m", "Lysvidd 18 sjömil", "Reservlampa i lådan")), ("p_karaktar_s", "Kråkskärs fyr", ("Två vita blixtar var 15:e s", "Höjd över havet 24 m", "Lysvidd 14 sjömil", "Rör inte linsen")),
                  ("p_karaktar_o", "Måsklippans fyr", ("Röd blixt var 6:e sekund", "Höjd över havet 29 m", "Lysvidd 11 sjömil", "Batteri byts i maj")), ("p_karaktar_b", "Lillhällans fyr", ("Vit klipp var 3:e sekund", "Höjd över havet 12 m", "Lysvidd 6 sjömil", "Stäng luckan ordentligt"))):
    im, d = ny(260, 180, VIT); d.rectangle((6, 6, 513, 353), outline=SVART, width=4); t(d, (260, 50), a, "arialbd", 46, mx=470)
    for i, s in enumerate(rad): t(d, (34, 120 + i * 58), s, "arial", 38, ank="lm", mx=450)
    in_(n, im)
im, d = ny(120, 170, BLA); d.rectangle((0, 210, 239, 339), fill=(120, 150, 160)); torn(d, 120, 270, 26, 110, False, FARG); t(d, (120, 44), "Kråkskär", "georgiab", 44, VIT); in_("broschyr", im)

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
A = np.minimum(A, 214); Image.fromarray(np.dstack([A, np.full((S, S), .66 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Fyr_Grafik_BCR.tif"); Image.fromarray(A.clip(0, 255).astype("uint8")).save(ROOT / ".tmp/nyahus/a_fyr.jpg", quality=90)
(HERE / "rutor.json").write_text(json.dumps(R, indent=1)); print(len(R), "rutor", {n: round(b.size[0] / b.size[1], 3) for n, b in B.items()})
