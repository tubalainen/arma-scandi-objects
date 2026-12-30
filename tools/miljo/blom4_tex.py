"""Näckrosblad, kronblad och kaveldun till dammen. Allt är uträknat här, inget foto.

    python tools\\miljo\\blom4_tex.py <mapp> [<ark.png>]"""
import sys
from pathlib import Path
import numpy as np
try:
    from PIL import Image
except ImportError:                                                         # Blender behöver bara uv()
    Image = None
S = 1024
RUTA = {"blad1": (0, 0, 512, 512), "blad2": (512, 0, 1024, 512), "blad3": (0, 512, 512, 1024), "vit": (512, 512, 640, 1024), "rosa": (640, 512, 768, 1024), "stand": (768, 512, 896, 768), "foder": (768, 768, 896, 1024), "kolv": (896, 512, 960, 1024), "stam": (960, 512, 1024, 1024)}
rng = np.random.default_rng(16)


def uv(n, e=.02):
    x0, y0, x1, y1 = RUTA[n]
    ex, ey = (x1 - x0) * e, (y1 - y0) * e
    return (x0 + ex) / S, 1 - (y1 - ey) / S, (x1 - ex) / S, 1 - (y0 + ey) / S


def brus(w, h, sx, sy, okt=4):
    ut, a = np.zeros((h, w)), 1.
    for _ in range(okt):
        ut += a * np.asarray(Image.fromarray(rng.normal(size=(int(sy) + 2, int(sx) + 2)).astype("f4")).resize((w, h), Image.BICUBIC))
        a, sx, sy = a * .55, sx * 2, sy * 2
    return ut / 1.6


def blad(bas, kant, flack):
    n = 512
    X, Y = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, 1 - (np.arange(n) + .5) / n * 2)
    r, a = np.hypot(X, Y), np.arctan2(X, Y)
    r2 = r[..., None]
    C = np.array(bas) * (1 - np.clip((r2 - .55) / .45, 0, 1) ** 2.5) + np.array(kant) * np.clip((r2 - .55) / .45, 0, 1) ** 2.5
    v = abs(((a / (2 * np.pi) * 22 + .10 * np.sin(6 * r + 3 * a)) % 1) - .5) * 2 * np.pi * r / 22     # ådror från mitten som delar sig ut mot kanten
    v2 = abs(((a / (2 * np.pi) * 44 + .5) % 1) - .5) * 2 * np.pi * r / 44
    ad = np.exp(-(v / .010) ** 2) * np.clip(r / .1, 0, 1) + .6 * np.exp(-(v2 / .007) ** 2) * np.clip((r - .5) / .1, 0, 1)
    C = C * (1 + .30 * ad[..., None]) + np.array((.03, .04, .01)) * ad[..., None]
    C = C * (1 + .10 * brus(n, n, 5, 5) + .05 * brus(n, n, 40, 40))[..., None]
    f = np.clip(brus(n, n, 14, 14) * 2.2 - 3.1 + 1.1 * r, 0, 1)[..., None] * flack
    return C * (1 - f) + np.array((.30, .22, .09)) * f


def remsa(w, h, nere, mitt, uppe, ran=.10):
    y = 1 - (np.arange(h) + .5) / h
    x = (np.arange(w) + .5) / w * 2 - 1
    C = np.stack([np.interp(y, (0, .3, 1), (nere[i], mitt[i], uppe[i])) for i in range(3)], -1)[:, None] * np.ones((1, w, 1))
    return C * (1 + ran * brus(w, h, 9, 2) + .03 * np.cos(x * 24)[None] - .10 * abs(x)[None] ** 3)[..., None]


if __name__ == "__main__":
    ut, C = Path(sys.argv[1]), np.zeros((S, S, 3))

    def lagg(n, b):
        x0, y0, x1, y1 = RUTA[n]
        C[y0:y1, x0:x1] = b
    lagg("blad1", blad((.20, .31, .11), (.25, .33, .12), .5))
    lagg("blad2", blad((.24, .33, .13), (.38, .27, .12), .8))                # äldre blad: rödbrun kant
    lagg("blad3", blad((.32, .36, .15), (.42, .37, .15), 1.))                # gulnat
    lagg("vit", remsa(128, 512, (.66, .68, .50), (.80, .80, .74), (.82, .81, .77), .04))
    lagg("rosa", remsa(128, 512, (.72, .55, .55), (.78, .56, .60), (.72, .38, .46), .06))
    lagg("stand", remsa(128, 256, (.76, .50, .08), (.82, .60, .10), (.84, .66, .18), .12))
    lagg("foder", remsa(128, 256, (.24, .30, .12), (.30, .34, .16), (.36, .30, .18), .08))
    lagg("kolv", remsa(64, 512, (.24, .13, .06), (.27, .15, .07), (.30, .18, .09), .10))
    lagg("stam", remsa(64, 512, (.34, .36, .16), (.27, .36, .15), (.36, .37, .19), .08))
    b = (C.clip(0, 1) * 255).astype("u1")
    stravt = np.full((S, S), 165, "u1")
    stravt[:512], stravt[512:, :512] = 105, 105                              # bladen är vaxblanka
    Image.fromarray(np.dstack([b, stravt]), "RGBA").save(ut / "SO_Miljo_Blom4_BCR.tif")
    Image.fromarray(np.full((S, S, 3), 255, "u1")).save(ut / "SO_Miljo_Blom4_A.tif")
    if len(sys.argv) > 2:
        Image.fromarray(b).save(sys.argv[2])
    print("BLOM4 OK")
