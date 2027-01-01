r"""Skolans slitage: dekalatlas 2048 x 2048 (färg + täckning) och var den sitter på husets väggar och golv.

    python tools\skola\slit.py atlas [bild.jpg]     -> SO_Skola_Slit_{BCR,A}.tif, slit.json
    python tools\skola\slit.py plan <hus.npz>       -> slitplan.json: rutor per våning, klippta mot husets egna ytor
Skalet är spelets kasern och ändras inte. Rutorna blir en modell per våning (SO_Skola_Slitage_0-2 i mobler.py) som följer huset och försvinner med det.
Väggarna är målade i grönt, rött eller gult upp till 1,45 m och golven i de små rummen är mörka: mörk smuts syns inte där. Slitaget på dem är därför
ljust (nött färg, damm) med mörka märken i, så att det syns både på mörk färg och på ljus parkett.
Motorn visar dekaler ungefär hälften så starkt som Blender: ändra STYRKA och LYFT efter bilder ur Workbench."""
import json, math, random, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; N = 2048
UT = HERE.parents[1] / "mod/SkandinaviskaObjekt/Assets/Structures/Houses/Nordic/Skola/Inredning/Data"
STYRKA = dict(strak=.95, band=1., sockel=1., stol=1., hand=.80, krit=.80, klotter=.85, trask=1., gul=.55, karm=1., flack=.75, dorra=1., dorrb=1.)
LYFT = dict(strak=.62, band=.55, sockel=.58, stol=.55, trask=.58, karm=.70, krit=.80, dorra=.72, dorrb=.72)          # täckning ** LYFT: de svaga tonerna syns annars inte i spelets ljus


def atlas(bild=None):
    from PIL import Image, ImageDraw, ImageFont
    q = np.random.default_rng(1968); C, A, R = np.zeros((N, N, 3), np.float32) + 70, np.zeros((N, N), np.float32), {}
    sm = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)                                                          # noqa: E731

    def b(w, h, s, frö):
        a = G(np.random.default_rng(frö).normal(size=(h, w)).astype(np.float32), s, mode="wrap"); return a / a.std()

    def rit(w, h, fn, sk=2):
        im = Image.new("L", (w * sk, h * sk), 0); fn(ImageDraw.Draw(im), sk); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255

    def lagg(n, x, y, f, a):
        h, w = a.shape; C[y:y + h, x:x + w], A[y:y + h, x:x + w] = f, np.clip(a, 0, 1) ** LYFT.get(n, 1) * STYRKA[n]
        R["skolslit_" + n] = [(x + 1) / N, 1 - (y + h - 1) / N, (x + w - 1) / N, 1 - (y + 1) / N]

    def streck(d, s, w, h, n, langd, tjock, lut, lo=40, hi=210, band=None):
        for _ in range(n):
            x, y = q.uniform(0, w), (q.uniform(.06, .94) if band is None else np.clip(q.normal(*band), .05, .95)) * h; L, r = q.lognormal(math.log(langd), .7), q.normal(0, lut)
            p = [((x + L * t) * s, (y + L * t * math.tan(r) + math.sin(t * 3) * L * .03) * s) for t in np.linspace(0, 1, 6)]; d.line(p, fill=int(q.integers(lo, hi)), width=max(1, round(q.uniform(*tjock) * s)))
    def ton(ljus, mork, s, m):                                                                                     # ljus nötning med mörka märken i: s = streckens täckning, m = andel mörka
        return np.array(ljus, np.float32) * (1 - (s * m)[..., None]) + np.array(mork, np.float32) * (s * m)[..., None]
    # upptrampat stråk, 4 x 1 m: smuts som gnuggats in, mattare mitt, svarta sulmärken
    w, h = 2048, 512; v = np.linspace(0, 1, h, dtype=np.float32)[:, None]; kl = np.exp(-(((v - .5 + b(w, h, (60, 240), 1) * .035) / .24) ** 2))
    a = kl * np.clip(.25 + .035 * b(w, h, (40, 160), 2) + .045 * b(w, h, 4, 3), .05, .9); s = rit(w, h, lambda d, k: streck(d, k, w, h, 420, 40, (.8, 3.), .35, band=(.5, .19)))
    lagg("strak", 0, 0, ton((128, 116, 98), (44, 38, 32), np.clip(s * 1.4, 0, 1), sm(b(w, h, 30, 21), -.8, .2)), a * .9 + G(s, .7) * .70 * np.sqrt(kl))
    # märken efter ryggstöd och väskor, 4 x 0,32 m
    h = 160; v = np.linspace(0, 1, h, dtype=np.float32)[:, None]; kl = np.exp(-(((v - .5) / .27) ** 2)); s = rit(w, h, lambda d, k: streck(d, k, w, h, 260, 46, (1.4, 6.), .07, band=(.5, .19)))
    m = sm(b(w, h, (14, 90), 4), -.1, 1.5); lagg("band", 0, 512, ton((170, 162, 144), (48, 42, 36), np.clip(s * 1.4, 0, 1), sm(b(w, h, (10, 60), 22), .3, .9)), (kl * m * .12 + G(s, .7) * .95 * m) * np.minimum(1, kl * 1.6))
    # smutsrand vid golvlisten, 4 x 0,42 m: damm och moppstänk nertill, skomärken högre upp
    h = 352; v = np.linspace(1, 0, h, dtype=np.float32)[:, None]; s = rit(w, h, lambda d, k: streck(d, k, w, h, 210, 34, (1.4, 6.5), .40, band=(.62, .17)))
    a = np.exp(-v / (.17 + .035 * b(w, h, (400, 90), 5))) * (.50 + .09 * b(w, h, 5, 6)) + (1 - sm(v, .2, 1)) * .10
    lagg("sockel", 0, 672, ton((136, 126, 106), (46, 40, 34), np.clip(s * 1.4, 0, 1), sm(b(w, h, (20, 50), 23), -.3, .5)), a * .62 + G(s, .8) * .95 * sm(1 - v, .02, .3))
    kant = lambda w, h: np.minimum.reduce([sm(x, 0, .16) for g in np.mgrid[0:1:h * 1j, 0:1:w * 1j].astype(np.float32) for x in (g, 1 - g)])          # noqa: E731
    y0, c = 1024, 512; g, u = np.mgrid[-1:1:c * 1j, -1:1:c * 1j].astype(np.float32); rad = np.hypot(g, u); K = kant(c, c)

    def bagar(d, k):                                                                                               # stolsben som dragits ut och in
        for _ in range(64):
            x, y, L, r = q.uniform(60, 450), q.uniform(90, 420), q.lognormal(4.1, .45), q.normal(math.pi / 2, .28); kr = q.normal(0, .3)
            d.line([((x + L * t * math.cos(r + kr * t)) * k, (y + (L * t - L / 2) * math.sin(r + kr * t)) * k) for t in np.linspace(0, 1, 8)], fill=int(q.integers(70, 230)), width=max(1, round(q.uniform(.7, 2.4) * k)))
    s = rit(c, c, bagar); lagg("stol", 0, y0, ton((158, 147, 128), (40, 35, 30), np.clip(s * 1.4, 0, 1), sm(b(c, c, 34, 24), -.15, .15)), (np.clip(1 - rad, 0, 1) * (.42 + .10 * b(c, c, (22, 9), 7)) + G(s, .8) * .55) * K)
    def tummar(d, k):
        for _ in range(90):
            x, y, r = q.normal(256, 80), q.normal(256, 85), q.uniform(6, 15); d.ellipse([(x - r * .7) * k, (y - r) * k, (x + r * .7) * k, (y + r) * k], fill=int(q.integers(40, 150)))
    s = G(rit(c, c, tummar), 2.5); lagg("hand", 512, y0, np.array((84, 70, 52), np.float32), (np.exp(-(rad / .48) ** 2) * (.42 + .10 * b(c, c, 24, 8)) + s * .38) * K)
    lagg("krit", 1024, y0, np.array((196, 194, 184), np.float32), (np.exp(-((u / .75) ** 4)) * np.exp(-((g / .5) ** 2)) * np.clip(.40 + .24 * b(c, c, (30, 9), 9) + .12 * b(c, c, 2, 10), 0, 1)) * K)
    F = lambda s, n="segoepr": ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s)                                  # noqa: E731
    im = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im); BL, SV, RO = (38, 54, 104, 235), (48, 46, 44, 225), (128, 42, 40, 225)
    for x, y, t, f, r, s in ((90, 120, "Emma + Jonas", BL, 8, 74), (560, 250, "Klass 4B", SV, -14, 62), (110, 720, "tråkigt!", BL, 16, 70), (590, 800, "Lina var här", RO, -6, 58)):
        l = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((x, y), t, font=F(s), fill=f); im.alpha_composite(l.rotate(r, center=(x + 120, y + 40), resample=Image.BICUBIC))
    for i in range(2):                                                                                             # luffarschack
        d.line((330 + i * 70, 420, 330 + i * 70, 630), fill=SV, width=7), d.line((260, 490 + i * 70, 470, 490 + i * 70), fill=SV, width=7)
    d.ellipse((275, 435, 318, 478), outline=BL, width=7), d.ellipse((345, 505, 388, 548), outline=BL, width=7), d.line((415, 435, 455, 475), fill=RO, width=7), d.line((455, 435, 415, 475), fill=RO, width=7)
    d.line([(700 + 70 * math.sin(t) ** 3, 560 - 5 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, 6.3, 50)], fill=RO, width=8)
    d.line([(860 + t * 5 * math.cos(t), 480 + t * 5 * math.sin(t)) for t in np.linspace(0, 16, 160)], fill=BL, width=6)
    k = np.asarray(im.resize((c, c), Image.LANCZOS), np.float32); rep = rit(c, c, lambda d, k: streck(d, k, c, c, 90, 50, (.5, 1.6), 1.2)); ak = k[..., 3] / 255
    lagg("klotter", 1536, y0, np.where(ak[..., None] > .02, k[..., :3], 74), np.maximum(ak, np.clip(rep * .55 + np.exp(-(rad / .8) ** 4) * .12, 0, 1)) * K)
    y0 = 1536
    def grus(d, k):
        for _ in range(900):
            x, y, r = q.normal(256, 105), q.normal(256, 100), q.uniform(.6, 2.4); d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=int(q.integers(60, 220)))
    s = rit(c, c, grus); t_ = rit(c, c, lambda d, k: streck(d, k, c, c, 70, 60, (.7, 2.4), .5)); lagg("trask", 0, y0, ton((142, 130, 110), (46, 40, 34), np.clip(t_ * 1.4, 0, 1), sm(b(c, c, 30, 25), -.2, .2)), (np.exp(-(rad / .62) ** 2.4) * (.40 + .12 * b(c, c, (30, 12), 11)) + s * .22 + G(t_, .8) * .42) * K)
    lagg("gul", 512, y0, np.array((150, 122, 70), np.float32), sm(1 - rad, 0, .75) * np.clip(.30 + .05 * b(c, c, 60, 12) + .02 * b(c, c, 12, 13), 0, 1) * K)
    w = 256; s = rit(w, c, lambda d, k: [d.ellipse([(x - r * .5) * k, (y - r * 1.4) * k, (x + r * .5) * k, (y + r * 1.4) * k], fill=int(q.integers(90, 230))) for x, y, r in zip(np.abs(q.normal(0, 60, 80)), q.normal(256, 100, 80), q.uniform(2, 11, 80))])
    ux = np.linspace(0, 1, w, dtype=np.float32)[None]; vy = np.linspace(-1, 1, c, dtype=np.float32)[:, None]; lagg("karm", 1024, y0, ton((168, 158, 138), (84, 70, 52), 1 - np.clip(s * 1.5, 0, 1), np.float32(1)), (np.exp(-ux / .30) * np.exp(-(vy / .55) ** 2) * (.62 + .12 * b(w, c, 9, 14)) + G(s, 1) * .55 * np.exp(-ux / .5)) * sm(1 - np.abs(vy), 0, .2) * sm(1 - ux, 0, .3))
    s = rit(w, c, lambda d, k: [d.ellipse([(x - r) * k, (y - r * e) * k, (x + r) * k, (y + r * e) * k], fill=int(q.integers(50, 150))) for x, y, r, e in zip(q.normal(128, 40, 16), q.normal(256, 105, 16), q.lognormal(2.5, .6, 16), q.uniform(.6, 1.3, 16))])
    lagg("flack", 1280, y0, np.array((92, 78, 58), np.float32), G(s, 3.5) * .55 * kant(w, c))
    # dörrblad 1,3 x 2,4 m, gångjärnen till vänster: gulnad färg, handsmuts kring trycket, sparkmärken nertill, nött kant på handtagssidan. Två sorter
    w, h = 254, 510; x, z = np.linspace(0, 1.3, w, dtype=np.float32)[None], np.linspace(2.4, 0, h, dtype=np.float32)[:, None]
    for i, n in enumerate(("dorra", "dorrb")):
        F_, T_ = np.zeros((h, w, 3), np.float32) + (150, 118, 62), np.zeros((h, w), np.float32)
        for farg, a in (((150, 118, 62), .17 + .03 * b(w, h, (160, 70), 40 + i)),                                                              # gulnat, ojämnt
                        ((84, 68, 46), .50 * np.exp(-((x - 1.17) / .13) ** 2 - ((z - 1.10 + .03 * i) / .22) ** 2) * (.85 + .13 * b(w, h, 5, 42 + i))),          # händer
                        ((78, 66, 48), .22 * np.exp(-((x - 1.12) / .26) ** 2 - ((z - 1.2) / .45) ** 2) * (.85 + .15 * b(w, h, (18, 9), 44 + i))),
                        ((74, 62, 46), .55 * sm(.30 + .035 * b(w, h, (40, 12), 46 + i) - z, 0, .32) * (.85 + .15 * b(w, h, 4, 48 + i))),                          # moppvatten och skor
                        ((38, 33, 28), .95 * G(rit(w, h, lambda d, k: streck(d, k, w, h, 36, 10, (1., 4.2), .55, 60, 230, band=(.91, .04))), 1.0)),                    # sparkmärken
                        ((176, 160, 128), .55 * G(rit(w, h, lambda d, k: streck(d, k, w, h, 24, 9, (.7, 1.8), .5, band=(.88, .05))), .7)),
                        ((70, 58, 42), .40 * G(rit(w, h, lambda d, k: streck(d, k, w, h, 14, 12, (.6, 1.4), .25, band=(.60, .10))), .8)),                      # väskor och ryggsäckar
                        ((122, 100, 70), .42 * sm(.022 + .002 * b(w, h, (40, 2), 50 + i) - (1.3 - x), 0, .022) * sm(b(w, h, (45, 4), 52 + i), -.8, .9) * sm(1.75 - z, 0, .6)),     # nött kant: smal, mjuk och utan tänder
                        ((122, 100, 70), .42 * sm(.022 + .002 * b(w, h, (2, 40), 54 + i) - z, 0, .022) * sm(b(w, h, (4, 45), 56 + i), -.8, .9))):
            a = np.clip(a, 0, 1); ny = a + T_ * (1 - a); F_ = (np.array(farg, np.float32) * a[..., None] + F_ * (T_ * (1 - a))[..., None]) / np.maximum(ny, 1e-6)[..., None]; T_ = ny
        lagg(n, 1536 + 256 * i, y0, F_, T_)
    UT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.dstack([C.clip(0, 255), np.full((N, N), 225, np.float32)]).astype("uint8"), "RGBA").save(UT / "SO_Skola_Slit_BCR.tif", compression=None)
    Image.fromarray((A * 255).astype("uint8"), "L").convert("RGB").save(UT / "SO_Skola_Slit_A.tif", compression=None); (HERE / "slit.json").write_text(json.dumps(R, indent=1))
    if bild:
        Image.fromarray(((186, 180, 166) * (1 - A[..., None]) + C * A[..., None]).clip(0, 255).astype("uint8")).save(bild, quality=88)


def spara(S, dorrar_):
    """Möblernas och dörrarnas lägen, från gen_skola.py när husets plan är klar."""
    kv = lambda q: [round(float(v), 3) for v in q[:6]] + [q[6], q[7], q[8]]                                           # noqa: E731
    (HERE / "slitdata.json").write_text(json.dumps(dict(lad=[kv(q) for q in S.lad], gang=S.gang, dorrar=[S.dorrar(f) for f in range(3)], rum={r: [None if r == "MATSAL" and f else S.ruta(f, r) for f in range(3)] for r in S_RUM}), indent=0))


S_RUM = ("N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8", "S1", "S2", "S3", "S4", "S5", "S6", "KL", "MT", "MATSAL")


class Plan:
    """Rutor på husets väggar och golv. Varje dekal klipps mot den verkliga ytan: ingenting hänger i ett fönster, en dörr eller trapphålet."""
    def __init__(self, npz, golv):
        d = np.load(npz); p, f = d["p"], d["f"]; T = p[f].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1); ok = L > 1e-8
        T, n, A = T[ok], n[ok] / L[ok][:, None], L[ok] / 2; self.ax = []
        for k in range(3):                                                                                       # ytor vinkelrätt mot varje axel, i ordning efter läge
            m = (np.abs(n[:, k]) > .97) & (A > .0004); c = T[m][:, :, k].mean(1); o = np.argsort(c); self.ax.append((c[o], T[m][o], A[m][o]))
        self.golv, self.ut, self.r, self.nr = golv, [[], [], []], random.Random(1974), 0

    def plan(self, axel, lage, u, w):
        """närmaste stora plana yta: (exakt läge, trianglar som 2D). axel 0 = vägg längs y, 1 = vägg längs x, 2 = golv; u och w är utsträckningen i de andra axlarna"""
        i, j = [k for k in range(3) if k != axel]; c, T, A = self.ax[axel]; s = slice(*np.searchsorted(c, (lage - .05, lage + .05))); c, T, A = c[s], T[s], A[s]; m = (T[:, :, i].max(1) > u[0]) & (T[:, :, i].min(1) < u[1]) & (T[:, :, j].max(1) > w[0]) & (T[:, :, j].min(1) < w[1])
        if not m.any(): return None
        v = np.round(c[m], 3); q, k = np.unique(v, return_inverse=True); b = q[np.bincount(k, A[m]).argmax()]; m[m] = np.abs(v - b) < .0035; return float(b), T[m][:, :, [i, j]]

    def dekal(self, f, namn, axel, lage, sida, u, w, uv=(0, 1, 0, 1), lyft=.0045, ruta=.08):
        """u, w = utsträckning i planets två axlar; uv = atlasen över hela rutan. sida +1/-1 = åt vilket håll ytan vetter"""
        P = self.plan(axel, lage, u, w)
        if not P: return 0
        b, T = P; nu, nw = max(1, round((u[1] - u[0]) / ruta)), max(1, round((w[1] - w[0]) / ruta)); U, W = np.linspace(*u, nu + 1), np.linspace(*w, nw + 1); M = np.ones((nu, nw), bool); e = .004
        for x, y in ((e, e), (e, -e), (-e, e), (-e, -e)):                                                        # hörnen, strax innanför rutan
            X, Y = np.meshgrid(U[:-1] + x if x > 0 else U[1:] + x, W[:-1] + y if y > 0 else W[1:] + y, indexing="ij"); X, Y = X.ravel(), Y.ravel(); t = np.zeros(X.size, bool)
            for a, c, d in T:
                k = lambda p, q: (q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0])                                # noqa: E731
                k1, k2, k3 = k(a, c), k(c, d), k(d, a); t |= ((k1 >= -1e-6) & (k2 >= -1e-6) & (k3 >= -1e-6)) | ((k1 <= 1e-6) & (k2 <= 1e-6) & (k3 <= 1e-6))
            M &= t.reshape(M.shape)
        self.nr += 1; z = b + sida * (lyft + .0004 * (self.nr % 6)); n = 0
        while M.any():                                                                                           # så stora rektanglar som möjligt
            i, j = np.argwhere(M)[0]; h = j
            while h < nw and M[i, h]: h += 1
            g = i
            while g < nu and M[g, j:h].all(): g += 1
            M[i:g, j:h] = False; f_ = lambda a, lo, hi, p, q: p + (a - lo) / (hi - lo) * (q - p)                         # noqa: E731
            if (U[g] - U[i]) * (W[h] - W[j]) < .006: continue
            self.ut[f].append([namn, axel, sida, *[round(float(v), 4) for v in (z, U[i], U[g], W[j], W[h], f_(U[i], *u, *uv[:2]), f_(U[g], *u, *uv[:2]), f_(W[j], *w, *uv[2:]), f_(W[h], *w, *uv[2:]))]]); n += 1
        return n


def planera(npz):
    D = json.loads((HERE / "slitdata.json").read_text()); G_ = (.896, 4.323, 7.751); P = Plan(npz, G_); r = P.r; S = lambda a, b: r.uniform(a, b)                       # noqa: E731
    for f in range(3):
        g, L = G_[f], [q for q in D["lad"] if q[7] == f]; vand = lambda: r.choice(((0, 1), (1, 0)))                                                       # noqa: E731

        def remsa(namn, axel, lage, sida, a, b, lo, hi, langd):                                                  # löpande band längs en vägg, atlasen upprepas
            x, o = a, S(0, langd)
            while x < b - .05:
                e = min(b, x + langd - o); P.dekal(f, namn, axel, lage, sida, (x, e), (lo, hi), (o / langd, (o + e - x) / langd, 0, 1)); o = 0; x = e
        golv = lambda n, x, z, bx, bz, kant=None: P.dekal(f, n, 2, g, 1, (x - bx / 2, x + bx / 2), (z - bz / 2, z + bz / 2), (*vand(), *vand()), .005)                # noqa: E731
        # korridoren: stråket från gavel till gavel, sockeln och märken efter väskor på båda sidor
        x = -26.
        while x < 26.:
            e = min(26., x + 5.2); P.dekal(f, "strak", 2, g, 1, (x, e), (-.95, .75), (0, (e - x) / 5.2, 0, 1), .005); x = e
        for lage, sida in ((1.044, -1), (-1.255, 1)):
            remsa("sockel", 1, lage, sida, -26., 26., g + .002, g + .44, 4.); remsa("band", 1, lage, sida, -26., 26., g + .78, g + 1.12, 4.3)
            for k in range(9): c = S(-25, 25); P.dekal(f, "gul", 1, lage, sida, (c - 1.3, c + 1.3), (g + 1.3, g + 2.9), (*vand(), *vand()))
        for k in range(16): golv(r.choice(("trask", "flack")), S(-25, 25), S(-.8, .6), S(.7, 1.3), S(.7, 1.2))
        # dörrarna: trampat på båda sidor, fingrar vid karmen på låssidan
        for x, z, dx, dz, ux, uz in D["dorrar"][f]:
            m = (x + dx * .465, z + dz * .465)
            for s in (-1, 1): golv("trask", m[0] + ux * .62 * s, m[1] + uz * .62 * s, 1.35, 1.35)
            if dx:
                a = x + dx * 1.0; v = (1.244, 1.044) if z > 0 else (-1.455, -1.255)
                for lage, sida in ((v[0], 1 if z > 0 else -1), (v[1], -1 if z > 0 else 1)):
                    u = (a, a + .24) if dx > 0 else (a - .24, a); P.dekal(f, "karm", 1, lage, sida, u, (g + .72, g + 1.42), ((0, 1) if dx > 0 else (1, 0)) + (0, 1)); c = a + dx * .28; P.dekal(f, "hand", 1, lage, sida, (c - .38, c + .38), (g + .75, g + 1.45), (*vand(), 0, 1))
        for q in L:
            c = [(q[0] + q[1]) / 2, (q[2] + q[3]) / 2, (q[4] + q[5]) / 2]; tunn = 0 if q[1] - q[0] < q[5] - q[4] else 1
            vagg = (q[0], 1) if tunn == 0 else (q[4], 1); k = q[6]
            if k.startswith("LightSwitch"):
                for ax, lo, hi, mm in ((0, q[0], q[1], c[2]), (1, q[4], q[5], c[0])):
                    for lage, sida in ((lo, 1), (hi, -1)):
                        P.dekal(f, "hand", ax, lage, sida, (mm - .30, mm + .30), (c[1] - .32, c[1] + .28), (*vand(), 0, 1)) if ax == tunn else None
            elif k.startswith("SO_Skola_Tavla"):                                                                 # kritdamm på väggen runt om och på golvet nedanför
                for lage, sida in ((q[0], 1), (q[1], -1)) if tunn == 0 else ((q[4], 1), (q[5], -1)):
                    mm = c[2] if tunn == 0 else c[0]; P.dekal(f, "krit", tunn, lage, sida, (mm - 1.45, mm + 1.45), (q[2] - .55, q[2] + .25))
                    if tunn == 0 and abs(P.plan(0, lage, (mm - .5, mm + .5), (g + 1.5, g + 2))[0] - lage) < .04 if P.plan(0, lage, (mm - .5, mm + .5), (g + 1.5, g + 2)) else False: golv("krit", lage + sida * .35, mm, .75, 2.6)
            elif k.startswith("SO_Skola_Bank"):
                golv("stol", c[0], c[2], 1.25 + S(0, .2), 1.35 + S(0, .2)); golv("trask", c[0] + S(-.5, .5), c[2] + S(-.4, .4), S(.8, 1.3), S(.8, 1.2)) if r.random() < .35 else None
            elif re_(k): golv("stol", c[0], c[2], q[1] - q[0] + .7, q[5] - q[4] + .7)
            elif k.startswith("Sink"): golv("flack", c[0], c[2], .8, .9), golv("trask", c[0], c[2], 1.2, 1.2)
            elif k.startswith("Radiator"):                                                                       # varm luft drar upp damm längs väggen
                for lage, sida in ((q[0] - .06, 1), (q[1] + .06, -1)) if tunn == 0 else ((q[4] - .06, 1), (q[5] + .06, -1)):
                    P.dekal(f, "gul", tunn, lage, sida, ((c[2] if tunn == 0 else c[0]) - .8, (c[2] if tunn == 0 else c[0]) + .8), (q[3] - .5, q[3] + 1.2))
        # rummen: sockel runt om, stolsryggarnas märken, gulnade partier, stråket från dörren till bänkarna
        for rum, R in D["rum"].items():
            if not R[f]: continue
            a, b_, c, d = R[f]
            if f == 0 and rum == "N6" or f and rum == "MATSAL": continue
            for ax, lage, sida, lo, hi in ((0, a, 1, c, d), (0, b_, -1, c, d), (1, c, 1, a, b_), (1, d, -1, a, b_)):
                remsa("sockel", ax, lage, sida, lo, hi, g + .002, g + .42, 3.8)
                if hi - lo > 2.2 and rum[0] in "NKM": remsa("band", ax, lage, sida, lo, hi, g + .66, g + .98, 4.)
                for k in range(max(1, round((hi - lo) / 3))): m, h = S(lo + .4, hi - .4), S(1.5, 2.3); P.dekal(f, "gul", ax, lage, sida, (m - S(.8, 1.4), m + S(.8, 1.4)), (g + h - .8, g + h + .9), (*vand(), *vand()))
            for k in range(max(2, round((b_ - a) * (d - c) / (9 if any(q[0] == f and q[1] == rum for q in D["gang"]) else 4.5)))): bx, bz = S(1.1, 2.1), S(1.0, 1.9); golv(r.choice(("trask", "trask", "flack", "stol")), S(a + bx / 2, max(a + bx / 2, b_ - bx / 2)), S(c + bz / 2, max(c + bz / 2, d - bz / 2)), bx, bz)
        for ff, rum, p0, PP in D["gang"]:
            if ff != f: continue
            a = p0
            for b_ in PP:
                l = math.hypot(b_[0] - a[0], b_[1] - a[1]); n = max(1, round(l / .7))
                for i in range(n + 1): golv("trask", a[0] + (b_[0] - a[0]) * i / n + S(-.08, .08), a[1] + (b_[1] - a[1]) * i / n + S(-.08, .08), S(1.0, 1.35), S(1.0, 1.35))
                a = b_
    (HERE / "slitplan.json").write_text(json.dumps(P.ut).replace("], [\"", "],\n[\"")); print("rutor per våning", [len(u) for u in P.ut])


def re_(k): return k.startswith(("SO_Skola_Grupprumsbord", "SO_Skola_Matbord", "SO_Skola_Hyvelbank", "SO_Skola_Sybord", "SO_Skola_Musikplats", "SO_Skola_Kateder", "ChairOffice", "Table_02", "TableSmall"))


if __name__ == "__main__":
    atlas(*sys.argv[2:]) if sys.argv[1] == "atlas" else planera(sys.argv[2])
