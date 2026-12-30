r"""Stenläggningen på Residensstadens torg: gatsten i bågar, rött band och mörk kant. Egna texturer, räknade fram här.

    python tools\miljo\residens_tex.py <ut-mapp>
Ger res_<bage|rod|mork>_{farg,hojd}.png till skissen och SO_Miljo_Res<Bage|Rod|Mork>_{BCR,NMO}.tif + SO_Miljo_ResTorg_MCR.tif till spelet (i <ut-mapp>/fbx/Data).
Rutan är 2,8 x 2,8 m och går att upprepa åt båda hållen. Smågatsten: nästan kvadratisk, 7-10 cm. MCR-kartan täcker hela torget och bryter upprepningen."""
import sys
import numpy as np
from PIL import Image
PX, L = 2048, 2.8
rng = np.random.default_rng(1905)
Y, X = (np.mgrid[0:PX, 0:PX] + .5) * (L / PX)


def brus(n, okt=4):
    """Upprepbart brus 0..1 med n rutor över bilden."""
    ut, a = np.zeros((PX, PX)), 1.
    for _ in range(okt):
        g = rng.random((n, n))
        g = np.pad(g, ((0, 1), (0, 1)), mode="wrap")
        t = np.arange(PX) * n / PX
        i, f = t.astype(int), t % 1
        f = f * f * (3 - 2 * f)
        r = g[i] * (1 - f[:, None]) + g[i + 1] * f[:, None]
        ut += a * (r[:, i] * (1 - f) + r[:, i + 1] * f)
        n, a = min(n * 2, PX // 2), a * .5
    return (ut - ut.min()) / (ut.max() - ut.min())


def stenar(rad, kol, dt, ds, FARG, vikt, namn, fog=(.120, .105, .085), spill=.05):
    """rad, kol = heltal per bildpunkt. dt, ds = avstånd till fogen tvärs och längs raden, i meter."""
    nyckel = (rad * 97 + kol).astype(np.int64)
    u, ix = np.unique(nyckel, return_inverse=True)
    ix = ix.reshape(PX, PX)
    val = np.array(FARG)[rng.choice(len(FARG), len(u), p=np.array(vikt) / sum(vikt))]
    val = val * rng.normal(1, .12, (len(u), 1)) * rng.normal(1, spill / 2, (len(u), 3))
    a, b = rng.uniform(.0035, .0085, len(u))[ix], rng.uniform(.0035, .0085, len(u))[ix]
    kant = .0075 * (brus(110, 3) - .5) + .0040 * (brus(420, 2) - .5)         # kluvna, ojämna kanter
    dt, ds = dt - a + kant, ds - b + kant
    r = rng.uniform(.010, .021, len(u))[ix]                                 # rundade hörn, olika på varje sten
    d = np.where((dt < r) & (ds < r), r - np.hypot(np.maximum(0, r - dt), np.maximum(0, r - ds)), np.minimum(dt, ds))
    kull = 1 - (1 - np.clip(d / .024, 0, 1)) ** 2.4
    korn, flack, stor = brus(512, 2), brus(40, 4), brus(5, 3)
    lut = rng.normal(0, .0011, len(u))[ix]
    h = kull * (.0125 + rng.normal(0, .0018, len(u))[ix] + lut * brus(28, 1)) + .0030 * (brus(150, 3) - .5) * kull + .0022 * brus(300, 2) * (1 - kull)
    f = val[ix] * (.74 + .24 * korn + .34 * (flack - .5) + .18 * (stor - .5))[..., None]
    sand = np.array(fog) * (.62 + .8 * brus(256, 3))[..., None]
    ljus = np.clip((brus(9, 3) - .55) * 4, 0, 1)[..., None]                  # torr sand i en del fogar
    sand = sand * (1 - ljus) + sand * 1.75 * ljus
    gront = np.clip((stor - .60) * 3, 0, 1)[..., None] * .5                  # lite mossa i en del
    sand = sand * (1 - gront) + np.array((.075, .090, .038)) * gront
    m = np.clip(d / .0045, 0, 1)[..., None]
    f = sand * (1 - m) + f * m
    f *= (.55 + .45 * np.clip(h / .0125, 0, 1))[..., None]                   # smuts runt varje sten
    f = f * (1 - .16 * np.clip((brus(14, 4) - .5) * 3, 0, 1))[..., None]
    sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
    b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")
    Image.fromarray(b8(sr(f))).save(f"{UT}/res_{namn}_farg.png")
    Image.fromarray((np.clip(h / .018, 0, 1) * 65535).astype(np.uint16)).save(f"{UT}/res_{namn}_hojd.png")
    H = h * (PX / L)
    dx, dy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / 2, (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / 2
    l = np.sqrt(dx * dx + dy * dy + 1)
    ro = .80 + .10 * (flack - .5) + .12 * (1 - m[..., 0])
    N = "SO_Miljo_Res" + namn.capitalize()
    Image.fromarray(b8(np.dstack([sr(f), ro])), "RGBA").save(f"{UT}/fbx/Data/{N}_BCR.tif", compression=None)
    ao = .55 + .45 * np.clip(h / .011, 0, 1)
    Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, np.zeros_like(h), ao])), "RGBA").save(f"{UT}/fbx/Data/{N}_NMO.tif", compression=None)
    print(namn, "medelfärg", f.mean((0, 1)).round(3), "stenar", len(u))


UT = sys.argv[1]
GRA = [(.235, .222, .205), (.285, .270, .248), (.190, .186, .182), (.325, .305, .275)]
ROD, MORK = [(.270, .180, .148), (.300, .215, .180), (.225, .148, .124), (.250, .205, .180)], [(.105, .108, .112), (.135, .138, .140), (.082, .085, .090)]
# bågar: kolumner på 1,4 m, varje rad är samma båge flyttad 0,1 m. Stenarna blir smalare mot bågens ändar, så att de förblir kvadratiska
W, V = 1.4, np.radians(39)
R = W / 2 / np.sin(V)
kn = np.floor(X / W)
x = X - (kn + .5) * W + .010 * (brus(24, 2) - .5)
th = np.arcsin(np.clip(x / R, -.95, .95))
t = (Y - R * np.cos(th) + .014 * (brus(24, 2) - .5)) / .1
rad = np.floor(t)
fr = t - rad
rad = rad % 28
NS = 2 * R / .1 * np.arctanh(np.sin(V))
k_ = round(NS) / NS
s = R / .1 * np.arctanh(np.sin(th)) * k_ + round(NS) / 2 + .5 * (rad % 2) + rng.normal(0, .13, 28 * 2)[(rad + 28 * kn).astype(int)]
kol = np.floor(s)
fs = s - kol
dt = np.minimum(fr, 1 - fr) * .1 * np.cos(th)
ds = np.minimum(fs, 1 - fs) * .1 / k_ * np.cos(th)
dk = (W / 2 - abs(x)) + .0085                                                # skarven mellan två kolumner
stenar(rad + 100 * kn, kol + 3, dt, np.minimum(ds, dk), GRA + ROD + MORK[:2], (5, 5, 4, 2, 1.5, 1.2, 1.2, 1.4, .7, .7), "bage")
for namn, F, by, bx in (("rod", ROD, .1, .1), ("mork", MORK, .1, .1)):       # raka rader i förband
    y = Y + .013 * (brus(24, 2) - .5)
    rad = np.floor(y / by)
    fr = y / by - rad
    rad = rad % 28
    s = (X + .012 * (brus(24, 2) - .5)) / bx + .5 * (rad % 2) + rng.normal(0, .11, 28)[rad.astype(int)]
    kol = np.floor(s)
    fs = s - kol
    stenar(rad, kol % 28, np.minimum(fr, 1 - fr) * by, np.minimum(fs, 1 - fs) * bx, F, (3, 2, 2, 1.4)[:len(F)], namn)
# hela torget: stora mjuka fläckar, gångstråk som är ljusare och slitna, mörkare mot kanterna. 128 = ingen ändring, bara nedåt
B, H_ = 1024, 2048                                                           # 52 x 128 m
g = lambda n: np.array(Image.fromarray((brus(n, 5) * 255).astype("u1")).resize((B, H_), 3), "f4") / 255
yy, xx = np.mgrid[0:H_, 0:B]
xm, zm = (xx + .5) / B * 52 - 26, 64 - (yy + .5) / H_ * 128
kant = np.exp(-(26 - abs(xm)) / 1.6) + np.exp(-(64 - abs(zm)) / 1.6)
trad = np.exp(-((abs(xm) - 22.4) / 2.6) ** 2) * np.clip((-4 - zm) / 9 + .5, 0, 1) + np.exp(-((zm - 62.4) / 2.6) ** 2)
v = 1 - .30 * g(5) - .20 * g(23) - .14 * np.clip((g(90) - .55) * 4, 0, 1) - .16 * np.clip(kant, 0, 1) - .14 * trad
v += .10 * np.exp(-(xm / 3.2) ** 2)
fl = np.zeros((H_, B))
for _ in range(900):                                                         # tuggummin, oljefläckar, spill
    cx, cy, r_ = rng.uniform(0, B), rng.uniform(0, H_), rng.uniform(.6, 1.4) if rng.random() < .8 else rng.uniform(3, 9)
    y0, x0 = int(max(0, cy - r_ * 2)), int(max(0, cx - r_ * 2))
    a, b = np.mgrid[y0:min(H_, int(cy + r_ * 2) + 1), x0:min(B, int(cx + r_ * 2) + 1)]
    fl[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = np.maximum(fl[y0:y0 + a.shape[0], x0:x0 + a.shape[1]], np.exp(-((a - cy) ** 2 + (b - cx) ** 2) / r_ ** 2) * rng.uniform(.05, .22))
v = np.clip(v - fl, .35, 1)
ton = np.stack([v, v * (1 - .02 * g(7)), v * (1 - .05 * g(7))], -1)
Image.fromarray(np.dstack([(ton ** (1 / 2.2) * 128).round().astype("u1"), np.full((H_, B), 128, "u1")]), "RGBA").save(f"{UT}/fbx/Data/SO_Miljo_ResTorg_MCR.tif", compression=None)
print("RESTORG OK", round(float(v.mean()), 2))
