r"""Ristningarna på de tre runstenarna: egna slingor, egna djur och egna texter med vikingatidens 16 runor.   python tools\miljo\runsten_tex.py <ut-mapp>
Fyra spalter om 1,25 x 2,5 m: tre framsidor och en ren stenyta (baksida och kanter)."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_form import STEN, B, bage, jamn
SS, PM = 2, 819.2                                                           # översampling, bildpunkter per meter
W, H = 4096, 2048
rit = Image.new("L", (W * SS, H * SS), 0)                                   # ristade linjer
D = ImageDraw.Draw(rit)
# runor i en ruta: x 0-1 åt läsriktningen, y 0 = bandets nederkant, 1 = överkant
S0 = [(.5, 0), (.5, 1)]
RUN = {
    "f": [[(.25, 0), (.25, 1)], [(.25, .30), (.62, .62), (.70, .98)], [(.25, .58), (.45, .75), (.48, .98)]], "u": [[(.2, 0), (.2, 1)], [(.2, .96), (.62, .72), (.78, .38), (.78, 0)]],
    "þ": [[(.3, 0), (.3, 1)], [(.3, .76), (.76, .50), (.3, .24)]], "o": [S0, [(.22, .82), (.80, .60)], [(.22, .56), (.80, .34)]], "r": [[(.22, 0), (.22, 1)], [(.22, .97), (.72, .76), (.30, .48), (.78, 0)]],
    "k": [[(.3, 0), (.3, 1)], [(.3, .42), (.68, .66), (.76, .98)]], "h": [S0, [(.16, .74), (.84, .28)], [(.16, .28), (.84, .74)]], "n": [S0, [(.20, .66), (.80, .38)]], "i": [S0], "a": [S0, [(.20, .38), (.80, .66)]],
    "s": [[(.28, 1), (.28, .55), (.72, .48), (.72, 0)]], "t": [S0, [(.12, .66), (.5, .98), (.88, .66)]], "b": [[(.24, 0), (.24, 1)], [(.24, .96), (.72, .76), (.24, .53), (.76, .28), (.24, .04)]],
    "m": [S0, [(.10, .98), (.20, .68), (.5, .46), (.80, .68), (.90, .98)]], "l": [[(.3, 0), (.3, 1)], [(.3, .97), (.76, .62)]], "R": [S0, [(.10, .02), (.20, .32), (.5, .54), (.80, .32), (.90, .02)]],
}
BR = dict(i=.42, s=.62, m=1.0, R=1.0, h=.86, t=.92)


def linje(sp, P, b, f=255):
    q = [((sp * 1.25 + .625 + x) * PM * SS, (2.5 - .06 - y) * PM * SS) for x, y in P]
    w = max(1, int(b * PM * SS))
    D.line(q, fill=f, width=w, joint="curve")
    for x, y in (q[0], q[-1]):
        D.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=f)


def yta(sp, P, f=0):
    D.polygon([((sp * 1.25 + .625 + x) * PM * SS, (2.5 - .06 - y) * PM * SS) for x, y in P], fill=f)


def ram(P):
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    return T, np.stack([-T[:, 1], T[:, 0]], 1)


def orm(sp, P, b, lin=.011, svans=.25, huvud=True, vand=1):
    """Djurets kropp: två linjer med blank sten emellan, smal svans i början och ett huvud med mandelöga i slutet. Senare delar går över tidigare."""
    P = jamn(P, .01)
    T, N = ram(P)
    n = len(P)
    l = np.arange(n) * .01
    w = b / 2 * np.clip(l / svans, .12, 1) ** .6 if svans else np.full(n, b / 2)
    k = 6
    for i in range(0, n - 1, k):                                            # bit för bit, så att korsningarna blir över och under
        j = min(n, i + k + 2)
        a, c = P[i:j] + N[i:j] * w[i:j, None], P[i:j] - N[i:j] * w[i:j, None]
        yta(sp, np.concatenate([a, c[::-1]]))
        linje(sp, a, lin), linje(sp, c, lin)
    if not huvud:
        return
    o, t, m = P[-1], T[-1], N[-1] * vand
    q = lambda u, v: tuple(o + t * u * b + m * v * b)
    kon = [q(-.05, .5), q(.35, .78), q(.85, .66), q(1.35, .36), q(1.95, .30), q(2.20, .02), q(1.95, -.12), q(1.30, -.18), q(.80, -.44), q(.35, -.62), q(-.05, -.5)]
    kon = np.array(kon)
    kon = np.array([(1 - s) ** 2 * (a + p) / 2 + 2 * s * (1 - s) * p + s * s * (p + c) / 2 for a, p, c in zip(kon[:-2], kon[1:-1], kon[2:]) for s in np.linspace(0, 1, 9)])
    yta(sp, kon), linje(sp, kon, lin * 1.05)
    linje(sp, [q(0, .5), q(.10, .16), q(.06, -.18), q(0, -.5)], lin * .9)    # nackband
    og = [q(.42 + .30 * math.cos(v) * (1.35 if math.cos(v) > 0 else 1), .26 + .17 * math.sin(v)) for v in np.linspace(0, 2 * math.pi, 30)]
    linje(sp, og, lin * .85), linje(sp, [q(.45, .26), q(.47, .26)], lin * 1.5)
    linje(sp, [q(2.05, .02), q(1.5, .06), q(1.05, .02)], lin * .8)           # mun
    linje(sp, [q(.30, .72), q(-.05, 1.02), q(-.55, 1.10), q(-.85, .92)], lin)  # nacktofs
    linje(sp, [q(.10, .62), q(-.20, .80), q(-.62, .84)], lin * .8)
    linje(sp, [q(1.95, .28), q(2.25, .48), q(2.18, .74), q(1.95, .66)], lin * .9)     # läpplob


def runor(sp, P, text):
    """Texten jämnt fördelad i bandet."""
    P = jamn(P, .004)
    T, N = ram(P)
    N = -N                                                                  # läses från slingans insida och ut: stavarna står mot mitten
    N = -N
    d = np.arange(len(P)) * .004
    L = d[-1]
    b = [BR.get(c, .78) if c != ":" else .34 for c in text]
    e = (L - .10) / (sum(b) + .30 * len(b))
    s, inr = .05, B * .5 - .012
    e = min(e, .095)
    s = (L - e * (sum(b) + .30 * len(b))) / 2
    for c, w in zip(text, b):
        pt = lambda x, y: (np.array([np.interp(s + x * w * e, d, P[:, i]) + (2 * y - 1) * inr * np.interp(s + x * w * e, d, N[:, i]) for i in (0, 1)]))
        if c == ":":
            for y in (.34, .66):
                linje(sp, [pt(.48, y), pt(.52, y)], .017)
        else:
            for str_ in RUN[c]:
                f = [str_[0]] + [(a[0] + (z[0] - a[0]) * t, a[1] + (z[1] - a[1]) * t) for a, z in zip(str_, str_[1:]) for t in (.25, .5, .75, 1)]
                linje(sp, [pt(*q) for q in f], .0125)
        s += (w + .30) * e


def bez(*p, n=50):
    ut = []
    for t in np.linspace(0, 1, n):
        q = np.array(p, float)
        while len(q) > 1:
            q = q[:-1] * (1 - t) + q[1:] * t
        ut.append(q[0])
    return np.array(ut)


def cat(P, n=14):
    """Mjuk kurva genom punkterna."""
    P = np.array([P[0]] + list(P) + [P[-1]], float)
    return np.array([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in np.linspace(0, 1, n, endpoint=False)] + [P[-1]])


def kors(sp, x, y, r):
    """Ringkors med vidgade armar."""
    for k in range(4):
        v = k * math.pi / 2
        c, s = math.cos(v), math.sin(v)
        q = lambda u, w: (x + u * c - w * s, y + u * s + w * c)
        yta(sp, [q(.16 * r, .16 * r), q(r, .36 * r), q(r, -.36 * r), q(.16 * r, -.16 * r)])
        linje(sp, [q(.17 * r, .17 * r), q(.55 * r, .17 * r), q(r, .37 * r), q(.92 * r, 0), q(r, -.37 * r), q(.55 * r, -.17 * r), q(.17 * r, -.17 * r)], .010)
        linje(sp, [q(.62 * r * math.cos(a), .62 * r * math.sin(a)) for a in np.linspace(.36, math.pi / 2 - .36, 12)], .010)
    linje(sp, [(x + .09 * r * math.cos(a), y + .09 * r * math.sin(a)) for a in np.linspace(0, 6.3, 20)], .009)


for sp, (k, s) in enumerate(STEN.items()):
    P = bage(s)
    a, y0, tp = s["a"], s["y0"], s["topp"]
    slut = cat([P[-1], (a - .01, y0 - .07), (a - .10, y0 - .14), (a - .22, y0 - .12)])         # nedtill viker huvudet in mot mitten
    borj = cat([(-.02, y0 + .05), (-a * .45, y0 - .10), (-a + .06, y0 - .11), (-a, y0)])
    hel = np.concatenate([borj[:-1], P, slut[1:]])
    orm(sp, hel, B, .012, .35, True, -1)
    runor(sp, P, s["text"])
    linje(sp, [P[0] + [-B / 2, 0], P[0] + [B / 2, 0]], .010), linje(sp, [P[-1] + [-B / 2, 0], P[-1] + [B / 2, 0]], .010)
    if k == "01":
        kors(sp, .02, 1.52, .20)
        orm(sp, cat([(-.20, .52), (.02, .44), (.20, .58), (.12, .78), (-.10, .86), (-.20, 1.02), (-.06, 1.17), (.14, 1.10), (.20, .92), (.04, .74), (-.14, .68)]), .058, .009, .30, True, 1)
    elif k == "02":
        orm(sp, cat([(.26, .52), (.05, .47), (-.18, .58), (-.24, .82), (-.06, 1.00), (.16, 1.06), (.22, 1.22), (.04, 1.32), (-.16, 1.22), (-.20, 1.06)]), .066, .0095, .35, True, 1)
        orm(sp, cat([(-.02, .66), (.16, .66), (.27, .82), (.16, .98), (-.04, 1.14), (-.02, 1.24)]), .046, .0085, .25, True, -1)
    else:
        kors(sp, .03, 1.44, .13)
        sk = cat([(-.215, 1.02), (-.225, .90), (-.17, .77), (0, .72), (.17, .77), (.225, .90), (.215, 1.02)])          # skeppet
        yta(sp, np.concatenate([sk, cat([(.215, 1.02), (.15, .87), (0, .825), (-.15, .87), (-.215, 1.02)])]))
        linje(sp, sk, .011), linje(sp, cat([(-.215, 1.02), (-.15, .87), (0, .825), (.15, .87), (.215, 1.02)]), .010), linje(sp, cat([(-.19, .84), (0, .775), (.19, .84)]), .007)
        for q in (-1, 1):
            linje(sp, [(q * (.215 + .035 * r_ * math.cos(v)) , 1.05 + .035 * r_ * math.sin(v)) for v, r_ in ((t * 9 - 1.6, 1 - .75 * t) for t in np.linspace(0, 1, 24))], .009)
        linje(sp, [(0, .83), (0, 1.22)], .011)
        linje(sp, cat([(-.155, 1.19), (0, 1.205), (.155, 1.19), (.140, 1.06), (.155, .95), (0, .925), (-.155, .95), (-.140, 1.06), (-.155, 1.19)]), .009)
        for q in (-.08, 0.0, .08):
            linje(sp, [(q - .01, 1.195), (q + .01, .935)], .006)
        orm(sp, cat([(.20, .50), (.02, .56), (-.16, .62), (-.22, .52), (-.10, .44), (.04, .52), (.12, .62)]), .046, .008, .25, True, 1)

m = np.asarray(rit.resize((W, H), Image.BOX), np.float32) / 255
rng = np.random.default_rng(4)


def g(sk, det=1):
    ut, amp, tot = 0, 1., 0
    for o in range(det):
        n = max(2, int(W / (sk / 2 ** o)))
        ut = ut + amp * np.asarray(Image.fromarray(rng.random((max(2, n // 2), n)).astype(np.float32)).resize((W, H), Image.BICUBIC))
        tot, amp = tot + amp, amp * .55
    return ut / tot


korn = (rng.random((H, W)) * 255).astype("uint8")
korn = np.asarray(Image.fromarray(korn).filter(ImageFilter.GaussianBlur(1.6)), np.float32)
korn = (korn - korn.mean()) / korn.std()
stor, mel, fin = g(700, 5), g(160, 4), g(40, 3)
ras = [np.array(c, np.float32) for c in ((.205, .196, .184), (.285, .250, .222), (.075, .072, .068))]
f = ras[0] * (1 - np.clip((korn - .3) * 1.2, 0, 1))[..., None] + ras[1] * np.clip((korn - .3) * 1.2, 0, 1)[..., None]
mk = np.clip((-korn - .8) * 1.4, 0, .8)[..., None]
f = f * (1 - mk) + ras[2] * mk
f = f * .55 + np.array((.205, .194, .180)) * .45
f *= (.30 + .56 * stor + .22 * (mel - .5))[..., None]                      # vittrad granit är mörk, inte nybruten
y = 2.5 - .06 - np.arange(H)[:, None] / PM
lav = np.clip((mel - .56) / .05, 0, 1) * np.clip((stor - .47) / .08, 0, 1) * (.5 + .5 * fin)
gul = np.clip((g(110, 4) - .60) / .04, 0, 1) * np.clip((stor - .50) / .08, 0, 1)
moss = np.clip((.30 - y) / .35 + (fin - .5) * 1.6, 0, 1) * .75
rosa = np.clip(m * 1.0, 0, 1)
for a, c, st in ((lav, (.215, .220, .185), .75), (gul, (.23, .18, .055), .30), (moss, (.055, .070, .030), .85)):
    a = (a * st * (1 - .25 * rosa))[..., None]
    f = f * (1 - a) + np.array(c, np.float32) * a
slit = np.clip(.70 + .9 * (fin - .5) + .9 * (mel - .5) - .14 * np.clip(korn, -1, 1), .12, .92) * rosa     # den röda färgen är lite nött
rod = np.array((.190, .034, .022), np.float32) * (.80 + .40 * fin)[..., None]
f = f * (1 - slit[..., None]) + rod * slit[..., None]
djup = np.asarray(rit.resize((W, H), Image.BOX).filter(ImageFilter.GaussianBlur(2.6)), np.float32) / 255
h = -7.5 * djup + 1.1 * mel + .8 * fin + .28 * np.clip(korn, -2, 2)
dx, dy = np.gradient(h, axis=1), np.gradient(h, axis=0)
l = np.sqrt(dx * dx + dy * dy + 1)
sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")
ut = Path(sys.argv[1])
Image.fromarray(b8(np.dstack([sr(f), .86 - .16 * slit])), "RGBA").save(ut / "SO_Miljo_Runsten_BCR.tif", compression=None)
Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, np.zeros_like(h), 1 - .35 * djup])), "RGBA").save(ut / "SO_Miljo_Runsten_NMO.tif", compression=None)
Image.fromarray(b8(sr(f))).resize((2048, 1024)).save(ut.parent.parent / "t_runtex.png")
print("RUN OK")
