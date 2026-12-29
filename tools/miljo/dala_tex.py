"""Dalahästens målning: egen kurbits på falurött. Sidoprojektion: u = (x + 1.6) / 3.2, v = y / 3.2 (huvudet mot +x).   python tools\\miljo\\dala_tex.py <ut-mapp>"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
PX, SS, M = 2048, 2, 3.2
N = PX * SS
im = Image.new("RGB", (N, N), (168, 38, 22))
hojd = Image.new("L", (N, N), 0)
D, H = ImageDraw.Draw(im), ImageDraw.Draw(hojd)
VIT, GUL, GRON, LJGRON, BLA, LJBLA, MORK, ROD = (232, 218, 186), (226, 168, 44), (30, 84, 52), (104, 146, 74), (28, 62, 118), (112, 152, 188), (24, 26, 24), (196, 62, 36)
rnd = np.random.default_rng(8)
P = lambda x, y: ((x + 1.6) / M * N, N - y / M * N)


def bez(p, n=60):
    p = np.array(p, float)
    ut = []
    for t in np.linspace(0, 1, n):
        q = p.copy()
        while len(q) > 1:
            q = q[:-1] * (1 - t) + q[1:] * t
        ut.append(q[0])
    return np.array(ut)


def drag(p, b, farg, ljus=None, form="komma", sida=1):
    """Ett penseldrag: droppe som smalnar av. ljus = andra färgen på penselns ena kant."""
    L = bez(p)
    T = np.gradient(L, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    S = np.stack([-T[:, 1], T[:, 0]], 1) * sida
    t = np.linspace(0, 1, len(L))
    w = {"komma": np.sin(math.pi * np.clip(t, 0, 1) ** .55) ** .8 * (1 - .35 * t), "blad": np.sin(math.pi * t) ** .8, "band": np.ones_like(t)}[form] * b / 2
    def poly(a, c, f):
        q = np.concatenate([L + S * (w * a)[:, None], (L + S * (w * c)[:, None])[::-1]])
        pt = [P(*z) for z in q]
        D.polygon(pt, fill=f)
        H.polygon(pt, fill=200)
        if form == "band":
            return
        r = w.max() * .02
    poly(-1, 1, farg)
    if ljus:
        for a, m in ((.05, .35), (.30, .65), (.55, 1)):
            poly(a, .94, tuple(int(x * (1 - m) + y * m) for x, y in zip(farg, ljus)))


def prick(x, y, r, f):
    a, b = P(x, y)
    r = r / M * N
    D.ellipse((a - r, b - r, a + r, b + r), fill=f)
    H.ellipse((a - r, b - r, a + r, b + r), fill=230)


def blomma(x, y, r, f, ljus, mitt=GUL, n=7, vrid=0.):
    for i in range(n):
        a = 2 * math.pi * i / n + vrid
        c, s = math.cos(a), math.sin(a)
        drag([(x + r * .22 * c, y + r * .22 * s), (x + r * .6 * c - r * .25 * s, y + r * .6 * s + r * .25 * c), (x + r * c, y + r * s)], r * .72, f, ljus, "blad")
    prick(x, y, r * .27, mitt)
    prick(x, y, r * .13, MORK)


def ranka(p, b, farg, ljus, blad, n=6, lang=.13):
    """Stjälk med parvisa kommadrag."""
    L = bez(p, 80)
    drag(p, b, farg, None, "band")
    T = np.gradient(L, axis=0)
    for i in range(n):
        k = int(6 + i * 70 / n)
        t = T[k] / np.linalg.norm(T[k])
        q = L[k]
        l = lang * (1 - .45 * i / n)
        for s, f in ((1, blad[i % len(blad)]), (-1, blad[(i + 1) % len(blad)])):
            nn = np.array([-t[1], t[0]]) * s
            e = q + nn * l + t * l * .75
            drag([e, q + nn * l * .85 + t * l * .05, q], l * .36, f[0], f[1], sida=-s)


BL = [(GRON, LJGRON), (VIT, GUL), (BLA, LJBLA)]
# sadeln
yt = 2.02
SA = [(-.42, yt), (-.44, 1.62), (-.30, 1.24), (-.04, 1.08), (.22, 1.24), (.36, 1.62), (.34, yt)]
kant = bez([SA[0], SA[1], SA[2]], 30).tolist() + bez([SA[2], (-.16, 1.05), SA[3]], 14).tolist() + bez([SA[3], (.08, 1.05), SA[4]], 14).tolist() + bez([SA[4], SA[5], SA[6]], 30).tolist()
K = np.array(kant + [(.34, 2.4), (-.42, 2.4)])
c0 = np.array((-.04, 1.65))
for sk, f in ((1.0, VIT), (.93, GRON), (.80, GUL), (.765, BLA)):
    D.polygon([P(*(c0 + (q - c0) * [sk, sk] + (0, 0))) if q[1] < 2.3 else P(c0[0] + (q[0] - c0[0]) * sk, 2.4) for q in K], fill=f)
H.polygon([P(*q) for q in K], fill=170)
KA = np.array(kant)
ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(KA, axis=0), axis=1))]
for s in np.arange(.03, ln[-1], .062):
    q = np.array([np.interp(s, ln, KA[:, 0]), np.interp(s, ln, KA[:, 1])])
    prick(*(c0 + (q - c0) * .865), .016, VIT)
    n = (q - c0) / np.linalg.norm(q - c0)
    prick(*(q + n * .035), .013, GUL)
blomma(-.04, 1.60, .155, ROD, VIT, n=8)
for s in (1, -1):
    drag([(-.04 + s * .28, 1.92), (-.04 + s * .30, 1.72), (-.04 + s * .15, 1.74)], .075, VIT, GUL, sida=-s)
    drag([(-.04 + s * .10, 2.0), (-.04 + s * .20, 1.86), (-.04 + s * .06, 1.79)], .070, LJGRON, VIT, sida=-s)
    drag([(-.04 + s * .22, 1.38), (-.04 + s * .27, 1.55), (-.04 + s * .15, 1.52)], .065, VIT, GUL, sida=s)
    drag([(-.04 + s * .05, 1.19), (-.04 + s * .19, 1.29), (-.04 + s * .06, 1.43)], .060, LJGRON, VIT, sida=s)
drag([(-.04, 1.17), (-.04, 1.28), (-.04, 1.42)], .05, GUL, VIT, "blad")
# bukgjord
for x in (-.095, .015):
    drag([(x, 1.13), (x, .70)], .020, VIT, None, "band")
for y in np.arange(.74, 1.08, .055):
    prick(-.04, y, .017, GUL)


def rem(p, b=.085, hang=True, s0=1):
    """Sele: grönt band med vita kanter, prickar och hängande droppar."""
    drag(p, b, VIT, None, "band"), drag(p, b * .72, GRON, None, "band")
    L = bez(p, 200)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    T = np.gradient(L, axis=0)
    for i, s in enumerate(np.arange(.04, l[-1] - .02, .072)):
        q = np.array([np.interp(s, l, L[:, 0]), np.interp(s, l, L[:, 1])])
        t = np.array([np.interp(s, l, T[:, 0]), np.interp(s, l, T[:, 1])])
        t /= np.linalg.norm(t)
        n = np.array([t[1], -t[0]]) * s0
        prick(*q, .016, GUL if i % 2 else VIT)
        if hang:
            drag([q + n * (b / 2 + .085), q + n * (b / 2 + .05) + t * .008, q + n * (b / 2 + .012)], .036, *((VIT, GUL) if i % 2 else (GUL, VIT)))


rem([(.33, 1.66), (.62, 1.42), (.95, 1.48), (1.5, 1.52)])
rem([(-.42, 1.72), (-.70, 1.58), (-1.02, 1.62), (-1.6, 1.70)])
# bogen och länden: kurbitsrankor
ranka([(.62, 1.02), (.80, 1.10), (.84, 1.24), (.76, 1.33)], .018, GUL, None, BL, 5, .11)
blomma(.62, 1.06, .085, VIT, ROD, GUL, 7)
ranka([(-.60, 1.00), (-.95, .98), (-1.02, 1.26), (-.78, 1.36)], .018, GUL, None, BL, 6, .125)
blomma(-.72, 1.21, .105, VIT, LJBLA, GUL, 8, .2)
# halsens blomst
ranka([(.62, 1.62), (.78, 1.76), (.74, 2.0), (.84, 2.18)], .018, GUL, None, BL, 6, .125)
blomma(.86, 2.19, .075, VIT, ROD, GUL, 7)
# manen: vågiga drag från nackkammen nedåt
for i, t in enumerate(np.linspace(0, 1, 15)):
    q = bez([(.10, 2.02), (.32, 2.22), (.50, 2.72), (.86, 2.98)], 100)[int(t * 99)]
    r = np.array((.23, -.10)) * (1.0 - .25 * t)
    v = np.array((r[1], -r[0]))
    drag([q + r * 1.25 + v * .25, q + r * .75 - v * .28, q + r * .35 + v * .30, q - r * .15], .075, *((VIT, GUL), (GRON, LJGRON), (VIT, LJBLA))[i % 3])
# huvudet: grimma och öga
drag([(1.02, 2.62), (1.12, 2.45), (1.02, 2.18)], .030, VIT, None, "band")
drag([(1.30, 2.62), (1.29, 2.32), (1.17, 2.13)], .030, VIT, None, "band")
drag([(1.09, 2.38), (1.22, 2.31), (1.30, 2.32)], .026, VIT, None, "band")
for p in ((1.085, 2.40), (1.275, 2.31)):
    prick(*p, .032, GUL), prick(*p, .014, GRON)
prick(1.135, 2.575, .050, VIT), prick(1.140, 2.572, .034, MORK), prick(1.152, 2.585, .010, VIT)
drag([(1.06, 2.635), (1.13, 2.665), (1.21, 2.62)], .018, MORK, None, "blad")
prick(1.462, 2.17, .017, MORK)
drag([(1.44, 2.065), (1.39, 2.075), (1.34, 2.11)], .012, MORK, None, "blad")
# svansen: ränder, hovarna: mörk rand
for y in np.arange(1.02, 1.62, .075):
    drag([(-1.6, y), (-1.36, y + .02), (-1.17, y + .06)], .030, VIT if round(y / .075) % 2 else GUL, None, "band")
D.rectangle((0, P(0, .20)[1], N, N), fill=(58, 26, 18))
D.rectangle((0, P(0, .215)[1], N, P(0, .195)[1]), fill=VIT)

rgb = np.asarray(im.resize((PX, PX), Image.LANCZOS), np.float32) / 255
h = np.asarray(hojd.filter(ImageFilter.GaussianBlur(2.5)).resize((PX, PX), Image.LANCZOS), np.float32) / 255
g = lambda a, b: np.asarray(Image.fromarray(rnd.random((a, b)).astype(np.float32)).resize((PX, PX), Image.BICUBIC))
lin = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
fl = .6 * g(9, 9) + .4 * g(40, 40)
pen = .5 * g(700, 40) + .5 * g(1000, 90)                                    # penselstråk längs träet
lin *= (.86 + .20 * fl + .10 * (pen - .5))[..., None]
sol = np.clip((fl - .62) * 2.2, 0, .25)[..., None]                          # lätt solblekt
lin = lin * (1 - sol) + (lin * .7 + .06) * sol
v = 1 - np.arange(PX)[:, None] / PX * 1.0
grå = lin.mean(-1, keepdims=True)
lin = (lin * .84 + grå * .16) * .82                                          # utomhusfärg efter några år, inte lackad leksak
FLAG = .768                                                                  # högre = mindre bortflagad färg
spr = np.asarray(Image.fromarray(((g(300, 14) - .5) * 9).astype(np.float32)))
spr = np.exp(-(spr / .10) ** 2) * np.clip((g(24, 24) - .60) / .10, 0, 1)    # fina torksprickor längs träet
flag = np.clip((g(230, 120) * .5 + g(60, 40) * .5 - FLAG) / .02, 0, 1) * np.clip((g(12, 12) - .55) / .12, 0, 1)      # bortflagad färg
lin = lin * (1 - .75 * spr[..., None])
lin = lin * (1 - flag[..., None]) + np.array([.17, .125, .08]) * (.7 + .6 * pen[..., None]) * flag[..., None]
smuts = np.clip((.42 - v * M) / .42, 0, 1)[..., None] * .35 * (.5 + g(60, 60))[..., None]
lin = lin * (1 - smuts) + np.array([.07, .055, .038]) * smuts
fin = h * 1.4 + pen * 1.6 - 2.2 * spr - 1.6 * flag
dx, dy = np.gradient(fin, axis=1), np.gradient(fin, axis=0)
l = np.sqrt(dx * dx + dy * dy + 1)
sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
ut = Path(sys.argv[1])
b8 = lambda a: (np.clip(a, 0, 1) * 255).round().astype("uint8")
Image.fromarray(b8(np.dstack([sr(lin), .62 + .16 * fl + .10 * flag])), "RGBA").save(ut / "SO_Miljo_Dala_BCR.tif", compression=None)
Image.fromarray(b8(np.dstack([.5 - dx / l * .5, .5 + dy / l * .5, np.zeros_like(h), np.ones_like(h)])), "RGBA").save(ut / "SO_Miljo_Dala_NMO.tif", compression=None)
Image.fromarray(b8(sr(lin))).resize((1100, 1100)).save(ut.parent.parent / "t_dalatex.png")
print("DALA OK flagat", round(float(flag.mean()) * 100, 2), "%")
