r"""Mackens ytor inomhus: brutna kulörer och lätt slitage i stället för helvitt (ägaren 2026-12-28: "fräsht men inte nymålat").

    python tools\bensin\make_inne.py [mapp]   -> SO_Bensin_InneVagg_BCR/_NMO.tif, SO_Bensin_Innertak_BCR.tif, SO_Bensin_Bok_BCR.tif, SO_Bensin_Laminat_BCR.tif

InneVagg  4 x 4 m, golvet (y = 0) mitt i bilden som i tools\slitage: varmt ljusgrå vägg med mörkare sandfärgat bröstfält till 1,1 m,
          skavmärken från vagnar och skor, svag smuts vid golvet. Material: Tiling 0.5 (modellernas UV är meter / 2).
Innertak  2,4 x 2,4 m undertaksplattor 60 x 60 i bärverk. Tiling 1/1.2.
Laminat   1 x 1 m bänkskiva. Tiling 2.
Bok       2 x 2 m bokmönstrad laminat, ådring på höjden. Tiling 1.
Kulörerna är verkliga ytors; dampa.py halverar materialets Color som för spelets egna. Alfa = strävhet.
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
UT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / ".tmp/bensin/in"
R = np.random.default_rng(28)
lin = lambda v: np.where(np.asarray(v, float) / 255 <= .04045, np.asarray(v, float) / 255 / 12.92, ((np.asarray(v, float) / 255 + .055) / 1.055) ** 2.4)
steg = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def brus(S, fx, fy, okt=4):
    """Sömlöst brus 0..1."""
    ut, amp = np.zeros((S, S), np.float32), 1.0
    for _ in range(okt):
        g = np.pad(R.random((fy, fx)).astype(np.float32), 2, mode="wrap")
        kx, ky = S / fx, S / fy
        M = np.float32([[1 / kx, 0, 2], [0, 1 / ky, 2]])
        ut += amp * cv2.warpAffine(g, M, (S, S), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
        amp, fx, fy = amp * .5, min(fx * 2, S), min(fy * 2, S)
    ut -= ut.min()
    return ut / ut.max()


def spara(namn, c, ra):
    s = np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
    Image.fromarray((np.dstack([s, ra]) * 255 + .5).clip(0, 255).astype("uint8"), "RGBA").save(UT / f"SO_Bensin_{namn}_BCR.tif")
    print(namn, "medel", c.mean((0, 1)).round(3), "sRGB", (s.mean((0, 1)) * 255).round())


def blanda(c, f, m):
    m = np.asarray(m)[..., None]
    return c * (1 - m) + np.asarray(f) * m


GOLV = .15                                                                      # golvets höjd i modellen (F i bensin.py)


def vagg(S=4096):
    h = ((S - 1 - np.arange(S)) / S * 4)[:, None] - GOLV                           # höjd över golvet i meter
    kant = 1.10 + .0015 * (brus(S, 200, 1, 2)[:1] - .5)
    falt = np.clip((kant - h) * S / 4 + .5, 0, 1)                                  # målad kant
    c = lin([214, 206, 188])[None, None] * np.ones((S, S, 1))
    c = blanda(c, lin([176, 163, 139]), falt)
    c *= (1 + .10 * (brus(S, 3, 3, 5) - .5) + .05 * (brus(S, 90, 90, 4) - .5))[..., None]
    smuts = c * np.array([.62, .56, .47])
    c = blanda(c, smuts, .22 * steg(brus(S, 5, 4, 6), .5, .95))                    # film i fläckar
    c = blanda(c, smuts, .30 * np.clip(1 - h / (.18 + .22 * brus(S, 9, 1, 5)[:1]), 0, 1) ** 1.4 * (.5 + .5 * brus(S, 70, 70, 3)))   # vid golvet
    c = blanda(c, smuts, .14 * steg(h, 2.9, 3.6) * (.5 + .5 * brus(S, 6, 3, 4)))   # uppe vid taket
    # skavmärken: korta, nästan vågräta streck efter vagnar, skor och ryggsäckar
    sk = np.zeros((S, S), np.float32)
    for lo, hi, n, sty in ((.05, .30, 60, .34), (.55, .95, 70, .24), (1.0, 1.5, 22, .14)):
        for _ in range(n):
            x, y, l, v = R.uniform(.25, 3.75), R.uniform(lo, hi), R.uniform(.02, .22), R.normal(0, .12)
            p = [(int((x + t * l) * S / 4), int((4 - GOLV - y - np.sin(v) * t * l) * S / 4)) for t in (0, 1)]
            cv2.line(sk, *p, float(sty * R.uniform(.4, 1)), int(R.integers(1, 5)), cv2.LINE_AA)
    sk = cv2.GaussianBlur(sk, (0, 0), 1.2) * steg(brus(S, 160, 160, 3), .30, .62)
    c = blanda(c, np.array([.10, .09, .08]), sk)
    ra = .62 - .14 * falt + .10 * (brus(S, 40, 40, 3) - .5)
    v = cv2.GaussianBlur(R.random((S, S)).astype(np.float32), (0, 0), 2.2, borderType=cv2.BORDER_REFLECT)   # rollad färg
    v = (v - v.mean()) / v.std() + 1.2 * (brus(S, 300, 300, 2) - .5)
    gx, gy = np.gradient(v * .45, axis=1), np.gradient(v * .45, axis=0)
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    nmo = np.stack([-gx * nz * .5 + .5, gy * nz * .5 + .5, np.zeros_like(nz), np.full_like(nz, .97)], -1)
    rulla = lambda a: np.roll(a, -S // 2, 0)
    spara("InneVagg", rulla(c), rulla(ra))
    Image.fromarray((rulla(nmo) * 255 + .5).astype("uint8"), "RGBA").save(UT / "SO_Bensin_InneVagg_NMO.tif", compression=None)


def tak(S=2048, n=4):
    c = np.ones((S, S, 3)) * lin([206, 201, 188])
    P = S // n
    x = np.minimum(np.arange(S) % P, P - 1 - np.arange(S) % P) / P * .6            # avstånd till plattans kant, meter
    e = np.minimum(x[None], x[:, None])
    for i in range(n):
        for j in range(n):
            c[i * P:(i + 1) * P, j * P:(j + 1) * P] *= R.uniform(.93, 1.03) * np.array([1, R.uniform(.985, 1), R.uniform(.95, 1)])
    prick = steg(brus(S, 420, 420, 1), .74, .84)                                   # mineralullens hål
    c *= (1 - .30 * prick * (e > .02))[..., None]
    c *= (1 + .07 * (brus(S, 5, 5, 5) - .5))[..., None]
    c = blanda(c, lin([196, 194, 186]), (e < .012).astype(float))                  # bärverk
    c *= (1 - .45 * np.exp(-((e - .0135) / .0016) ** 2))[..., None]
    spara("Innertak", c, np.where(e < .012, .45, .9))


def bok(S=2048):
    c = np.ones((S, S, 3)) * lin([196, 158, 114])
    band, fin, spol = brus(S, 14, 1, 4), brus(S, 260, 3, 3), steg(brus(S, 420, 60, 2), .70, .80)
    c *= (1 + .16 * (band - .5) + .16 * (fin - .5))[..., None]
    c = blanda(c, lin([150, 108, 70]), .40 * spol)                                 # bokens spolar
    c = blanda(c, c * np.array([.7, .62, .52]), .18 * steg(brus(S, 5, 5, 5), .5, .95))
    spara("Bok", c, .42 + .10 * (brus(S, 30, 30, 3) - .5))


def laminat(S=1024):
    """Bänkskiva 1 x 1 m: grafitgrå högtryckslaminat med ljusa och mörka korn."""
    c = np.ones((S, S, 3)) * lin([78, 78, 74])
    c = blanda(c, lin([150, 146, 134]), .8 * steg(brus(S, 340, 340, 1), .76, .86))
    c = blanda(c, lin([36, 36, 35]), .8 * steg(brus(S, 260, 260, 1), .74, .84))
    c = blanda(c, lin([128, 104, 72]), .7 * steg(brus(S, 190, 190, 1), .84, .92))
    c *= (1 + .10 * (brus(S, 4, 4, 5) - .5))[..., None]
    spara("Laminat", c, .34 + .16 * steg(brus(S, 6, 6, 6), .45, .9))


if __name__ == "__main__":
    vagg()
    tak()
    bok()
    laminat()
