"""Syrenens blomklasar till bersån: fyrflikiga blommor i en fyllig, konformad klase av små knippen. Allt är uträknat här, inget foto.

    python tools\\miljo\\syren_tex.py <mapp>"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
W, H = 512, 512                                                             # två klasar bredvid varandra, foten nertill

if __name__ == "__main__":
    rng = np.random.default_rng(7)
    C, A = np.zeros((H, W, 3)), np.zeros((H, W))
    C[:] = (.62, .50, .70)
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    for k in (0, 1):
        mx = 128 + 256 * k
        for y in range(470, 511):                                           # skaftet
            C[y, mx - 4:mx + 5], A[y, mx - 4:mx + 5] = (.27, .33, .14), 1
        F = []
        for i in range(85):                                                 # knippen: fulla nertill, glesare mot spetsen
            t = rng.random() ** 1.30                                        # 0 nere, 1 i spetsen
            b = 90 * (1 - t) ** .58 * min(1, .70 + t * 3) + 3
            s = rng.uniform(-1, 1)
            kx, ky, kr, kd = mx + s * b, 452 - t * 410, 27 * (1 - .35 * t), rng.random() * .6 + .4 * (1 - abs(s))
            for _ in range(13):
                a, q = rng.uniform(0, 2 * math.pi), rng.random() ** .5
                F.append((kd + .16 * (1 - q) + .05 * rng.random(), min(mx + 120, max(mx - 120, kx + kr * q * math.cos(a))), max(12, ky + kr * q * math.sin(a)), 11.5 * (1 - .30 * t) * rng.uniform(.85, 1.12), t, s))
        for d, cx, cy, r, t, s in sorted(F):                                # bakre blommor först, mörkare
            v, plat = rng.uniform(0, 1.57), rng.uniform(.62, 1)
            x0, x1, y0, y1 = max(0, int(cx - r - 1)), int(cx + r + 2), max(0, int(cy - r - 1)), min(H, int(cy + r + 2))
            dx, dy = X[y0:y1, x0:x1] - cx, (Y[y0:y1, x0:x1] - cy) / plat
            q, a = np.hypot(dx, dy) / r, np.arctan2(dy, dx) + v
            form = .60 + .40 * abs(np.cos(2 * a)) ** .6                     # fyra flikar
            m = q < form
            knopp = t > .86 and rng.random() < .8                           # knopparna i spetsen är mörkare
            bas = np.array((.60, .40, .66) if knopp else (.80, .69, .88)) * rng.uniform(.9, 1.1) + rng.uniform(-.02, .03) * np.array((1, 0, .3))
            ljus = (.64 + .38 * d) * (1 - .12 * abs(s)) * (.86 + .22 * (1 - q)) * (1 - .10 * abs(np.sin(2 * a)))
            f = bas * ljus[..., None]
            f[q < .14] = (.50, .44, .26)                                    # gul mitt
            C[y0:y1, x0:x1][m], A[y0:y1, x0:x1][m] = f[m], 1
    ut = Path(sys.argv[1])
    b = (C.clip(0, 1) * 255).astype("u1")
    Image.fromarray(np.dstack([b, np.full((H, W), 175, "u1")]), "RGBA").save(ut / "SO_Miljo_Syren_BCR.tif")
    Image.fromarray(np.repeat((A * 255).astype("u1")[..., None], 3, 2)).save(ut / "SO_Miljo_Syren_A.tif")
    print("SYREN OK", round(A.mean(), 2))
