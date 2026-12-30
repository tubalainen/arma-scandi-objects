r"""Jakttornens skyltar och lappar.   python tools\nyahus\jakt\tex.py   -> .tmp\nyahus\in\SO_Jakt_Grafik_BCR.tif och jakt\rutor.json. Jaktlaget och namnen är påhittade."""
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


GR = (58, 74, 48)
for n, a in (("s_7", "7"), ("s_12", "12")): im, d = ny(150, 150, (206, 176, 74)); d.rectangle((8, 8, 291, 291), outline=SVART, width=8); t(d, (150, 66), "PASS", "arialbd", 62); t(d, (150, 190), a, "arialbd", 170); in_(n, im)
im, d = ny(260, 130, VIT); d.rectangle((6, 6, 513, 253), outline=GR, width=7); t(d, (260, 62), "ÄLGHULTS JAKTLAG", "arialbd", 46, GR, mx=470); t(d, (260, 134), "Tornet beträds på egen risk", "arial", 34, mx=470); t(d, (260, 192), "Högst två personer", "arial", 34); in_("s_risk", im)
im, d = ny(220, 160, (214, 206, 184)); t(d, (220, 40), "Pass 7  Skjutriktningar", HAND, 34, BLACK, mx=400); d.arc((90, 90, 350, 350), 180, 360, fill=BLACK, width=4)              # skiss som någon ritat på en skiva
d.line((220, 220, 96, 110), fill=ROD, width=5); d.line((220, 220, 344, 110), fill=ROD, width=5); d.ellipse((210, 210, 230, 230), fill=BLACK); [t(d, p, x, HAND, 26, BLACK) for p, x in (((70, 200), "Kärret"), ((220, 122), "Hygget"), ((378, 200), "Väg"), ((220, 282), "Ej skott mot vägen!"))]; in_("p_skiss", im)
im, d = ny(120, 150); t(d, (120, 34), "Älgvecka 1", HAND, 34, BLACK); [t(d, (22, 80 + 38 * i), x, HAND, 28, BLACK, "lm", 206) for i, x in enumerate(("Må  Nisse", "Ti  Karin", "On  Lennart", "To  Karin", "Fr  Göte"))]; in_("p_lista", im)

S = 512; R = {}; rs = np.random.default_rng(3)
def packa(namn):
    L = {}
    for n in namn:
        w, h = B[n].size; V = list(L.values()); fri = lambda x, y: x + w <= S and all(x >= c or x + w + 6 <= a or y >= d_ or y + h + 6 <= b for a, b, c, d_ in V)
        y, x = min((y, x) for x in {0, *(v[2] for v in V)} for y in {0, *(v[3] for v in V)} if fri(x, y)); L[n] = (x, y, x + w + 6, y + h + 6)
    return L, max(v[3] for v in L.values()) - 6
yta = sum(b.size[0] * b.size[1] for b in B.values()); k = (S * S * .60 / yta) ** .5; print("skala", round(k, 2)); B = {n: b.resize((round(b.size[0] * k), round(b.size[1] * k)), Image.LANCZOS) for n, b in B.items()}
LAGE, hh = packa(sorted(B, key=lambda n: -B[n].size[1]))
for i in range(4000):
    if hh <= S: break
    L_, h_ = packa(sorted(B, key=lambda n: -(B[n].size[1] + B[n].size[0] * .3) * rs.uniform(.6, 1.4)))
    if h_ < hh: LAGE, hh = L_, h_
print("höjd", hh); assert hh <= S, hh
A = np.zeros((S, S, 3), "f4") + 120
for n, im in B.items():
    (x, y), (w, h) = LAGE[n][:2], im.size; a = np.asarray(im, "f4"); br = G(q.normal(size=(h, w)), 14); fl = np.clip(G(q.normal(size=(h, w)), 26) * 60 - .5, 0, 1); a = a * (1 + br / br.std() * .03 - .10 * fl)[..., None] * (.985, .965, .91); A[y:y + h, x:x + w] = a; R[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S]
A = np.minimum(A, 214); Image.fromarray(np.dstack([A, np.full((S, S), .66 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Jakt_Grafik_BCR.tif"); Image.fromarray(A.clip(0, 255).astype("uint8")).save(ROOT / ".tmp/nyahus/a_jakt.jpg", quality=90)
(HERE / "rutor.json").write_text(json.dumps(R, indent=1)); print(len(R), "rutor", {n: round(b.size[0] / b.size[1], 3) for n, b in B.items()})
