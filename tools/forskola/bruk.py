r"""Lätt bruksslitage på möbler, papper, vitvaror och tyg (ägaren 2026-12-29: inte nytt, men inte heller slitet). Anropas av tex.spara.
Upprepade texturer får bara märken utan tydlig form, annars syns mönstret."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G


def b(n, s, seed, m=None):
    a = np.random.default_rng(seed).normal(size=(n, m or n)).astype(np.float32)
    a = G(a, s, mode="wrap")
    return a / a.std()


def streck(h, w, antal, seed, lo, hi, bredd=1, vag=True, tak=255):
    """Fina repor, skarvfria om vag: åt alla håll men mest längs u."""
    q, S = np.random.default_rng(seed), 2
    im = Image.new("L", (w * S, h * S))
    d = ImageDraw.Draw(im)
    for _ in range(antal):
        x, y, L, v = q.random() * w, q.random() * h, lo + (hi - lo) * q.random() ** 2, q.normal() * .5 + (np.pi / 2 if q.random() < .25 else 0)
        P = [(x + L * t * np.cos(v + .25 * t), y + L * t * np.sin(v + .25 * t)) for t in np.linspace(0, 1, 6)]
        c = int(tak * (.35 + .65 * q.random()))
        for ox in ((-w, 0, w) if vag else (0,)):
            for oy in ((-h, 0, h) if vag else (0,)):
                d.line([((px + ox) * S, (py + oy) * S) for px, py in P], fill=c, width=bredd * S - (S > 1))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


mot = lambda a, farg, k: a * (1 - k[..., None]) + np.asarray(farg, np.float32) * k[..., None]


def bjork(a, r):
    """Lackad björk efter några år: gulnad och lite grå, handsmuts i stora mjuka fläckar, tunna repor och små hack."""
    n = len(a)
    a = a * np.array((.935, .915, .865), np.float32)
    a = mot(a, (112, 90, 62), (b(n, 90, 71) - .3).clip(0, 2) * .065 + (b(n, 26, 72) - 1.).clip(0, 2) * .06)
    a = mot(a, (96, 70, 44), streck(n, n, 260, 73, 20, 260) * .42)
    a = mot(a, (246, 228, 190), streck(n, n, 200, 74, 15, 170) * .30)
    hack = G((np.random.default_rng(75).random((n, n)) > .999988).astype(np.float32), (1.3, 3.6), mode="wrap") * 22
    return mot(a, (92, 66, 42), hack.clip(0, .55)), np.broadcast_to(r, (n, n)) + (b(n, 40, 76) * .05).clip(-.06, .14) + .05


def farg(T, r):
    """16 rutor: ljusa ytor får grå hinna och rinnmärken, färgade blir mattare med repor."""
    n = len(T)
    k = n // 4
    r = np.array(np.broadcast_to(r, (n, n)), np.float32)
    for i in range(16):
        y, x = i // 4 * k, i % 4 * k
        t, s = T[y:y + k, x:x + k].copy(), 700 + i * 9
        ljus = t.mean() > 175
        fl = (b(k, 34, s) - .2).clip(0, 2) * .5 + (b(k, 9, s + 1) - .9).clip(0, 2) * .35
        lod = G(np.random.default_rng(s + 2).normal(size=(k, k)).astype(np.float32), (60, 2.2), mode="wrap")
        lod = (lod / lod.std() - .8).clip(0, 2)
        if ljus:
            blank = i == 14                                                       # porslin: bara en svag gul hinna, repor och ränder ser ut som marmor
            t = mot(t * np.array((.955, .945, .905), np.float32), (140, 122, 88), G(fl, 14, mode="wrap") * .11 if blank else fl * .14 + lod * .045)
            if not blank:
                t = mot(t, (92, 86, 78), streck(k, k, 36, s + 3, 8, 60) * .34)
        else:
            t = mot(t, (138, 130, 118) if t.mean() > 60 else (92, 88, 82), fl * .10 + .035)
            t = mot(t, (205, 200, 188) if t.mean() > 60 else (118, 114, 108), streck(k, k, 60, s + 3, 8, 90) * .36)
        T[y:y + k, x:x + k] = t
        r[y:y + k, x:x + k] += fl * .10 + .03
    return T, r.clip(0, 1)


def tyg(T, r):
    """Tvättat och använt: lite blekt, gråare i stora fläckar. Galonrutorna får dessutom skavmärken."""
    n = len(T)
    k = n // 4
    r = np.array(np.broadcast_to(r, (n, n)), np.float32)
    for i in range(16):
        y, x = i // 4 * k, i % 4 * k
        t, s = T[y:y + k, x:x + k].copy(), 900 + i * 9
        gra = t.mean(2, keepdims=True)
        t = (t * .91 + gra * .09) * .965
        t = mot(t, (104, 90, 70), (b(k, 70, s) - .2).clip(0, 2) * .085 + (b(k, 17, s + 1) - 1.2).clip(0, 2) * .11)
        if i in (12, 13):                                                         # galon: bleka skav och mörka märken efter skor
            t = mot(t, (196, 200, 196), (b(k, 30, s + 2) - .8).clip(0, 2) * .11 + streck(k, k, 150, s + 3, 20, 240, 2) * .26)
            t = mot(t, (44, 44, 46), streck(k, k, 34, s + 4, 15, 120, 3) * .34)
            r[y:y + k, x:x + k] += (b(k, 30, s + 2) - .4).clip(0, 2) * .09
        T[y:y + k, x:x + k] = t
    return T, r.clip(0, 1)


PAPPER = ("matsedel", "fodelsedag", "schema", "brev", "hander", "tofflor", "vagg", "teckning", "namn", "alfabet", "siffror", "rum_")


def grafik(a, r, R):
    """Papper och skyltar var för sig: gulnat, tummade kanter, ett vikt hörn, en svag vikning och någon fläck. Husets skylt och böckerna rörs inte."""
    n = len(a)
    r = np.array(np.broadcast_to(r, (n, n)), np.float32)
    for i, (namn, (u0, v0, u1, v1)) in enumerate(sorted(R.items())):
        if not namn.startswith(PAPPER):
            continue
        x0, x1, y0, y1 = round(u0 * n), round(u1 * n), round((1 - v1) * n), round((1 - v0) * n)
        h, w = y1 - y0, x1 - x0
        q, m, plast = np.random.default_rng(1200 + i), min(h, w), namn.startswith("rum_")
        t = a[y0:y1, x0:x1].astype(np.float32).copy()
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        kant = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
        s = 1300 + i * 7
        br = lambda sg, k: b(h, sg, s + k, w)
        t = t * np.array((.955, .935, .87) if not plast else (.95, .94, .915), np.float32)
        t = mot(t, (122, 100, 66), np.exp(-kant / (m * .055)) * (.13 + .07 * br(m * .05, 0)).clip(0, .30) + (br(m * .14, 1) - .2).clip(0, 2) * .055)
        t = mot(t, (112, 88, 58), (br(m * .035, 2) - 1.75).clip(0, 1) * .20)                # fingrar och stänk
        if plast:
            t = mot(t, (238, 234, 224), streck(h, w, 14, s + 3, 10, m * .8, 2, False) * .35)
            t = mot(t, (90, 82, 70), streck(h, w, 12, s + 4, 10, m * .5, 2, False) * .30)
        else:
            cx, cy = (0 if q.random() < .5 else w), (0 if q.random() < .3 else h)             # det vikta hörnet
            vik = abs(xx - cx) * (.7 + .6 * q.random()) + abs(yy - cy) - m * (.13 + .10 * q.random())
            t = mot(t, (96, 82, 60), np.exp(-np.abs(vik) / 2.2) * .42 + ((vik < 0) & (vik > -m * .3)) * .05)
            t = mot(t, (250, 244, 228), np.exp(-np.abs(vik + 4) / 2.0) * .38)
            if q.random() < .6 and m > 150:                                                  # har varit vikt på mitten
                z = (yy - h * (.48 + .04 * q.random()) if h > w * .8 else xx - w * (.48 + .04 * q.random())) + br(m * .1, 5) * 1.0
                t = mot(t, (100, 88, 68), np.exp(-np.abs(z) / 1.8) * .26)
                t = mot(t, (250, 245, 232), np.exp(-np.abs(z - 4) / 2.) * .24)
            t = mot(t, (120, 104, 78), streck(h, w, 7, s + 3, m * .08, m * .5, 2, False) * .26)
        a[y0:y1, x0:x1] = t
        a[y0:y1, x1:x1 + 7], a[y1:y1 + 7, x0:x1] = t[:, -1:], t[-1:]                         # kantbilden utanför rutan ska ha samma ton
    return a, r + .06


def bruk(namn, rgb, rough, R):
    f = {"Bjork": bjork, "Farg": farg, "Tyg": tyg}.get(namn)
    if namn == "Grafik":
        return grafik(np.array(rgb, np.float32), rough, R)
    return f(np.array(rgb, np.float32), rough) if f else (rgb, rough)
