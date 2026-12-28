r"""Lekplatsens egna texturer: väderbitet impregnerat trä, stockände, sandlådesand, slagtålig plast (HDPE) och skylten.

    python tools\utemiljo\make_lekplats.py [tra ande sand plast skylt]   -> .tmp\lekplats\in\Data\SO_Utemiljo_Lek*_{BCR,NMO}.tif

Källor: kalla\lek_*_nb3.png (Nano Banana 3, 2026-12-28), i sin egen upplösning (beskärs, skalas inte). Plast och skylt ritas här.
BCR: alfa = strävhet. NMO: R/G = normal (OpenGL), B = metall, alfa = AO.
Trä: ådringen löper längs u. En upprepning = 1,2 x 0,6 m (4096 x 2048).
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / ".tmp/lekplats/in/Data"
OUT.mkdir(parents=True, exist_ok=True)
VAL = sys.argv[1:] or ["tra", "ande", "sand", "plast", "skylt"]
rng = np.random.default_rng(11)
las = lambda n: np.asarray(Image.open(HERE / f"kalla/lek_{n}_nb3.png").convert("RGB"), np.float32)
lum = lambda a: a @ np.array([.2126, .7152, .0722], np.float32)


def skarv(a, n):
    """Upprepningsbar i axel 0: de sista n raderna blandas över de första n längs den billigaste skarven."""
    H = len(a) - n
    A, B = a[:n], a[H:H + n]                              # B fortsätter bildens slut, A är bildens början
    e = ((A - B) ** 2).sum(2)
    D = e.copy()
    for x in range(1, e.shape[1]):
        p = D[:, x - 1]
        D[:, x] += np.minimum(p, np.minimum(np.r_[np.inf, p[:-1]], np.r_[p[1:], np.inf]))
    y = np.empty(e.shape[1], int)
    y[-1] = D[n // 6:-n // 6, -1].argmin() + n // 6
    for x in range(e.shape[1] - 2, -1, -1):
        lo = max(0, y[x + 1] - 1)
        y[x] = lo + D[lo:y[x + 1] + 2, x].argmin()
    w = np.clip((np.arange(n)[:, None] - y[None]) / 24 + .5, 0, 1)[..., None]
    w[0], w[-1] = 0, 1
    ut = a[:H].copy()
    ut[:n] = B * (1 - w) + A * w
    return ut


def jamna(a, s, k):
    """Tar bort andelen k av de stora ljusskillnaderna, annars syns upprepningen."""
    l = lum(a)
    lag = G(l, s, mode="wrap")
    return a * (1 - k + k * l.mean() / lag)[..., None]


def spara(namn, rgb, rough, h, styrka, ao):
    """h = höjd i bildpunkter."""
    bild = np.dstack([rgb, np.broadcast_to(rough, rgb.shape[:2]) * 255]).clip(0, 255).astype("uint8")
    Image.fromarray(bild, "RGBA").save(OUT / f"SO_Utemiljo_{namn}_BCR.tif", compression=None)
    if h is None:
        return
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * styrka, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * styrka
    L = np.sqrt(dx * dx + dy * dy + 1)
    n = np.dstack([-dx / L * .5 + .5, dy / L * .5 + .5, np.zeros_like(h), np.broadcast_to(ao, h.shape)]) * 255      # bildens y pekar nedåt
    Image.fromarray(n.round().clip(0, 255).astype("uint8"), "RGBA").save(OUT / f"SO_Utemiljo_{namn}_NMO.tif", compression=None)


if "tra" in VAL:
    a = las("tra")
    a = skarv(a[900:900 + 2048 + 420], 420)
    a = np.concatenate([a, a[:, :0]], 1)
    b = skarv(np.concatenate([a, a[:, :1]], 1).transpose(1, 0, 2)[:4096], 360).transpose(1, 0, 2)   # 3736 brett: resten fylls med en bit till
    # tillbaka till 4096 utan att skala: sträck bara i skarvbandet genom att lägga in ett eget stycke ur bildens nedre del
    c = las("tra")[3000 - 2048 + 0:3000]
    fyll = c[:, 1200:1200 + 360 + 2 * 300]
    ihop = np.concatenate([b, fyll[:, :0]], 1)
    x0 = b.shape[1] - 300
    band = np.linspace(0, 1, 300, dtype=np.float32)[None, :, None]
    ut = np.empty((2048, 4096, 3), np.float32)
    ut[:, :x0] = b[:, :x0]
    ut[:, x0:x0 + 300] = b[:, x0:] * (1 - band) + fyll[:, :300] * band
    ut[:, x0 + 300:] = fyll[:, 300:660]
    ut[:, :300] = fyll[:, 660:960] * (1 - band) + ut[:, :300] * band
    a = jamna(ut, 160, .55)
    l = lum(a)
    hp = l - G(l, 14, mode="wrap")
    spr = np.clip(-(l - G(l, 40, mode="wrap")) - 42, 0, 60) / 60                    # sprickorna
    h = G(hp, .8, mode="wrap") * .035 - G(spr, 1.2, mode="wrap") * 5
    rough = .86 + .08 * np.clip(hp / 40, -1, 1)
    spara("LekTra", a, rough, h, 1.0, 1 - .75 * G(spr, 2, mode="wrap"))
if "ande" in VAL:
    a = las("ande")
    H, W = a.shape[:2]
    yy, xx = np.mgrid[:H, :W]
    dx, dy = xx - W / 2 + .5, yy - H / 2 + .5
    r = np.hypot(dx, dy)
    R = W / 2 * .965                                                          # utanför stocken: kantens färg, annars svart rand i mipnivåerna
    k = np.where(r > R, (2 * R - r).clip(R * .6) / np.maximum(r, 1), 1)
    sx, sy = (W / 2 + dx * k).round().astype(int).clip(0, W - 1), (H / 2 + dy * k).round().astype(int).clip(0, H - 1)
    a = a[sy, sx]
    l = lum(a)
    hp = l - G(l, 12)
    spr = np.clip(-(l - G(l, 40)) - 45, 0, 60) / 60
    spara("LekAnde", a * .92, .9, G(hp, 1) * .03 - G(spr, 1.2) * 5, 1.0, 1 - .8 * G(spr, 2))
if "sand" in VAL:                                                             # läggs en gång över hela lådan, behöver inte upprepas
    a = las("sand")
    l = lum(a)
    h = G(l - G(l, 10), .8) * .05 + (G(l, 10) - G(l, 90)) * .10
    fukt = np.clip((G(l, 90) - G(l, 20)) / 60, 0, 1)
    spara("LekSand", a, .95 - .18 * fukt, h, 1.0, 1.0)

N = 2048


def brus(s, seed):
    b = G(np.random.default_rng(seed).normal(size=(N, N)).astype(np.float32), s, mode="wrap")
    return b / b.std()


def repor(antal, langd, vinkel, spr, bredd, seed):
    """Tunna repor som går att upprepa åt båda hållen."""
    q = np.random.default_rng(seed)
    im = Image.new("L", (N, N), 0)
    d = ImageDraw.Draw(im)
    for _ in range(antal):
        x, y, L, v, t = q.uniform(0, N), q.uniform(0, N), langd * q.lognormal(0, .6), np.radians(vinkel + q.normal(0, spr)), int(q.integers(40, 256))
        b = q.normal(0, .12)
        P = [(x + L * s * np.cos(v + b * s), y + L * s * np.sin(v + b * s)) for s in np.linspace(0, 1, 7)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d.line([(p[0] + ox, p[1] + oy) for p in P], fill=t, width=bredd)
    return np.asarray(im, np.float32) / 255


if "plast" in VAL:                                                            # en upprepning = 1 m; färgen kommer ur materialet
    blek = brus(170, 1) * .035 + brus(40, 2) * .015                           # solblekt och ojämnt
    smuts = np.clip(brus(70, 3) * .6 + brus(9, 4) * .22 - .9, 0, 2) / 2
    r1, r2 = repor(420, 90, 20, 60, 1, 5), repor(70, 170, 75, 40, 2, 6)
    prick = np.clip(brus(1.6, 7) - 3.3, 0, 1)
    v = .80 + blek + .10 * np.maximum(r1 * .6, r2) - .20 * smuts - .15 * prick
    rgb = v[..., None] * 255 * (1 + smuts[..., None] * np.array([.02, -.02, -.10]))
    h = brus(3.5, 8) * .05 + brus(1.2, 9) * .04 - G(np.maximum(r1 * .5, r2), .7, mode="wrap") * 1.4
    spara("LekPlast", rgb, .56 + .22 * smuts + .10 * np.maximum(r1, r2) + .03 * brus(30, 10), h, 1.0, 1 - .15 * smuts)

if "skylt" in VAL:                                                            # 0,55 x 0,70 m: 1609 x 2048, till höger om den aluminium
    F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)
    W, H, k = 1609, 2048, 2
    BLA, GUL, VIT, MORK = (16, 82, 146), (247, 196, 36), (243, 243, 238), (28, 32, 40)
    im = Image.new("RGB", (W * k, H * k), BLA)
    d = ImageDraw.Draw(im)
    P = lambda *v: [q * k for q in v]

    def text(x, y, t, f, s, c, ank="mm", maxb=None):
        while maxb and d.textlength(t, F(f, s * k)) > maxb * k:
            s -= 2
        d.text((x * k, y * k), t, font=F(f, s * k), fill=c, anchor=ank)
    d.rounded_rectangle(P(26, 26, W - 26, H - 26), 60 * k, outline=VIT, width=10 * k)
    text(W / 2, 175, "LEKPLATS", "bahnschrift.ttf", 250, VIT, maxb=1360)
    # barn på gunga och barn med boll, som piktogram
    d.rounded_rectangle(P(110, 330, W - 110, 1090), 40 * k, fill=VIT)
    lin = lambda pts, b, c=MORK: (d.line([(x * k, y * k) for x, y in pts], fill=c, width=b * k, joint="curve"),
                                  [d.ellipse([(x - b / 2) * k, (y - b / 2) * k, (x + b / 2) * k, (y + b / 2) * k], fill=c) for x, y in pts])
    cirk = lambda x, y, r, c=MORK: d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=c)
    lin([(200, 400), (820, 400)], 26, BLA), lin([(240, 400), (180, 1030)], 22, BLA), lin([(780, 400), (840, 1030)], 22, BLA)
    lin([(500, 400), (640, 850)], 9), lin([(560, 870), (720, 830)], 20)
    cirk(560, 590, 52), lin([(580, 680), (636, 830)], 62), lin([(636, 830), (770, 800), (830, 890)], 40), lin([(588, 700), (650, 740), (606, 742)], 26)
    cirk(1130, 520, 58), lin([(1130, 640), (1110, 800)], 80), lin([(1100, 800), (1040, 900), (1050, 1030)], 42), lin([(1124, 800), (1200, 890), (1290, 930)], 42)
    lin([(1110, 640), (1010, 730), (960, 690)], 30), lin([(1150, 640), (1240, 700), (1310, 640)], 30), cirk(1390, 960, 62, GUL)
    d.arc([(1390 - 62) * k, (960 - 62) * k, (1390 + 62) * k, (960 + 62) * k], 0, 360, fill=MORK, width=7 * k)
    R = (("Barn under 6 år leker i vuxnas sällskap.", "arial.ttf"), ("Hundar får inte vistas på lekplatsen.", "arial.ttf"), ("Ta med skräpet hem eller släng det i papperskorgen.", "arial.ttf"))
    for i, (t, f) in enumerate(R):
        cirk(165, 1200 + i * 100, 13, GUL)
        text(210, 1200 + i * 100, t, f, 62, VIT, "lm", 1270)
    d.rounded_rectangle(P(110, 1500, W - 110, 1730), 30 * k, fill=GUL)
    text(W / 2, 1565, "Är något trasigt? Ring kommunens felanmälan", "arialbd.ttf", 58, MORK, maxb=1300)
    text(W / 2, 1660, "0980-319 260", "arialbd.ttf", 100, MORK)
    text(150, 1830, "Nödsituation: ring 112", "arialbd.ttf", 62, VIT, "lm")
    text(150, 1925, "Lekplats 14  Näsbro kommun", "arial.ttf", 54, VIT, "lm")
    im = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
    ut = np.full((N, N, 3), 168, np.float32)
    ut[:, :W] = im
    kant = np.minimum(np.minimum(np.arange(W), W - 1 - np.arange(W))[None], np.minimum(np.arange(H), H - 1 - np.arange(H))[:, None]).astype(np.float32)
    kant = np.pad(kant, ((0, 0), (0, N - W)), constant_values=400)
    # solblekt, smutsränder nedåt, repor ned till plåten, smuts längs kanterna
    ut = ut * .90 + np.array([205, 208, 208], np.float32) * .10
    ut *= (1 + brus(200, 21) * .03 + brus(1.0, 22) * .008)[..., None]
    rand = np.random.default_rng(23).normal(size=(N, N)).astype(np.float32)
    rand = G(rand, (190, 5), mode="wrap")
    rand = np.clip(rand / rand.std() - .7, 0, 2) / 2 * np.linspace(.25, 1, N)[:, None]
    smuts = np.clip(rand * .38 + np.exp(-kant / 26) * (.40 + .12 * brus(30, 24)) + np.clip(brus(26, 25) - 1.9, 0, 1) * .3, 0, .75)
    ut = ut * (1 - smuts[..., None]) + np.array([88, 88, 70], np.float32) * smuts[..., None]
    r = np.maximum(repor(60, 150, 35, 50, 2, 26) * .55, np.clip(np.exp(-kant / 7) * (brus(14, 27) - .4), 0, 1))
    ut = ut * (1 - r[..., None]) + 176 * r[..., None]
    spara("LekSkylt", ut, .42 + .35 * smuts + .1 * r, None, 0, 1)
for f in sorted(OUT.glob("*.tif")):
    print(f.name, Image.open(f).size, round(f.stat().st_size / 1e6, 1), "MB")
