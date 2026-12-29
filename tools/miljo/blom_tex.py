r"""Ritar vår egen blomatlas (penséer, ljung, blad) och vattenringen: SO_Miljo_Blom_BCR/_A.tif och SO_Miljo_FontRing_BCR.tif.

    python tools\miljo\blom_tex.py <mapp> [<ark.png>]
Rutnät 4 x 4 (0,0 uppe till vänster). RUTA används av torget.py och senare av rabatterna."""
import json, math, sys
from pathlib import Path
import numpy as np
try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:                                                         # Blender har inte PIL och behöver bara RUTA och uv
    Image = None
N, S = 256, 3                                                                # rutans storlek, översampling
RUTA = {"pense_bla": (0, 0, 1, 1), "pense_gul": (1, 0, 1, 1), "pense_vit": (2, 0, 1, 1), "blad": (3, 0, 1, 1),
        "ljung1": (0, 1, 1, 2), "ljung2": (1, 1, 1, 2), "ljung_vit": (2, 1, 1, 2), "blad2": (3, 1, 1, 1)}


def uv(namn):
    c, r, w, h = RUTA[namn]
    e = .006
    return (c / 4 + e, 1 - (r + h) / 4 + e, (c + w) / 4 - e, 1 - r / 4 - e)


def brus(rng, w, h, k):
    a = rng.random((max(2, h // k), max(2, w // k))).astype("f4")
    return np.asarray(Image.fromarray(a).resize((w, h), Image.BICUBIC))


def pense(rng, farg, kant, flack):
    n = N * S
    y, x = np.mgrid[0:n, 0:n].astype("f4")
    x, y = (x / n - .5) * 2, (.5 - y / n) * 2
    ut, A = np.zeros((n, n, 3), "f4"), np.zeros((n, n), "f4")
    b1 = brus(rng, n, n, 24)
    #       riktning, längd, bredd, färg, fläck
    for v, L, B, f, fl in ((62, .92, .50, kant, 0), (118, .92, .50, kant, 0), (8, .82, .44, farg, 1), (172, .82, .44, farg, 1), (270, .90, .62, farg, 1)):
        a = math.radians(v)
        u, w = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        t = np.clip(u / L, 0, 1)
        bred = B * np.sin(np.pi * np.clip(t, 0, 1) ** .72) ** .62 * (1 + .05 * np.sin(17 * t + v) + .06 * (b1 - .5))
        m = ((u > 0) & (u < L * (1 + .05 * np.sin(9 * w / B + v))) & (np.abs(w) < bred)).astype("f4")
        fi = np.arctan2(w, u + .03)
        stripa = .5 + .5 * np.sin(fi * 46 + 3 * np.sin(fi * 13))
        ljus = .80 + .26 * t + .10 * (stripa - .5) + .18 * (b1 - .5) - .22 * np.clip(np.abs(w) / (bred + 1e-3), 0, 1) ** 6
        c = np.array(f, "f4")[None, None] * ljus[..., None]
        if fl:
            k = np.clip((.50 + .13 * stripa - t) / .12, 0, 1) * np.clip((t - .10) / .05, 0, 1)
            c = c * (1 - k[..., None]) + np.array(flack, "f4") * k[..., None]
        skugga = np.asarray(Image.fromarray((m * 255).astype("u1")).filter(ImageFilter.GaussianBlur(n * .018)), "f4") / 255
        ut *= (1 - .45 * skugga * (1 - m))[..., None]
        ut = ut * (1 - m[..., None]) + c * m[..., None]
        A = np.maximum(A, m)
    oga = np.clip((.105 - np.hypot(x, y * 1.15 + .015)) / .025, 0, 1)[..., None]
    ut = ut * (1 - oga) + np.array((.86, .62, .08)) * oga
    return ut, A


def blad(rng, bredd, tand):
    n = N * S
    y, x = np.mgrid[0:n, 0:n].astype("f4")
    x, t = (x / n - .5) * 2, 1 - y / n
    b1 = brus(rng, n, n, 20)
    w = bredd * np.sin(np.pi * np.clip((t - .10) / .88, 0, 1) ** .8) ** .8 * (1 + .07 * np.abs(np.sin(tand * t)))
    m = (((np.abs(x) < w) & (t > .10)) | ((np.abs(x) < .022) & (t < .2))).astype("f4")
    sida = np.abs(((t - np.abs(x) * .55) * 7.5) % 1 - .5)
    nerv = np.clip(1 - np.abs(x) / .03, 0, 1) + .55 * np.clip(1 - (.5 - sida) / .06, 0, 1)
    ljus = .78 + .30 * (b1 - .5) + .32 * nerv - .16 * (np.abs(x) / (w + .001)).clip(0, 1) ** 3
    return np.array((.20, .335, .105), "f4")[None, None] * ljus[..., None], m


def ljung(rng, farg):
    w, h = N * S, 2 * N * S
    im, al = Image.new("RGB", (w, h)), Image.new("L", (w, h))
    d, a = ImageDraw.Draw(im), ImageDraw.Draw(al)

    def rita(x0, y0, x1, y1, f):
        d.ellipse((x0, y0, x1, y1), fill=tuple(int(max(0, min(255, c * 255))) for c in f)), a.ellipse((x0, y0, x1, y1), fill=255)
    for s in range(15):
        lut, langd = rng.uniform(-.40, .40), rng.uniform(.68, .97)
        bx, by = w * (.5 + rng.uniform(-.10, .10)), h * .995
        P = [(bx + w * lut * (t ** 1.3) + w * .02 * math.sin(6 * t + s), by - h * langd * t) for t in np.linspace(0, 1, 90)]
        d.line(P, fill=(92, 66, 44), width=int(1.7 * S), joint="curve"), a.line(P, fill=255, width=int(1.7 * S))
        for i, (px, py) in enumerate(P):
            t = i / 89
            for q in range(3):
                r = S * rng.uniform(2.1, 3.9) * (1.05 - .45 * max(0, t - .7) / .3)
                ox, oy = rng.uniform(-1, 1) * S * 7 * (1.1 - .7 * t), rng.uniform(-1, 1) * S * 3
                lj = rng.uniform(.62, 1.18)
                if t < .40:
                    f = (.235 * lj, .31 * lj, .125 * lj)
                elif t < .5 and q:
                    f = (.30 * lj, .33 * lj, .17 * lj)
                else:
                    f = tuple(c * lj for c in farg)
                rita(px + ox - r * .8, py + oy - r, px + ox + r * .8, py + oy + r * 1.2, f)
    return np.asarray(im, "f4") / 255, np.asarray(al, "f4") / 255


def ringen():
    """Tre tunna krusningar på svart: materialet lägger ljuset ovanpå vattnet (additivt)."""
    n = 512
    y, x = np.mgrid[0:n, 0:n].astype("f4")
    r, a = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2), np.arctan2(y - n / 2, x - n / 2)
    v = sum(k * np.exp(-((r - q - .006 * np.sin(3 * a + 9 * q)) / b) ** 2) for q, b, k in ((.86, .030, 1), (.68, .024, .6), (.52, .020, .35)))
    v = v * (.62 + .38 * np.cos(a - .8)) * np.clip((1 - r) / .06, 0, 1)
    return np.repeat((v.clip(0, 1) * 210)[..., None], 3, 2).astype("u1")


def packa(bit, RUTA):
    """Lägger bilderna i rutnätet och drar ut färgen under kanterna så att de inte blir svarta i miplagren."""
    C, A = np.zeros((4 * N, 4 * N, 3), "f4"), np.zeros((4 * N, 4 * N), "f4")
    for k, f in bit.items():
        c, r, w, h = RUTA[k]
        col, m = f()
        col = np.where(m[..., None] > .5, col, 0)
        ner = lambda q: np.asarray(Image.fromarray((q.clip(0, 1) * 255).astype("u1")).resize((w * N, h * N), Image.LANCZOS), "f4") / 255
        al, cl = ner(m), ner(col)
        cl = cl / np.maximum(al, .05)[..., None]
        im = Image.fromarray((cl.clip(0, 1) * 255).astype("u1"))                # dra ut färgen under kanten så att den inte blir svart i miplagren
        fyll = im
        for q in (3, 9, 27, 61):
            am = Image.fromarray((al * 255).astype("u1")).filter(ImageFilter.GaussianBlur(q))
            cb = np.stack([np.asarray(Image.fromarray((cl[..., i].clip(0, 1) * al * 255).astype("u1")).filter(ImageFilter.GaussianBlur(q)), "f4") for i in range(3)], 2) / np.maximum(np.asarray(am, "f4"), 1)[..., None]
            v = (np.asarray(am, "f4") > 6)
            fardig = al > .5 if q == 3 else fardig
            byt = v & ~fardig
            cl[byt] = cb[byt]
            fardig = fardig | v
        C[r * N:(r + h) * N, c * N:(c + w) * N], A[r * N:(r + h) * N, c * N:(c + w) * N] = cl, al
    return C, A


if __name__ == "__main__":
    ut = Path(sys.argv[1])
    ut.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(12)
    bit = {"pense_bla": lambda: pense(rng, (.235, .125, .50), (.30, .19, .60), (.045, .02, .10)), "pense_gul": lambda: pense(rng, (.83, .60, .07), (.86, .66, .13), (.20, .05, .03)),
           "pense_vit": lambda: pense(rng, (.76, .745, .69), (.52, .40, .68), (.22, .08, .33)), "blad": lambda: blad(rng, .46, 26), "blad2": lambda: blad(rng, .34, 20),
           "ljung1": lambda: ljung(rng, (.60, .27, .50)), "ljung2": lambda: ljung(rng, (.50, .20, .44)), "ljung_vit": lambda: ljung(rng, (.76, .72, .68))}
    C, A = packa(bit, RUTA)
    b = (C.clip(0, 1) * 255).astype("u1")
    Image.fromarray(np.dstack([b, np.full(b.shape[:2], 200, "u1")]), "RGBA").save(ut / "SO_Miljo_Blom_BCR.tif")
    al = (A * 255).astype("u1")
    Image.fromarray(np.repeat(al[..., None], 3, 2)).save(ut / "SO_Miljo_Blom_A.tif")
    R = ringen()
    Image.fromarray(np.dstack([R, np.full(R.shape[:2], 255, "u1")]), "RGBA").save(ut / "SO_Miljo_FontRing_BCR.tif")
    if len(sys.argv) > 2:
        ark = Image.new("RGB", (1536, 1024), (120, 130, 120))
        ark.paste(Image.fromarray(b), (0, 0), Image.fromarray(al))
        ark.paste(Image.fromarray(R), (1024, 0))
        ark.save(sys.argv[2])
    print("OK", ut)
