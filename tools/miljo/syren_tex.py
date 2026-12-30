"""Syrenens blommor till bersån. Allt är uträknat här, inget foto. 1024 px:
övre halvan: fyra mattor (två och två) av små fyrflikiga blommor (512 x 256) som lindas runt klasens kropp, foten nertill, skarven i sidled syns inte.
nedre halvan: 8 x 4 små knippen med genomskinlig bakgrund, som sticker ut i klasens kant.

    python tools\\miljo\\syren_tex.py <mapp>"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
S = 1024
TON = ((.71, .56, .81), (.74, .54, .76), (.61, .51, .79), (.54, .38, .66))      # ljuslila, rosa, blåare och mörkare

if __name__ == "__main__":
    rng = np.random.default_rng(7)
    C, A = np.zeros((S, S, 3)), np.zeros((S, S))

    def blomma(cx, cy, r, bas, ljus, x_, y_, w, h, runt=False):
        """En blomma i rutan (x_, y_, w, h). runt = går om i sidled."""
        v, plat = rng.uniform(0, 1.57), rng.uniform(.66, 1)
        iy, ix = np.arange(max(0, int(cy - r - 1)), min(h, int(cy + r + 2))), np.arange(int(cx - r - 1), int(cx + r + 2))
        if not runt:
            ix = ix[(ix >= 0) & (ix < w)]
        dx, dy = np.meshgrid(ix - cx, (iy - cy) / plat)
        q, a = np.hypot(dx, dy) / r, np.arctan2(dy, dx) + v
        m = q < .60 + .40 * np.abs(np.cos(2 * a)) ** .6                     # fyra flikar
        f = np.array(bas) * (ljus * (.80 + .26 * np.minimum(q, 1)) * (1 - .12 * np.abs(np.sin(2 * a))))[..., None]
        f[q < .15] = np.array(bas) * ljus * .52                             # mörk pip i mitten
        Y, X = np.meshgrid(iy + y_, ix % w + x_, indexing="ij")
        C[Y[m], X[m]], A[Y[m], X[m]] = f[m], 1

    for k, ton in enumerate(TON):                                           # mattorna
        X0, Y0 = 512 * (k % 2), 256 * (k // 2)
        C[Y0:Y0 + 256, X0:X0 + 512], A[Y0:Y0 + 256, X0:X0 + 512] = np.array(ton) * .50, 1
        F = [(rng.random(), rng.uniform(0, 512), rng.uniform(0, 256)) for _ in range(1500)]
        for d, cx, cy in sorted(F):
            t = 1 - cy / 256                                                # 0 vid foten, 1 i spetsen
            knopp = rng.random() < .85 * min(1, max(0, (t - .72) / .16))
            bas = np.array(ton) * ((.74, .64, .80) if knopp else (1, 1, 1)) * rng.uniform(.92, 1.08) + rng.uniform(-.02, .02) * np.array((1, 0, .4))
            blomma(cx, cy, (6.5 if knopp else 11) * rng.uniform(.85, 1.12), bas, .60 + .45 * d, X0, Y0, 512, 256, True)
    for j in range(4):                                                      # knippena, en rad per ton
        for i in range(8):
            for q in sorted(rng.random(rng.integers(15, 21))):
                a, r = rng.uniform(0, 2 * math.pi), 48 * rng.random() ** .55
                blomma(64 + r * math.cos(a), 64 + r * math.sin(a), rng.uniform(11.5, 14.5), np.array(TON[j]) * rng.uniform(.93, 1.07), .62 + .42 * q, 128 * i, 512 + 128 * j, 128, 128)
    for _ in range(12):                                                     # färgen fortsätter utanför kanten, annars ljusa eller mörka ränder
        B = np.pad(C * A[..., None], ((1, 1), (1, 1), (0, 0)))
        V = np.pad(A, 1)
        s, v = sum(np.roll(B, d, x) for d in (-1, 1) for x in (0, 1))[1:-1, 1:-1], sum(np.roll(V, d, x) for d in (-1, 1) for x in (0, 1))[1:-1, 1:-1]
        ny = (A == 0) & (v > 0)
        C[ny] = (s[ny] / v[ny][:, None])
        A = np.where(ny, 1e-6, A)
        A = np.where((A > 0) & (A < .5), 1e-6, A)
    C[A == 0] = TON[0]
    A = np.where(A > .5, 1., 0.)
    ut = Path(sys.argv[1])
    b = (C.clip(0, 1) * 255).astype("u1")
    Image.fromarray(np.dstack([b, np.full((S, S), 175, "u1")]), "RGBA").save(ut / "SO_Miljo_Syren_BCR.tif")
    Image.fromarray(np.repeat((A * 255).astype("u1")[..., None], 3, 2)).save(ut / "SO_Miljo_Syren_A.tif")
    print("SYREN OK", round(A.mean(), 2))
