r"""Stenläggningen på Residensstadens torg: gatsten i bågar, rött band och mörk kant. Egna texturer, räknade fram här.

    python tools\miljo\residens_tex.py <ut-mapp>
Ger res_<bage|rod|mork>_{farg,hojd}.png. Rutan är 2,8 x 2,8 m och går att upprepa åt båda hållen."""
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


def stenar(rad, kol, d, FARG, vikt, namn, fog=(.23, .21, .18), spill=.05):
    """rad, kol = heltal per bildpunkt. d = avstånd in till fogen i meter."""
    nyckel = (rad * 97 + kol).astype(np.int64)
    u, ix = np.unique(nyckel, return_inverse=True)
    ix = ix.reshape(PX, PX)
    val = np.array(FARG)[rng.choice(len(FARG), len(u), p=np.array(vikt) / sum(vikt))]
    val = val * rng.normal(1, .10, (len(u), 1)) * rng.normal(1, spill / 2, (len(u), 3))
    d = d - .0045 - .0035 * brus(90, 3)                                     # ojämna fogar
    kull = np.clip(d / .022, 0, 1)
    kull = 1 - (1 - kull) ** 2.2                                            # rundade kanter
    korn, flack, stor = brus(512, 2), brus(40, 4), brus(5, 3)
    h = kull * (.012 + rng.normal(0, .0014, len(u))[ix]) + .0012 * (brus(150, 3) - .5) * kull + .0015 * brus(300, 2) * (1 - kull)
    f = val[ix] * (.80 + .22 * korn + .22 * (flack - .5) + .16 * (stor - .5))[..., None]
    sand = np.array(fog) * (.72 + .5 * brus(256, 3))[..., None]
    gront = np.clip((stor - .60) * 3, 0, 1) * .45                            # lite mossa i en del av fogarna
    sand = sand * (1 - gront[..., None]) + np.array((.13, .15, .07)) * gront[..., None]
    m = np.clip(d / .006, 0, 1)[..., None]
    f = sand * (1 - m) + f * m
    f *= (.62 + .38 * np.clip(h / .012, 0, 1))[..., None]                    # smuts i fogarna
    Image.fromarray((np.clip(f, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(f"{sys.argv[1]}/res_{namn}_farg.png")
    Image.fromarray((np.clip(h / .016, 0, 1) * 65535).astype(np.uint16)).save(f"{sys.argv[1]}/res_{namn}_hojd.png")
    print(namn, "medelfärg", f.mean((0, 1)).round(3), "stenar", len(u))


GRA, ROD, MORK = [(.30, .27, .24), (.36, .33, .30), (.25, .24, .23)], [(.33, .20, .16), (.38, .25, .20), (.29, .17, .14)], [(.115, .12, .125), (.15, .155, .16), (.09, .095, .10)]
# bågar: kolumner på 1,4 m, varje rad är samma båge flyttad 0,1 m
W, R = 1.4, 1.4 / 2 ** .5
kn = np.floor(X / W)
x = X - (kn + .5) * W + .006 * (brus(24, 2) - .5)
th = np.arcsin(np.clip(x / R, -1, 1))
t = (Y - R * np.cos(th) + .010 * (brus(24, 2) - .5)) / .1
rad = np.floor(t)
fr = t - rad
rad = rad % 28
NS = 15
s = (th / (np.pi / 2) + .5) * NS + .5 * (rad % 2) + rng.normal(0, .10, 28 * 2)[(rad + 28 * kn).astype(int)]
kol = np.floor(s)
fs = s - kol
dt = np.minimum(fr, 1 - fr) * .1 * np.cos(th)
ds = np.minimum(fs, 1 - fs) * (np.pi / 2 * R / NS)
dk = (W / 2 - abs(x)) + .0085                                                # skarven mellan två kolumner
stenar(rad + 100 * kn, kol + 3, np.minimum(np.minimum(dt, ds), dk), GRA + ROD + MORK[1:2], (3, 3, 2, 1.7, 1.5, 1.2, .5), "bage")
for namn, F, by, bx in (("rod", ROD, .1, .14), ("mork", MORK, .1, .14)):     # raka rader i förband
    y = Y + .010 * (brus(24, 2) - .5)
    rad = np.floor(y / by)
    fr = y / by - rad
    rad = rad % 28
    s = (X + .008 * (brus(24, 2) - .5)) / bx + .5 * (rad % 2) + rng.normal(0, .08, 28)[rad.astype(int)]
    kol = np.floor(s)
    fs = s - kol
    stenar(rad, kol % 20, np.minimum(np.minimum(fr, 1 - fr) * by, np.minimum(fs, 1 - fs) * bx), F, (3, 2, 2), namn)
