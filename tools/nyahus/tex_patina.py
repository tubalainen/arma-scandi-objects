r"""Gemensamt slitage för alla nya hus: 30 till 40 års väder och bruk, skött men inte nytt.   python tools\nyahus\tex_patina.py   -> .tmp\nyahus\in\SO_Bst_P*_BCR/_A.tif och patina.json

Väggarna har tre band, alla skarvfria i sidled (10 m): fot (1,6 m från marken), mitt (4 m, upprepas uppåt), topp (1,5 m under takfoten)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; UT = ROOT / ".tmp/nyahus/in"; q = np.random.default_rng(77); RUTOR = {}


def brus(h, w, sy, sx, okt=4, wy=True):
    """Skarvfritt brus 0..1 med jämn fördelning; sy, sx = storleken i bildpunkter."""
    s = np.zeros((h, w))
    for o in range(okt):
        a = G(q.normal(size=(h, w)), (max(sy / 2 ** o, .5), max(sx / 2 ** o, .5)), mode=("wrap" if wy else "nearest", "wrap")); s += a / a.std() * .55 ** o
    r = np.sort(s.ravel())[:: max(1, s.size // 4000)]; return np.interp(s, r, np.linspace(0, 1, len(r)))


def steg(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Duk:
    def __init__(s, h, w): s.c, s.a = np.zeros((h, w, 3)), np.zeros((h, w))
    def tvatt(s, farg, a):
        """Lägger en färg ovanpå med täckning a."""
        a = np.clip(a, 0, 1); ny = a + s.a * (1 - a); f = np.asarray(farg, float); s.c = np.where(ny[..., None] > 1e-6, (f * a[..., None] + s.c * (s.a * (1 - a))[..., None]) / np.maximum(ny, 1e-6)[..., None], s.c); s.a = ny; return s


NIVA = {"Ptegel": .74, "Pputs": .82, "Pplat": .95, "Pgolv": .90, "Pdekal": 1., "Pinne": .92, "Pmobel": .85, "Pute": .90, "Pstig": 1.}                         # hela nivån per underlag


def spara(namn, c, a):
    """Färgen breds ut under genomskinliga delar så att kanterna inte får ljus rand i mindre mipmappar."""
    a = a * NIVA[namn]; w = np.maximum(a, 1e-4); b = np.stack([G(c[..., i] * w, 6) / G(w, 6) for i in range(3)], -1); c = np.where(a[..., None] > .02, c, b)
    Image.fromarray(np.dstack([c, np.full(a.shape, .82 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / f"SO_Bst_{namn}_BCR.tif"); Image.fromarray((a * 255).clip(0, 255).astype("uint8")).save(UT / f"SO_Bst_{namn}_A.tif")
    Image.fromarray((c * a[..., None] + np.array((150, 140, 120)) * (1 - a[..., None])).clip(0, 255).astype("uint8")).save(ROOT / f".tmp/nyahus/a_{namn}.jpg", quality=88)


W = 2048; PM = W / 10
SOT, FUKT, MOSSA, KALK = (34, 30, 27), (40, 36, 28), (62, 70, 34), (196, 190, 176)


def vaggar(namn, puts, inne=False):
    H = 1024; hf, hm, ht = 296, 400, 280; m = 8; C, A = np.zeros((H, W, 3)), np.zeros((H, W)); y0 = 0
    fin = lambda h: brus(h, W, 1.5, 1.5, 2)
    def fot(h):
        z = np.linspace(1.6, 0, h)[:, None]; D = Duk(h, W); kant = .30 + .62 * brus(1, W, 1, 190, 4) + .14 * (brus(h, W, 9, 16, 3) - .5)
        D.tvatt((104, 98, 82) if puts else (52, 44, 38), .30 * steg(1.55 - z, 0, 1.2) * (.4 + .6 * brus(h, W, 26, 60)))                                      # stänk och damm
        D.tvatt((78, 74, 58) if puts else FUKT, (.62 if puts else .60) * steg(kant - z, -.05, .34) * (.60 + .4 * fin(h)))                                         # markfukt med ojämn överkant
        ran = np.exp(-((z - kant - .03) / .045) ** 2) * steg(brus(h, W, 10, 40), .50, .85); D.tvatt(KALK if not puts else (205, 198, 178), .34 * ran * fin(h))    # saltrand ovanför fukten
        D.tvatt(MOSSA, .50 * steg(.42 - z, 0, .34) * steg(brus(1, W, 1, 130, 3), .52, .80) * steg(brus(h, W, 5, 6, 3), .38, .70))                                  # mossa och alger fläckvis
        return D
    def mitt(h):
        D = Duk(h, W); r = brus(h, W, h / 7, 95, 5)
        D.tvatt((92, 84, 66) if puts else SOT, (.32 if puts else .36) * steg(r, .30, 1.0) * (.55 + .45 * fin(h)))                                                 # mörka partier
        l = brus(h, W, h / 8, 75, 5); D.tvatt((214, 206, 186) if puts else (190, 158, 134), (.42 if puts else .27) * steg(l, .55, .97) * (.6 + .4 * fin(h)))           # solblekta partier
        D.tvatt((80, 73, 58) if puts else SOT, .22 * steg(brus(h, W, h / 3, 3.2, 3), .60, .98) * steg(brus(h, W, h / 5, 60), .35, .8))                               # lodräta rinnspår
        for _ in range(5 if puts else 7):                                                                                                                      # lagade partier
            cx, cy, a, b = q.uniform(0, W), q.uniform(.2, .8) * h, q.uniform(.12, .42) * PM, q.uniform(.10, .30) * h / 4; dx = (np.arange(W) - cx + W / 2) % W - W / 2; Y = (np.arange(h) - cy)[:, None]
            f = (np.hypot(dx / a, Y / b) + .55 * (brus(h, W, 26, 34, 4) - .5)) if puts else np.maximum(np.abs(dx / a), np.abs(Y / b)) + .30 * (brus(h, W, 8, 14, 3) - .5); D.tvatt((186, 176, 150) if puts else (150, 134, 116), (.13 if puts else .24) * steg(1.0 - f, -.02, .34 if puts else .10))
        return D
    def topp(h):
        d = np.linspace(0, 1.5, h)[:, None]; D = Duk(h, W); langd = .20 + 1.05 * (.45 * brus(1, W, 1, 16, 3) + .55 * brus(1, W, 1, 5, 3)) ** 2 * (.30 + .70 * brus(1, W, 1, 120)); sp = .25 + .75 * brus(h, W, h, 7, 3)
        D.tvatt((74, 68, 54) if puts else SOT, .52 * np.exp(-d / .24) * (.55 + .45 * brus(h, W, 12, 40)))                                                         # sot under takutsprånget
        D.tvatt((78, 72, 57) if puts else SOT, .42 * steg(langd - d, 0, .75) * steg(1.45 - d, 0, .5) * sp * (.8 + .2 * fin(h)))                                            # rinnspår
        if not puts: D.tvatt(KALK, .42 * steg(.75 * brus(1, W, 1, 8, 3) ** 5 - d * .55 + .06, 0, .12) * steg(brus(1, W, 1, 90), .72, .9) * fin(h))                      # kalkutfällning
        return D
    def ifot(h):                                                                              # inne: golvsmuts, skoskrap, stolsryggar och händer
        z = np.linspace(1.6, 0, h)[:, None]; D = Duk(h, W); D.tvatt((96, 84, 62), .20 * steg(1.5 - z, 0, 1.3) * (.4 + .6 * brus(h, W, 40, 80)))
        D.tvatt((58, 50, 39), .52 * steg(.17 + .16 * brus(1, W, 1, 90, 4) - z, 0, .17) * (.6 + .4 * brus(h, W, 8, 14)))
        D.tvatt((40, 36, 32), .60 * steg(brus(h, W, 1.6, 26, 2), .955, .992) * steg(.50 - np.abs(z - .20), .16, .40) * steg(brus(1, W, 1, 70, 3), .42, .72)); D.tvatt((62, 54, 44), .50 * steg(brus(h, W, 1.8, 34, 2), .93, .99) * np.exp(-((z - .84) / .07) ** 2) * steg(brus(1, W, 1, 60, 3), .50, .80))
        D.tvatt((74, 62, 44), .20 * np.exp(-((z - 1.16) / .22) ** 2) * steg(brus(h, W, 16, 60, 4), .55, .98)); return D
    def imitt(h):
        D = Duk(h, W); D.tvatt((112, 92, 58), .15 * steg(brus(h, W, h / 3, 240, 4), .20, 1.) * (.8 + .2 * brus(h, W, 5, 5))); D.tvatt((206, 198, 176), .09 * steg(brus(h, W, h / 4, 160, 4), .55, .98)); D.tvatt((78, 68, 52), .08 * steg(brus(h, W, h / 3, 5, 3), .66, .98) * steg(brus(h, W, h / 5, 70), .45, .85)); D.tvatt((66, 60, 50), .22 * steg(brus(h, W, 2.2, 2.2, 3), .992, .9998)); return D
    def itopp(h): d = np.linspace(0, 1.5, h)[:, None]; D = Duk(h, W); D.tvatt((86, 74, 52), .42 * np.exp(-d / (.10 + .30 * brus(1, W, 1, 100, 4))) * (.6 + .4 * brus(h, W, 16, 50))); return D
    if inne: fot, mitt, topp = ifot, imitt, itopp
    for n, h, f, wrap in (("fot", hf, fot, 0), ("mitt", hm, mitt, 1), ("topp", ht, topp, 0)):
        D = f(h); c, a = (np.pad(x, ((m, m), (0, 0)) + ((0, 0),) * (x.ndim - 2), mode="wrap" if wrap else "edge") for x in (D.c, D.a)); C[y0:y0 + h + 2 * m], A[y0:y0 + h + 2 * m] = c, a; RUTOR[f"{namn}_{n}"] = [1 - (y0 + m + h) / H, 1 - (y0 + m) / H]; y0 += h + 2 * m
    assert y0 <= H, y0
    spara(namn, C, A)


def plat():
    """Takplåt 4 x 4 m, falsar var 0,5 m."""
    n = 1024; D = Duk(n, n); x = (np.arange(n) / n * 4)[None]; f = np.abs((x + .25) % .5 - .25); p = np.repeat(q.uniform(0, 1, 8), n // 8)[None]
    D.tvatt((150, 140, 126), .15 * (.35 + .65 * p) * steg(brus(n, n, 90, 70, 5), .30, .95)); D.tvatt((40, 36, 31), .34 * steg(brus(n, n, 110, 34, 5), .50, .97)); D.tvatt((38, 34, 28), .50 * np.exp(-(f / .028) ** 2) * (.4 + .6 * brus(n, n, 40, 6)))
    D.tvatt((104, 58, 34), .62 * np.exp(-(f / .05) ** 2) * steg(brus(n, n, 14, 5, 3), .88, .99)); D.tvatt((104, 62, 40), .5 * steg(brus(n, n, 4, 3, 3), .982, .999)); D.tvatt((66, 72, 42), .30 * steg(brus(n, n, 26, 26, 4), .86, .99)); spara("Pplat", D.c, D.a)


def golv(namn="Pgolv", ute=False):
    """Golvsmuts 4 x 4 m: jämn slitageton, repor och små fläckar. Stråken där folk går och kör läggs för sig, se stigar. ute = altaner, kajer och tak: väder i stora mjuka partier."""
    n = 1024; D = Duk(n, n)
    if ute: D.tvatt((58, 53, 45), .12 + .16 * steg(brus(n, n, 150, 150, 6), .25, 1.) * (.6 + .4 * brus(n, n, 8, 8))); D.tvatt((150, 142, 126), .13 * steg(brus(n, n, 90, 120, 6), .55, .98)); D.tvatt(MOSSA, .16 * steg(brus(n, n, 14, 14, 5), .90, 1.))
    else: D.tvatt((66, 59, 48), .13 + .06 * brus(n, n, 190, 190, 3) + .05 * brus(n, n, 5, 5, 3)); D.tvatt((58, 50, 40), .22 * steg(brus(n, n, 2.4, 2.4, 3), .90, .995))
    r = np.zeros((n, n))
    from PIL import ImageDraw
    im = Image.new("L", (n, n)); d = ImageDraw.Draw(im)
    for _ in range(90): x, y, v, L = *q.uniform(0, n, 2), q.uniform(0, 6.28), q.uniform(15, 130); b = q.uniform(-.5, .5); P = [(x + L * s * np.cos(v + b * s), y + L * s * np.sin(v + b * s)) for s in np.linspace(0, 1, 9)]; [d.line([(a + i, c + j) for a, c in P], fill=int(q.uniform(60, 200)), width=int(q.integers(1, 3))) for i in (-n, 0, n) for j in (-n, 0, n)]
    D.tvatt((36, 34, 32), .34 * G(np.asarray(im) / 255., .7, mode="wrap")); D.tvatt((34, 30, 26), .34 * steg(brus(n, n, 3.5, 3.5, 3), .982, .999)); spara(namn, D.c, D.a)


def stigar():
    """Stråk längs golvet, 6 m långa och skarvfria i längdled, en rad per sort: gang = skor, dack = ett hjulspår, hem = nött hemgolv, kant = dammet längs väggen."""
    B, h = 2048, 240; m = 8; C, A = np.zeros((1024, B, 3)), np.zeros((1024, B)); Y = np.linspace(-1, 1, h)[:, None]
    for i, n in enumerate(("gang", "dack", "hem", "kant")):
        kant = .30 * (brus(h, B, 26, 60, 4) - .5) + .24 * (brus(1, B, 1, 170, 3) - .5); k = steg(.86 - np.abs(Y) + kant, 0, .62) * steg(1 - np.abs(Y), 0, .16); D = Duk(h, B)
        if n == "gang": D.tvatt((62, 54, 43), .25 * k * (.80 + .20 * brus(h, B, 9, 40, 4))); D.tvatt((44, 38, 31), .10 * k * steg(brus(h, B, 1.6, 30, 3), .72, .98)); D.tvatt((160, 150, 130), .10 * k * steg(brus(h, B, 3, 40, 3), .70, .98))
        elif n == "dack":
            f = steg(.80 - np.abs(Y), 0, .10); ribb = .55 + .45 * (np.abs(((Y + 1) * 3.5) % 1 - .5) > .14); klack = .8 + .2 * np.sin(np.arange(B)[None] / B * 2 * np.pi * 110 + np.abs(Y) * 5); D.tvatt((58, 52, 44), .22 * k); D.tvatt((34, 31, 28), .42 * f * ribb * klack * (.30 + .70 * steg(brus(h, B, 16, 110, 4), .22, .85))); D.a = D.a * steg(1 - np.arange(B)[None] / B, .01, .34)
        elif n == "hem": D.tvatt((74, 60, 42), .22 * k * (.75 + .25 * brus(h, B, 12, 30, 3))); D.tvatt((186, 168, 134), .10 * steg(.5 - np.abs(Y), 0, .5) * steg(brus(h, B, 2, 34, 3), .60, .96))
        else: z = (Y + 1) / 2; D.tvatt((58, 51, 41), .55 * steg(.62 * (.5 + .5 * brus(1, B, 1, 50, 4)) - z, 0, .55) * (.5 + .5 * brus(h, B, 9, 14, 3)))                                 # väggen vid nederkanten i bilden
        y = i * (h + 2 * m) + m; C[y - m:y + h + m], A[y - m:y + h + m] = (np.pad(x, ((m, m), (0, 0)) + ((0, 0),) * (x.ndim - 2), mode="edge") for x in (D.c, D.a)); RUTOR["stig_" + n] = [1 - (y + h) / 1024, 1 - y / 1024]
    spara("Pstig", C, A)


def dekaler():
    """Enskilda märken, en ruta var."""
    B = {}; el = lambda h, w: (np.linspace(-1, 1, h)[:, None], np.linspace(-1, 1, w)[None])
    for i in range(3): h = w = 300; Y, X = el(h, w); r = np.hypot(X, Y) + .55 * (brus(h, w, 34, 34, 4) - .5); D = Duk(h, w); D.tvatt((30, 26, 22), .50 * steg(.78 - r, 0, .30)); D.tvatt((20, 18, 16), .55 * steg(.44 - r, 0, .16)); [D.tvatt((24, 21, 18), .7 * steg(q.uniform(.02, .05) - np.hypot(X - q.uniform(-.8, .8), Y - q.uniform(-.8, .8)), 0, .02)) for _ in range(9)]; B[f"olja{i}"] = D       # oljefläck
    for i in range(2): h, w = 260, 760; Y, X = el(h, w); k = steg(.95 - np.abs(X), 0, .35) * steg(.85 - np.abs(Y + .16 * np.sin(X * 2.4 + i * 2)) - .3 * (brus(h, w, 30, 60) - .5), 0, .55); D = Duk(h, w); D.tvatt((156, 148, 132), .34 * k * (.45 + .55 * brus(h, w, 14, 26))); D.tvatt((46, 42, 36), .34 * k * steg(brus(h, w, 10, 50, 4), .55, .95)); B[f"gang{i}"] = D       # gångstråk
    for i in range(4):
        h, w = 420, 130; Y, X = el(h, w); d = (Y + 1) / 2; s = np.zeros((h, w))
        for _ in range(6): c, b, L = q.uniform(-.6, .6), q.uniform(.03, .14), q.uniform(.35, .98); s = np.maximum(s, np.exp(-((X - c - .02 * np.sin(d * 9 + c * 9)) / (b * (1 + .5 * d))) ** 2) * steg(L - d, 0, .5) * q.uniform(.5, 1))
        B[f"regn{i}"] = Duk(h, w).tvatt((44, 40, 33), .62 * s * (.7 + .3 * brus(h, w, 20, 3)))
        if i < 2: B[f"rost{i}"] = Duk(h, w).tvatt((112, 62, 34), .62 * s * (.6 + .4 * brus(h, w, 20, 3)))
        if i < 2: B[f"kalk{i}"] = Duk(h, w).tvatt(KALK, .46 * s * (.5 + .5 * brus(h, w, 14, 4)))
    for i in range(2):
        h = w = 240; Y, X = el(h, w); r = np.hypot(X, Y); B[f"hand{i}"] = Duk(h, w).tvatt((58, 50, 40), .46 * steg(.95 - r - .5 * (brus(h, w, 22, 22, 4) - .5), 0, .8) * (.4 + .6 * brus(h, w, 9, 9)))   # handsmuts vid strömbrytare
        h, w = 200, 760; Y, X = el(h, w); B[f"skav{i}"] = Duk(h, w).tvatt((52, 47, 41), .40 * steg(brus(h, w, 2.2, 34, 3), .70, .97) * steg(.9 - np.abs(Y) - .3 * brus(h, w, 20, 60), 0, .5) * steg(.97 - np.abs(X), 0, .2)).tvatt((178, 172, 152), .32 * steg(brus(h, w, 1.8, 20, 3), .90, .985) * steg(.8 - np.abs(Y), 0, .5) * steg(.97 - np.abs(X), 0, .2))   # skavd färg
        h, w = 130, 620; Y, X = el(h, w); d = (1 - Y) / 2; B[f"mossa{i}"] = Duk(h, w).tvatt(MOSSA, .85 * steg(.75 * brus(1, w, 1, 40, 3) - d, 0, .22) * steg(brus(h, w, 4, 5, 3), .25, .6) * steg(.98 - np.abs(X), 0, .2))
        from PIL import ImageDraw
        h, w = 460, 260; im = Image.new("L", (w * 2, h * 2)); dr = ImageDraw.Draw(im)                                                                          # hårfina sprickor
        for g in range(3 if i else 2):
            x, y, v = w * q.uniform(.7, 1.3), 6 if g == 0 else h * q.uniform(.3, 1.1), q.uniform(-.3, .3); P = [(x, y)]
            for _ in range(60 if g == 0 else 26): v += q.normal() * .35 - v * .12; x += np.sin(v) * 15; y += np.cos(v) * 14; P.append((x, y))
            dr.line(P, fill=255, width=3 if g == 0 else 2)
        a = np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.; B[f"spricka{i}"] = Duk(h, w).tvatt((92, 84, 68), .20 * G(a, 4) * 6).tvatt((44, 40, 34), .75 * a)
    for i in range(2): h, w = 240, 320; Y, X = el(h, w); f = np.maximum(np.abs(X), np.abs(Y)) + .22 * (brus(h, w, 16, 24, 3) - .5); B[f"lag{i}"] = Duk(h, w).tvatt((204, 196, 172) if i else (150, 142, 120), .17 * steg(.86 - f, 0, .10) * (.8 + .2 * brus(h, w, 3, 26)))           # lagning i avvikande ton
    for i in range(2):                                                                                                                                     # bordsskiva: koppringar, repor, torkade fläckar
        h, w = 260, 440; D = Duk(h, w); yy, xx = np.mgrid[0:h, 0:w]; D.tvatt((64, 46, 30), .30 * steg(brus(h, w, 26, 40, 4), .45, 1.) * steg(np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)), 0, 40)); D.tvatt((60, 44, 30), .30 * steg(brus(h, w, 1.2, 26, 2), .93, .995) * steg(np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)), 0, 40))
        for _ in range(5): cx, cy, r = q.uniform(50, w - 50), q.uniform(50, h - 50), q.uniform(15, 18); v = np.arctan2(yy - cy, xx - cx); D.tvatt((66, 40, 22), .50 * np.exp(-((np.hypot(xx - cx, yy - cy) - r) / 1.6) ** 2) * steg(np.sin(v + q.uniform(0, 6)) + .4 * np.sin(3 * v), -.7, .5))
        B[f"bord{i}"] = D
    h = w = 300; Y, X = el(h, w); e = 1 - np.maximum(np.abs(X), np.abs(Y)); B["glas"] = Duk(h, w).tvatt((112, 104, 86), .62 * np.exp(-e / .10) * (.5 + .5 * brus(h, w, 16, 16)) + .55 * np.exp(-(1 - Y) / .16) * brus(h, w, 14, 20) + .10 * brus(h, w, 60, 40))          # damm och smuts i fönsterkanten
    for i in range(3):                                                                                                                                       # dörrblad: solblekt, nött nertill och vid handtaget (vänster, 1 m upp)
        h, w = 620, 340; z, x = np.linspace(2.4, 0, h)[:, None], np.linspace(0, 1.3, w)[None]; D = Duk(h, w); D.tvatt((150, 160, 142), .10 + .15 * steg(brus(h, w, 150, 120, 3), .1, 1.) * (.5 + .5 * steg(z, 0, 1.6)) + .05 * brus(h, w, 5, 5)); D.tvatt((42, 40, 32), .20 * steg(brus(h, w, 130, 5, 4), .45, 1.) * (.6 + .4 * brus(h, w, 20, 30)))
        D.tvatt((58, 52, 40), .58 * steg(.30 + .22 * brus(1, w, 1, 40) - z, 0, .28) * (.5 + .5 * brus(h, w, 6, 9)));
        k = np.minimum(np.minimum(x, 1.3 - x), np.minimum(z, 2.4 - z)); fl = steg(.030 * brus(h, w, 5, 5, 3) + .004 - k, 0, .008) * steg(brus(h, w, 14, 9), .74, .86); D.tvatt((92, 74, 58), .75 * fl); D.tvatt((104, 74, 52), .85 * steg(brus(h, w, 3.5, 3.5, 2), .985, .996) * steg(.9 - z, 0, .5)); B[f"dorr{i}"] = D
    for i in range(2):                                                                                                                                       # innerdörr: nött lack vid handtaget, sparkmärken nertill, inga rinnspår
        h, w = 500, 280; z, x = np.linspace(2.4, 0, h)[:, None], np.linspace(0, 1.3, w)[None]; D = Duk(h, w); D.tvatt((120, 108, 88), .05 + .08 * brus(h, w, 90, 70, 3))
        D.tvatt((52, 45, 36), .40 * steg(.26 + .10 * brus(1, w, 1, 50) - z, 0, .22) * (.45 + .55 * brus(h, w, 8, 16))); D.tvatt((30, 27, 24), .60 * steg(brus(h, w, 1.6, 15, 2), .88, .98) * steg(.34 - z, 0, .16) * steg(z, .02, .06)); D.tvatt((190, 170, 136), .40 * steg(brus(h, w, 1.3, 20, 2), .93, .99) * steg(.42 - z, 0, .2))
        k = np.minimum(np.minimum(x, 1.3 - x), z); D.tvatt((178, 158, 124), .50 * steg(.016 * brus(h, w, 7, 7, 3) + .004 - k, 0, .007) * steg(brus(h, w, 24, 14), .55, .85)); B[f"idorr{i}"] = D
        h = w = 200; Y, X = el(h, w); r = np.hypot(X, Y); B[f"nott{i}"] = Duk(h, w).tvatt((44, 39, 31), .32 * steg(.92 - r - .30 * (brus(h, w, 24, 24, 3) - .5), 0, .85)).tvatt((150, 144, 126), .26 * steg(.60 - r - .3 * (brus(h, w, 12, 12) - .5), 0, .4) * steg(brus(h, w, 3, 3, 3), .62, .92))      # nött lack kring vred och handtag
        h, w = 640, 26; Y, X = el(h, w); B[f"kant{i}"] = Duk(h, w).tvatt((146, 144, 134), .75 * steg(.55 * brus(h, 1, 7, 1, 3, False) - .12 - np.abs(X), 0, .18) * steg(brus(h, 1, 34, 1, 3, False), .45, .75)).tvatt((60, 54, 44), .25 * steg(1 - np.abs(X), 0, .8) * brus(h, w, 30, 9))                 # kantstötta plåtkanter
    S = 2048; LAGE = None; L = {}
    for n in sorted(B, key=lambda n: -B[n].a.shape[0]):
        h, w = B[n].a.shape; V = list(L.values()); fri = lambda x, y: x + w <= S and y + h <= S and all(x >= c or x + w + 8 <= a or y >= d or y + h + 8 <= b for a, b, c, d in V); y, x = min((y, x) for x in {0, *(v[2] for v in V)} for y in {0, *(v[3] for v in V)} if fri(x, y)); L[n] = (x, y, x + w + 8, y + h + 8)
    H = max(v[3] for v in L.values()); H = 1024 if H <= 1032 else 2048; C, A = np.zeros((H, S, 3)), np.zeros((H, S))
    for n, D in B.items():
        x, y = L[n][:2]; h, w = D.a.shape; kant = np.minimum.outer(np.minimum(np.arange(h), np.arange(h)[::-1]), np.full(w, 99)) if n[:4] in ("dorr", "idor", "glas") else np.full((h, w), 99); C[y:y + h, x:x + w], A[y:y + h, x:x + w] = D.c, D.a; RUTOR[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) / H, (x + w - 1.5) / S, 1 - (y + 1.5) / H]
    print("dekaler", H); spara("Pdekal", C, A)


def mobel():
    """Släta skåp, bord och lådor: jämnt gulnad ton, smuts längs kanterna och nertill, få repor, nötta kanter. kv, hog, lang = stående ytor med nederkanten neråt; kvb, langb = liggande ytor. Nötningen vid handtagen läggs av form.bruk."""
    S = 1024; C, A = np.zeros((S, S, 3)), np.zeros((S, S)); y = 0
    for rad in (((332, 332, "kv", 3),), ((332, 332, "kvb", 1), (160, 332, "hog", 4)), ((504, 150, "lang", 1), (504, 150, "langb", 1))):
        x = 0
        for w, h, n, antal in rad:
            for i in range(antal):
                Y, X = np.mgrid[0:h, 0:w]; t = min(max(w, h), 332); kx, ky = np.minimum(X, w - 1 - X) / t, np.minimum(Y, h - 1 - Y) / t; k_ = np.minimum(kx, ky); D = Duk(h, w); b = lambda a, c, o=4: brus(h, w, a, c, o); z = (h - 1 - Y) / t
                D.tvatt((126, 102, 58), .20 + .05 * b(h / 2, w / 2, 2)); D.tvatt((62, 53, 40), .34 * steg(.030 + .035 * b(60, 60, 3) - k_, 0, .055) * (.55 + .45 * b(9, 9)))
                if n[-1] != "b": D.tvatt((58, 50, 38), .36 * steg(.10 + .08 * brus(1, w, 1, 40, 3) - z, 0, .15) * (.5 + .5 * b(7, 14))); D.tvatt((46, 40, 33), .45 * steg(b(1.4, 14, 2), .95, .99) * steg(.16 - z, 0, .10))
                D.tvatt((196, 188, 168), .26 * steg(b(1.2, 22, 2), .985, .998) * steg(b(40, 40), .55, .80)); D.tvatt((50, 42, 33), .26 * steg(b(1.8, 1.8, 3), .996, .9999))
                D.tvatt((176, 164, 138), .55 * steg(.009 * b(6, 6, 3) + .0010 - k_, 0, .004) * steg(b(26, 26), .60, .86)); C[y:y + h, x:x + w], A[y:y + h, x:x + w] = D.c, D.a; RUTOR[f"{n}{i}"] = [(x + 2) / S, 1 - (y + h - 2) / S, (x + w - 2) / S, 1 - (y + 2) / S]; x += w + 8
        y += rad[0][1] + 8
    spara("Pmobel", C, A)


vaggar("Pinne", True, True); mobel(); vaggar("Ptegel", False); vaggar("Pputs", True); plat(); golv(); golv("Pute", True); stigar(); dekaler()
(HERE / "patina.json").write_text(json.dumps(RUTOR, indent=1)); print("klart", len(RUTOR))
