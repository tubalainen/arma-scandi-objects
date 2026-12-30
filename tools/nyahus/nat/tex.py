r"""Transformatorstationernas grafik.   python tools\nyahus\nat\tex.py   -> .tmp\nyahus\in\SO_Nat_Grafik_BCR.tif och nat\rutor.json. Elverket, orten och namnen är påhittade."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; UT = ROOT / ".tmp/nyahus/in"
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s); HAND = "segoepr"
CREME, GRON, BLA, MORK, PAPP, GUL, ROD = (222, 215, 196), (36, 64, 50), (34, 58, 106), (38, 39, 40), (216, 211, 196), (214, 168, 44), (158, 42, 34)
B, q = {}, np.random.default_rng(21)


def ny(w, h, c=PAPP): im = Image.new("RGB", (w * 2, h * 2), c); return im, ImageDraw.Draw(im)
def in_(n, im, k=.5): B[n] = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
def t(d, xy, s, f, st, c=MORK, ank="mm", mx=None):
    while mx and d.textlength(s, F(f, st)) > mx: st -= 1
    d.text(xy, s, font=F(f, st), fill=c, anchor=ank)
def blixt(d, x, y, s, c=MORK): d.polygon([(x + s * a, y + s * b) for a, b in ((.10, -.50), (-.20, .06), (-.02, .04), (-.12, .50), (.22, -.12), (.03, -.09))], fill=c)


im, d = ny(260, 230, GUL); d.rectangle((0, 0, 519, 459), fill=(188, 184, 172)); d.polygon([(260, 14), (506, 444), (14, 444)], fill=MORK); d.polygon([(260, 60), (464, 420), (56, 420)], fill=GUL); blixt(d, 260, 290, 230); in_("s_blixt", im, .45)
im, d = ny(400, 190, GUL); d.rounded_rectangle((10, 10, 789, 369), 18, outline=MORK, width=9); blixt(d, 110, 190, 250); t(d, (475, 130), "HÖGSPÄNNING", "arialbd", 90, mx=560); t(d, (475, 260), "LIVSFARA", "arialbd", 100, ROD, mx=560); in_("s_fara", im)
im, d = ny(400, 130, CREME); d.rounded_rectangle((8, 8, 791, 251), 14, outline=MORK, width=6); t(d, (400, 90), "Obehöriga äga", "arialbd", 76); t(d, (400, 176), "ej tillträde", "arialbd", 76); in_("s_obehorig", im)
for n, a, b in (("s_t214", "T 214", "Kvarnbacken"), ("s_t087", "T 087", "Sågen"), ("s_stv1", "Ställverk 1", "Björkåsa Södra"), ("s_stv2", "Ställverk 2", "Björkåsa Norra")):
    im, d = ny(400, 220, GRON); d.rounded_rectangle((10, 10, 789, 429), 16, outline=CREME, width=6); t(d, (400, 90), "Björkåsa Elverk", "arialbd", 62, CREME); d.line((120, 142, 680, 142), fill=CREME, width=4); t(d, (400, 228), a, "arialbd", 110, CREME, mx=700); t(d, (400, 346), b, "arialbd", 74, CREME, mx=700); in_(n, im)
im, d = ny(1400, 170, GRON); d.rectangle((14, 14, 2785, 325), outline=CREME, width=6); t(d, (1400, 170), "BJÖRKÅSA ELVERK", "arialbd", 220, CREME, mx=2500); blixt(d, 170, 170, 230, CREME); blixt(d, 2630, 170, 230, CREME); in_("s_elverk", im, .44)
for i in range(1, 7): im, d = ny(130, 90, CREME); d.rounded_rectangle((6, 6, 253, 173), 12, outline=MORK, width=5); t(d, (130, 90), f"Fack {i}", "arialbd", 62); in_(f"f{i}", im)
for i in (1, 2): im, d = ny(150, 130, GUL); d.rounded_rectangle((6, 6, 293, 253), 12, outline=MORK, width=6); t(d, (150, 132), f"T{i}", "arialbd", 170); in_(f"t{i}", im)
im, d = ny(150, 210, (196, 60, 46)); d.ellipse((126, 14, 174, 62), fill=(120, 116, 106)); d.rectangle((20, 84, 279, 399), fill=CREME); [t(d, (150, 134 + i * 58), s, "arialbd", 44, ROD if i < 2 else MORK, mx=240) for i, s in enumerate(("FÅR EJ", "INKOPPLAS", "Arbete pågår", "Sign: L. Ek", "12/9"))]; in_("s_bricka", im)
im, d = ny(560, 400, PAPP); d.rectangle((10, 10, 1109, 789), outline=MORK, width=3); t(d, (560, 56), "Enlinjeschema, Björkåsa", "arialbd", 50)                                  # enlinjeschema
d.line((90, 210, 1030, 210), fill=ROD, width=9); d.line((90, 560, 1030, 560), fill=BLA, width=9); t(d, (96, 176), "40 kV", "arial", 36, ROD, "lm"); t(d, (96, 526), "10 kV", "arial", 36, BLA, "lm")
for x, n in ((330, "T1"), (780, "T2")):
    d.line((x, 210, x, 330), fill=ROD, width=5); d.rectangle((x - 16, 246, x + 16, 278), fill=PAPP, outline=ROD, width=5); d.ellipse((x - 36, 326, x + 36, 398), outline=ROD, width=5); d.ellipse((x - 36, 372, x + 36, 444), outline=BLA, width=5); d.line((x, 444, x, 560), fill=BLA, width=5); d.rectangle((x - 16, 486, x + 16, 518), fill=PAPP, outline=BLA, width=5); t(d, (x + 54, 386), n, "arialbd", 44, ank="lm")
for i, n in enumerate(("Såg", "Kyrkb.", "Skola", "Kvarn", "Norra", "Res.")): x = 160 + i * 160; d.line((x, 560, x, 700), fill=BLA, width=5); d.rectangle((x - 14, 606, x + 14, 634), fill=PAPP, outline=BLA, width=4); d.polygon([(x - 14, 696), (x + 14, 696), (x, 722)], fill=BLA); t(d, (x, 750), n, "arial", 34)
in_("schema", im)
im, d = ny(300, 420, PAPP); d.rectangle((0, 0, 599, 110), fill=GRON); t(d, (300, 56), "Vid elolycka", "arialbd", 72, CREME)
for i, (a, b) in enumerate((("1", "Bryt strömmen"), ("2", "Rör inte den skadade"), ("", "innan strömmen är bruten"), ("3", "Larma 112"), ("4", "Hjärt-lungräddning"), ("5", "Stanna kvar tills"), ("", "hjälpen kommer"))):
    y = 172 + i * 78
    if a: d.ellipse((34, y - 28, 90, y + 28), fill=ROD); t(d, (62, y), a, "arialbd", 42, CREME)
    t(d, (112, y), b, "arial", 44, ank="lm", mx=460)
t(d, (300, 780), "Anslås väl synligt", "ariali", 34); in_("p_elolycka", im)
im, d = ny(420, 300, (224, 219, 204)); d.line((420, 0, 420, 600), fill=(150, 144, 130), width=4); t(d, (210, 40), "Driftjournal", "georgiab", 44)                                      # uppslagen journal
for s_ in (0, 420):
    for i in range(11): y = 92 + i * 44; d.line((s_ + 24, y + 18, s_ + 396, y + 18), fill=(150, 170, 186), width=2)
for i, s in enumerate(("3/9  Avläst, 412 A, u.a.", "5/9  Bytt säkr. fack 3", "8/9  Oljenivå T1 ok", "9/9  Avläst, 398 A", "12/9 Fack 4 frånslaget", "12/9 Fack 4 till 15.10", "15/9 Avläst, 405 A", "16/9 Fläkt smord")): t(d, (30, 92 + i * 44), s, HAND, 27, (40, 52, 92), "lm", 370)
for i, s in enumerate(("18/9 Avläst, 420 A", "19/9 Åska, inga utlösn.", "22/9 Avläst, 401 A")): t(d, (450, 92 + i * 44), s, HAND, 27, (40, 52, 92), "lm", 370)
in_("journal", im)
im, d = ny(260, 360, PAPP); t(d, (260, 50), "Jourschema elverket", "arialbd", 44, mx=480)
for i, (a, b) in enumerate((("v 36", "Ek"), ("v 37", "Sandin"), ("v 38", "Norell"), ("v 39", "Ek"), ("v 40", "Åberg"), ("v 41", "Sandin"), ("v 42", "Norell"))): y = 130 + i * 72; d.rectangle((40, y - 32, 480, y + 36), outline=(120, 118, 108), width=2); t(d, (60, y), a, "arial", 40, ank="lm"); t(d, (220, y), b, HAND, 40, (40, 52, 92), "lm")
t(d, (260, 670), "Byte görs på måndagar", "ariali", 34); in_("p_jour", im)
SEDEL = {"p_koppling": ("Fack:  4", "Från:  12/9  08.20", "Jordat:  ja", "Provat:  ja", "Till:  12/9  15.10", "Sign:  L. Ek"), "p_koppling_t": ("Station:  T 214", "Från:  3/6  09.05", "Jordat:  ja", "Bytt säkring", "Till:  3/6  10.40", "Sign:  Sandin"), "p_koppling_r": ("Station:  T 087", "Från:  21/8  13.15", "Jordat:  ja", "Kvistat linje", "Till:  21/8  15.50", "Sign:  Norell")}
for namn, rader in SEDEL.items():
  im, d = ny(260, 360, (222, 214, 190)); t(d, (260, 56), "Kopplingssedel", "arialbd", 50)
  for i, s in enumerate(rader): y = 150 + i * 88; d.line((40, y + 30, 480, y + 30), fill=(130, 124, 108), width=2); t(d, (50, y), s, HAND, 38, (40, 52, 92), "lm", 420)
  in_(namn, im)
for namn, lage in (("instr", 6.2), ("instr_b", 3.4), ("instr_c", 0.3)):
    im, d = ny(300, 300, (206, 201, 186)); d.ellipse((20, 20, 579, 579), fill=CREME, outline=MORK, width=10)                                                                      # visarinstrument
    for i in range(11): v = np.radians(215 - i * 25); a, b = np.cos(v), -np.sin(v); d.line((300 + 235 * a, 320 + 235 * b, 300 + (190 if i % 5 else 172) * a, 320 + (190 if i % 5 else 172) * b), fill=MORK, width=9)
    v = np.radians(215 - lage * 25); d.line((300, 320, 300 + 205 * np.cos(v), 320 - 205 * np.sin(v)), fill=ROD, width=10); d.ellipse((276, 296, 324, 344), fill=MORK); t(d, (300, 460), "A", "arialbd", 84); in_(namn, im, .35)
S = 2048; A = np.zeros((S // 2, S, 3), "f4") + 120; R = {}


def packa(namn):
    L = {}
    for n in namn:
        w, h = B[n].size; V = list(L.values()); fri = lambda x, y: x + w <= S and all(x >= c or x + w + 6 <= a or y >= d or y + h + 6 <= b for a, b, c, d in V)
        y, x = min((y, x) for x in {0, *(v[2] for v in V)} for y in {0, *(v[3] for v in V)} if fri(x, y)); L[n] = (x, y, x + w + 6, y + h + 6)
    return L, max(v[3] for v in L.values()) - 6


rs = np.random.default_rng(3); NAMN = sorted(B, key=lambda n: -B[n].size[1]); LAGE, hh = packa(NAMN)
for i in range(3000):                                                                                   # tätaste av många ordningar
    if hh <= S // 2: break
    L_, h_ = packa(sorted(B, key=lambda n: -(B[n].size[1] + B[n].size[0] * .3) * rs.uniform(.6, 1.4)))
    if h_ < hh: LAGE, hh = L_, h_
print("höjd", hh); assert hh <= S // 2, hh
for n, im in B.items():
    (x, y), (w, h) = LAGE[n][:2], im.size
    a = np.asarray(im, "f4"); br = G(q.normal(size=(h, w)), 14); a = a * (1 + br / br.std() * .025)[..., None] * (.985, .97, .93); A[y:y + h, x:x + w] = a; R[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) * 2 / S, (x + w - 1.5) / S, 1 - (y + 1.5) * 2 / S]
A = np.minimum(A, 226); Image.fromarray(np.dstack([A, np.full((S // 2, S), .62 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Nat_Grafik_BCR.tif"); Image.fromarray(A.clip(0, 255).astype("uint8")).save(ROOT / ".tmp/nyahus/a_nat.jpg", quality=88)
(HERE / "rutor.json").write_text(json.dumps(R, indent=1)); print(len(R), "rutor, fyllt till", hh)

# trådnät: 40 mm rutor, 3 mm tråd, 0,4 m per upprepning; alfan i egen fil
n = 512; y, x = np.mgrid[:n, :n]; st = n / 10; d = lambda v: np.abs((v + st / 2) % st - st / 2); vag = lambda v: 1.2 * np.sin(2 * np.pi * v / (2 * st)); dx, dy = d(x + vag(y)), d(y + vag(x)); m = np.minimum(dx, dy); r = 2.6
ljus = np.sqrt(np.clip(1 - (m / r) ** 2, 0, 1)); c = (np.array([112, 118, 112]) * (.55 + .5 * ljus)[..., None]) * (1 + .05 * G(q.normal(size=(n, n)), 9, mode="wrap")[..., None] * 9)
Image.fromarray(np.dstack([c, np.full((n, n), .5 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Nat_Nat_BCR.tif"); Image.fromarray(((np.clip(r + .5 - m, 0, 1)) * 255).astype("uint8")).save(UT / "SO_Nat_Nat_A.tif")

# Skåpen i tornen: spelets färgkarta har en klargrön färg inbakad. Skuggor, svarta reglage och den röda knappen behålls, det gröna och blå blir grått.
import sys; sys.path.insert(0, str(HERE.parent)); import spelmat  # noqa: E401,E402
M = np.asarray(Image.open(spelmat.edds("Assets/Structures/Infrastructure/Power/TransformerSubstation_01/Data/TransformerSubstation_01_Interior_MCR.edds"))).astype(float); F = M[..., :3]; L = F @ (.299, .587, .114)
gron = np.clip((np.maximum(F[..., 1], F[..., 2]) - F[..., 0] - 4) / 14, 0, 1)[..., None]; g = np.minimum(L, 130)[..., None]; C = F * np.minimum(1, 140 / np.maximum(L, 1))[..., None]
Image.fromarray(np.dstack([C * (1 - gron) + g * gron, M[..., 3]]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Nat_Skap_MCR.tif")
