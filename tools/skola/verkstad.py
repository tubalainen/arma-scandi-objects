r"""Träytorna på hyvelbänken och symaskinsborden, med spåren av användning: sågspår, borrhål, hammarmärken, lim, färg, mörknat trä vid tvingarna,
bortnött lack och repor. En egen atlas; formen är oförändrad, bara materialet och lägena i bilden byts (mobler.py, VERK).

    python tools\skola\verkstad.py <mapp för png>     skriver verkstad.json, SO_Skola_Verkstad_{BCR,NMO}.tif i mod\ och verk_*.png för titta.py
Grunden är förskolans björk, i samma skala. Ritas i dubbel upplösning och förminskas."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, zoom
HERE = Path(__file__).resolve().parent; MOD = HERE.parents[1] / "mod/SkandinaviskaObjekt"
D = MOD / "Assets/Structures/Houses/Nordic/Skola/Inredning/Data"
N, PM = 4096, 2400.                                                                     # bildpunkter och bildpunkter per meter vid ritning
RUT = {"bank": (.010, .010, 1.66, .74, -.78, -.34), "bord": (.010, .765, 1.24, .64, -.62, -.32), "skiva": (1.27, .765, .40, .40, -.04, -.12),        # x, y i atlasen (meter, uppifrån), bredd, djup, var rutan börjar på möbeln
       "list_a": (.010, 1.42, 1.66, .13, 0, 0), "list_b": (.010, 1.56, 1.66, .13, 0, 0)}
r = np.random.default_rng(1931)
H = .84


def brus(sx, sy=None, s=0):
    """Mjukt brus -1..1; sx, sy = korn i bildpunkter."""
    sy = sy or sx; q = np.random.default_rng(700 + s).normal(size=(int(N / sy) + 4, int(N / sx) + 4)); q = zoom(q, (N / (q.shape[0] - 3), N / (q.shape[1] - 3)), order=3)[:N, :N]; return np.clip(q / 2.2, -1, 1).astype("f4")


b = Image.open(MOD / "Assets/Props/Nordic/Forskola/Data/SO_Fsk_Bjork_BCR.tif"); b = b.resize((2400, 2400), Image.LANCZOS); b = np.tile(np.asarray(b, "f4"), (2, 2, 1))[:N, :N]
C, RO, HO = b[..., :3].copy(), b[..., 3].copy(), np.zeros((N, N), "f4")
lum = b[..., :3].mean(-1); HO += (lum - gaussian_filter(lum, 5)) * 4e-6
def frakt(korn, s, sy=1.):
    """Brus i flera storlekar, som fläckar i trä: ingen upprepning och inga jämnstora klumpar."""
    q = sum(brus(max(2.5, korn / 2 ** i), max(2.5, korn * sy / 2 ** i), s + 10 * i) * .62 ** i for i in range(6)); return np.clip(q / q.std() / 2.4, -1, 1).astype("f4")


FIN, MELLAN, STOR, ADER = brus(4, s=1), frakt(110, 2, .6), frakt(620, 3, .45), (.6 * brus(340, 4.5, s=4) + .5 * brus(120, 2.6, s=5) + .5 * brus(700, 14, s=6)).clip(-1, 1)


class Yta:
    """Ritar i möbelns egna mått (meter)."""
    def __init__(s, namn): s.n = namn; s.x, s.y, s.w, s.d, s.x0, s.y0 = RUT[namn]; s.sl = tuple(slice(max(0, int(a * PM) - 18), int((a + b) * PM) + 18) for a, b in ((s.y, s.d), (s.x, s.w)))
    def p(s, x, y): return ((x - s.x0 + s.x) * PM, (s.y0 + s.d - y + s.y) * PM)
    def mask(s, rita, mjuk=.8):
        im = Image.new("L", (N, N)); rita(ImageDraw.Draw(im)); m = np.zeros((N, N), "f4"); q = np.asarray(im, "f4")[s.sl] / 255; m[s.sl] = gaussian_filter(q, mjuk) if mjuk else q; return m
    def xy(s):
        Y, X = np.mgrid[0:N, 0:N].astype("f4"); return X / PM - s.x + s.x0, s.y0 + s.d - (Y / PM - s.y)
    def ruta(s): m = np.zeros((N, N), "f4"); m[s.sl] = 1; return m


def bit(m):
    """Den del av bilden som masken rör."""
    a, c = np.flatnonzero((m > .002).any(1)), np.flatnonzero((m > .002).any(0)); return (slice(a[0], a[-1] + 1), slice(c[0], c[-1] + 1)) if len(a) else None


def mal(m, farg, a=1., ro=None, h=0.):
    """Täck med färg där masken är; ro = matthet 0-255, h = höjd i meter."""
    global C, RO, HO
    q = bit(m)
    if q is None: return
    m = m[q]; k = np.clip(m * a, 0, 1); C[q] += (np.array(farg, "f4") - C[q]) * k[..., None]; HO[q] += m * h
    if ro is not None: RO[q] += (ro - RO[q]) * k


def gang(m, f):
    """Mörkna eller blekna: multiplicera med färg."""
    global C
    q = bit(m)
    if q is not None: C[q] *= 1 + (np.array(f, "f4") - 1) * np.clip(m[q], 0, 1)[..., None]


def streck(y, n, xf, yf, lf, vf, bredd, farg, a, ro=None, h=0., krok=.0, flack=True):
    """Många repor med var sin styrka. xf, yf, lf, vf = funktioner för läge, längd, vinkel (radianer)."""
    for omg in range(4):
        def rita(d):
            for _ in range(n // 4):
                x, q, l, v = xf(), yf(), lf(), vf(); k = r.normal() * krok; P = [y.p(x + np.cos(v + k * t) * l * t, q + np.sin(v + k * t) * l * t) for t in np.linspace(0, 1, 9)]
                d.line(P, fill=int(r.uniform(90, 255)), width=max(1, int(r.uniform(*bredd) * PM)))
        m = y.mask(rita, .7); mal(m * (np.clip(.75 + .6 * MELLAN, .1, 1) if flack else 1), farg, a * r.uniform(.6, 1), ro, h)


def kladd(y, x, q, rad, i, kant=.35):
    """Oregelbunden fläck."""
    X, Y = y.xy(); return np.clip((rad - np.hypot(X - x, Y - q) + rad * kant * np.roll(MELLAN, (i * 331, i * 577), (0, 1)) * 1.5) / (rad * .16), 0, 1) * y.ruta()


def anvand(y, styrka, lack, ljus):
    """Bortnött lack: grått, torrt trä med mörka ådror där händerna och arbetet är. lack = var (0-1)."""
    m = np.clip(lack + .30 * STOR + .24 * MELLAN + .10 * FIN + .16 * ADER - .32, 0, .62) / .62 * y.ruta() * styrka
    g = C.mean(-1); mal(m, (178, 160, 131), .50, 196); gang(m * np.clip(ADER * 1.1 - .10, 0, 1), (.74, .70, .65)); gang(m * np.clip(-ADER - .2, 0, 1), (ljus,) * 3)


def kantnott(y, x0, x1, y0, y1, bredd):
    """Skivans kant: lacken borta och träet runt."""
    X, Y = y.xy(); d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); m = np.clip(1 - np.abs(d) / (bredd * np.clip(1 + .9 * STOR + .7 * MELLAN, .15, 3)), 0, 1) * y.ruta()
    mal(m, (188, 165, 128), .55, 190); gang(m * np.clip(.4 + .8 * MELLAN, 0, 1), (.74, .69, .62))


U = lambda a, b: (lambda: r.uniform(a, b))                                               # noqa: E731
# --- hyvelbänken -------------------------------------------------------------------
y = Yta("bank"); X, Y = y.xy()
gang(y.ruta(), (.93, .90, .85)); gang(y.ruta() * np.clip(.35 + .7 * STOR, 0, 1), (.86, .82, .76))
fram = np.exp(-((Y - .20) / .17) ** 2) * (.75 + .35 * np.exp(-((X + .45) / .35) ** 2) + .30 * np.exp(-((X - .55) / .25) ** 2)); anvand(y, 1, .30 + .42 * fram, 1.05)
rand = np.clip((-.118 - Y) / .004, 0, 1) * np.clip((Y + .272) / .004, 0, 1) * y.ruta(); gang(rand, (.70, .65, .58)); mal(rand * np.clip(.10 + .55 * MELLAN + .5 * STOR + .5 * FIN, 0, 1), (186, 160, 120), .55, 235, .0002)          # rännan: damm och sågspån i hörnen
for cx, cy, rx, ry in ((-.55, .345, .20, .06), (-.55, .27, .15, .06), (.80, .06, .07, .22), (.69, .06, .07, .15)):                            # mörknat trä vid tvingarna
    gang(np.exp(-((X - cx) / rx) ** 2 - ((Y - cy) / ry) ** 2) * np.clip(.72 + .28 * MELLAN + .25 * STOR + .2 * ADER, 0, 1) * y.ruta(), (.62, .55, .46))
kantnott(y, -.75, .75, -.31, .31, .011)
for cx, cy, n, v in ((-.33, .305, 9, -1.57), (.30, .305, 13, -1.57), (.735, -.03, 9, 3.14), (.735, .26, 5, 3.14), (.05, .305, 6, -1.57)):          # sågspår in från kanten
    for _ in range(n):
        o, l, w = r.normal() * .034, abs(r.normal()) * .035 + .012, v + r.normal() * .07; x, q = (cx + o, cy) if abs(v) < 2 else (cx, cy + o)
        m = y.mask(lambda d: d.line([y.p(x - np.cos(w) * .012, q - np.sin(w) * .012), y.p(x + np.cos(w) * l, q + np.sin(w) * l)], fill=int(r.uniform(150, 255)), width=int(r.uniform(2.2, 4.2))), .7); mal(m, (74, 56, 39), .82, 225, -.0011)
        mal(np.clip(np.roll(m, 3, 1 if abs(v) < 2 else 0) - m, 0, 1), (214, 190, 150), .40)
for _ in range(26):                                                                     # borrhål, tätast där man borrar
    cx, cy = (r.normal(.42, .10), r.normal(.17, .07)) if r.random() < .7 else (r.uniform(-.7, .7), r.uniform(-.08, .28)); q = r.choice([.0015, .0015, .002, .002, .0025, .003, .004]); a, b_ = y.p(cx, cy)
    if not (-.10 < cy < .30 and abs(cx) < .73): continue
    ring = y.mask(lambda d: d.ellipse([a - q * 1.45 * PM, b_ - q * 1.45 * PM, a + q * 1.45 * PM, b_ + q * 1.45 * PM], fill=255), 2.2); hal = y.mask(lambda d: d.ellipse([a - q * PM, b_ - q * PM, a + q * PM, b_ + q * PM], fill=255), 1.0)
    mal(ring, (205, 180, 140), .45, 205); mal(hal, (44, 33, 24), .95, 235, -.0030)
for _ in range(70):                                                                     # hammarmärken
    cx, cy, q = r.uniform(-.72, .72), r.uniform(-.10, .29), r.uniform(.004, .009); m = np.zeros((N, N), "f4"); a, b_ = y.p(cx, cy); s_ = slice(int(b_) - 60, int(b_) + 60), slice(int(a) - 60, int(a) + 60)
    Y2, X2 = np.mgrid[s_]; m[s_] = np.clip(1 - (np.hypot(X2 - a, Y2 - b_) / PM / q) ** 2, 0, 1); HO -= m * .00045; gang(m, (.90, .87, .83))
streck(y, 260, U(-.75, .72), U(-.10, .30), lambda: r.exponential(.035) + .006, U(0, 3.14), (.0004, .0009), (96, 76, 55), .55, 200, -.00025, .25)      # knivar, stämjärn, spik
streck(y, 160, U(-.75, .72), U(-.10, .30), lambda: r.exponential(.03) + .006, U(0, 3.14), (.0004, .0008), (222, 201, 164), .45, 190, -.0001, .3)
for i, (cx, cy, q) in enumerate(((.22, .23, .017), (.29, .19, .010), (-.14, .20, .015), (-.19, .17, .007), (.55, -.02, .017), (-.62, .02, .012), (.06, .26, .008))):       # lim: gulnat, blankt, upphöjt
    m = kladd(y, cx, cy, q, i, .55); kant = np.clip(m - gaussian_filter(m, 5), 0, 1); mal(m, (205, 180, 124), .58, 78, .0005); gang(np.clip(kant * 2.2, 0, 1), (.72, .66, .56))
for i, (cx, cy, q, f) in enumerate(((-.30, .02, .013, (128, 52, 42)), (-.27, -.01, .005, (128, 52, 42)), (.38, .04, .016, (58, 82, 106)), (.41, .075, .006, (58, 82, 106)), (.62, .22, .010, (84, 104, 74)), (-.05, -.06, .012, (196, 190, 174)), (-.48, .10, .008, (196, 190, 174)))):
    mal(kladd(y, cx, cy, q, 20 + i, .6) * np.clip(.80 + 1.1 * FIN + .7 * ADER, 0, 1), f, .80, 128, .0002)
for f, n, cx, cy in (((128, 52, 42), 34, -.29, .02), ((58, 82, 106), 46, .40, .06), ((196, 190, 174), 60, -.10, .02), ((84, 104, 74), 20, .60, .20)):           # stänk
    def rita(d):
        for _ in range(n): a, b_ = y.p(r.normal(cx, .10), np.clip(r.normal(cy, .06), -.11, .29)); q = r.exponential(.0005) * PM + .8; d.ellipse([a - q, b_ - q * r.uniform(.6, 1), a + q, b_ + q], fill=int(r.uniform(150, 255)))
    mal(y.mask(rita, .8), f, .85, 128, .0001)
a, b_ = y.p(-.02, .14); q = .046 * PM; m = y.mask(lambda d: d.arc([a - q, b_ - q, a + q, b_ + q], 20, 265, fill=255, width=6), 1.3); mal(m * np.clip(.5 + MELLAN + .6 * FIN, 0, 1), (96, 62, 44), .60, 140)         # ring efter en lackburk
# --- symaskinsbordet ---------------------------------------------------------------
y = Yta("bord"); X, Y = y.xy()
gang(y.ruta(), (.96, .94, .91)); gang(y.ruta() * np.clip(.2 + .7 * STOR, 0, 1), (.90, .87, .82))
hand = np.exp(-((Y + .26) / .085) ** 2) * (.45 + .75 * np.exp(-((X - .08) / .30) ** 2)); anvand(y, .95, .10 + .74 * hand, 1.04); kantnott(y, -.60, .60, -.30, .30, .010)
gang(np.exp(-((X - .02) / .20) ** 2 - ((Y + .27) / .05) ** 2) * np.clip(.7 + .6 * MELLAN, 0, 1) * y.ruta(), (.78, .72, .64))                      # handsvett framför maskinen
streck(y, 190, U(-.58, .56), U(-.29, .28), lambda: r.exponential(.045) + .008, U(0, 3.14), (.0004, .0008), (112, 90, 66), .50, 190, -.00015, .25)
streck(y, 170, U(-.45, .50), U(-.29, .05), lambda: r.exponential(.05) + .01, lambda: r.normal(0, .35), (.0004, .0007), (224, 204, 168), .50, 185, -.0001, .15)
streck(y, 26, U(-.56, .40), U(-.24, .20), lambda: r.uniform(.05, .22), lambda: r.normal(0, .08) + r.choice([0, 1.57]), (.0005, .0009), (92, 72, 52), .62, 200, -.0004, .02)                    # sax och sprättkniv längs linjal
streck(y, 14, U(-.50, .30), U(-.26, .15), lambda: r.uniform(.03, .16), lambda: r.normal(.1, .3), (.0012, .0022), (206, 212, 220), .30, 235, 0, .10)                                   # skräddarkrita
streck(y, 10, U(-.50, .45), U(-.27, .15), lambda: r.uniform(.01, .05), U(0, 3.14), (.0004, .0007), (52, 62, 104), .55, 150, 0, 1.2)
for sx in (-.10, .10):                                                                  # maskinens gummifötter har flyttats fram och tillbaka
    streck(y, 12, U(.12 + sx - .02, .12 + sx + .02), U(.00, .05), U(.02, .06), lambda: -1.57 + r.normal() * .25, (.002, .005), (70, 62, 54), .20, 170, 0, .1)
a, b_ = y.p(-.44, .20); q = .040 * PM; m = y.mask(lambda d: d.arc([a - q, b_ - q, a + q, b_ + q], 200, 520, fill=255, width=7), 1.6); gang(m * np.clip(.5 + MELLAN, 0, 1), (.70, .63, .54))
def nal(d):
    for _ in range(60): a, b_ = y.p(r.normal(.0, .16), np.clip(r.normal(-.16, .08), -.28, .2)); d.ellipse([a - 1.6, b_ - 1.6, a + 1.6, b_ + 1.6], fill=255)
mal(y.mask(nal, .6), (60, 46, 34), .75, 200, -.0004)
# --- påbörjad skärbräda: ljusare, nysågat --------------------------------------------
y = Yta("skiva"); gang(y.ruta(), (1.02, 1.00, .97)); mal(y.ruta(), (212, 186, 146), .22, 205); streck(y, 40, U(0, .32), U(-.10, .26), U(.02, .10), lambda: r.normal(0, .06), (.0004, .0007), (172, 146, 110), .4, 205, -.0001)
# --- framkanter, tvingar och underrede -------------------------------------------------
for n, sm, k in (("list_a", .55, 170), ("list_b", .85, 130)):
    y = Yta(n); gang(y.ruta(), (.90, .86, .80)); anvand(y, 1, .16 + .22 * sm + .20 * STOR, 1.03); gang(y.ruta() * np.clip(.15 + .8 * STOR + .3 * MELLAN, 0, 1) * sm, (.78, .73, .66))
    streck(y, k, U(0, 1.62), U(.004, .126), lambda: r.exponential(.02) + .004, U(0, 3.14), (.0004, .0010), (90, 70, 50), .55, 205, -.0003, .3); streck(y, k // 2, U(0, 1.62), U(.004, .126), lambda: r.exponential(.02) + .004, U(0, 3.14), (.0004, .0009), (214, 192, 154), .45, 195, -.0001, .3)
    for i in range(7): gang(kladd(y, r.uniform(.05, 1.6), r.uniform(.02, .11), r.uniform(.003, .012), 60 + i + 10 * (n == "list_b"), .9) * .6, (.76, .69, .60))
# --- ut ----------------------------------------------------------------------------
halv = lambda a: a.reshape(N // 2, 2, N // 2, 2, *a.shape[2:]).mean((1, 3))               # noqa: E731
C, RO, HO = halv(np.clip(C, 22, 226)), halv(np.clip(RO, 70, 240)), halv(HO)
gy, gx = np.gradient(HO * PM / 2 * .75); l = np.sqrt(1 + gx ** 2 + gy ** 2); djup = np.clip(gaussian_filter(HO, 6) - HO, 0, .002) / .002; n8 = lambda v: np.clip(v * 127.5 + 127.5, 0, 255)               # noqa: E731
NMO = np.dstack([n8(-gx / l), n8(gy / l), np.zeros_like(gx), 255 - 110 * djup]).astype("uint8"); BCR = np.dstack([C, RO]).astype("uint8"); S = N // 2 / (PM / 2)
if __name__ == "__main__":
    M = Path(sys.argv[1]); M.mkdir(parents=True, exist_ok=True)
    for x, a in (("BCR", BCR), ("NMO", NMO)): f = D / f"SO_Skola_Verkstad_{x}.tif"; Image.fromarray(a, "RGBA").save(f, compression="tiff_lzw"); print(f.name, a.shape, round(f.stat().st_size / 1e6, 1), "MB")
    Image.fromarray(BCR[..., :3]).save(M / "verk_farg.png"); Image.fromarray(BCR[..., 3]).save(M / "verk_matt.png"); nz = n8(1 / l).astype("uint8"); Image.fromarray(np.dstack([NMO[..., 0], NMO[..., 1], nz])).save(M / "verk_normal.png")
    (HERE / "verkstad.json").write_text(json.dumps({"sida": S, "rutor": RUT}, indent=1) + "\n")
