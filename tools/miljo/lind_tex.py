"""Lindarnas löv på Residensstadens torg. Allt är uträknat här, inget foto. 1024 px, 4 x 4 kvistar på 256 px (en ruta = ungefär 0,5 m):
foten mitt på nederkanten, små hjärtformade blad (5-7 cm) i flera gröna toner, enstaka gula och hål där man ser igenom.

    python tools\\miljo\\lind_tex.py <mapp>"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
S, K = 1024, 2                                                              # ritas i dubbel storlek
R = 256 * K
TON = np.array(((.036, .070, .018), (.048, .088, .021), (.062, .104, .026), (.082, .122, .032), (.030, .062, .024)))

if __name__ == "__main__":
    rng = np.random.default_rng(12)
    C, A = np.zeros((S * K, S * K, 3)), np.zeros((S * K, S * K))

    def rita(x_, y_, cx, cy, r, f):
        """f(X, Y) -> (mask, färg) i rutan med hörn (x_, y_)."""
        a, b, c, d = max(4, int(cx - r)), min(R - 4, int(cx + r) + 1), max(4, int(cy - r)), min(R - 4, int(cy + r) + 1)
        if b <= a or d <= c:
            return
        X, Y = np.meshgrid(np.arange(a, b), np.arange(c, d))
        m, q = f(X, Y)
        C[y_ + c:y_ + d, x_ + a:x_ + b][m], A[y_ + c:y_ + d, x_ + a:x_ + b][m] = q[m], 1

    def blad(x_, y_, px, py, v, L, bas, ljus):
        s_, c_ = math.sin(v), math.cos(v)                                   # v = 0 pekar uppåt i bilden
        B, vik = rng.uniform(.40, .52), rng.uniform(-.25, .25)

        def f(X, Y):
            dx, dy = X - px, Y - py
            t, s = (dx * s_ - dy * c_) / L, (dx * c_ + dy * s_) / L
            tt = np.clip(t + .10, 0, 1.1) / 1.1
            w = B * np.sin(math.pi * tt ** .60) ** .75 * (1 + .05 * np.sin(t * 46))
            w = np.where(tt > .86, w * .8, w)
            m = (np.abs(s) < w) & (t > -.10 + .16 * np.clip(1 - np.abs(s) / .16, 0, 1)) & (t < 1)      # hjärtat: en skåra vid skaftet
            ner = np.minimum(np.abs(s), np.abs(((np.abs(s) * 1.15 - t + .02) * 5.2) % 1 - .5) * .13 + .012)
            n = np.clip(1 - ner / .020, 0, 1)
            sk = ljus * (1 + vik * np.sign(s) * .7 + .18 * (t - .4) - .20 * np.clip(np.abs(s) / np.maximum(w, .01) - .75, 0, 1))
            return m, np.array(bas) * sk[..., None] * (1 + .38 * n[..., None])
        rita(x_, y_, px + s_ * L * .5, py - c_ * L * .5, L * .75, f)

    def pinne(x_, y_, a, b, r):
        n = int(math.dist(a, b) / 2) + 1
        for i in range(n):
            px, py = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            rita(x_, y_, px, py, r + 1, lambda X, Y: (np.hypot(X - px, Y - py) < r, np.array((.050, .042, .024)) * (1 + .5 * ((px - X) / r))[..., None]))

    for j in range(4):
        for i in range(4):
            x_, y_ = i * R, j * R
            tat = (1.0, 1.0, .72, .5)[j]                                    # nedersta raden: glesa skott som sticker ut
            topp = (R / 2 + rng.uniform(-40, 40), R * rng.uniform(.10, .2))
            fot, L_ = (R / 2, R - 5), []
            P = lambda t: (fot[0] + (topp[0] - fot[0]) * t + 26 * math.sin(t * 3.1), fot[1] + (topp[1] - fot[1]) * t)
            for k in range(12):
                pinne(x_, y_, P(k / 12), P((k + 1) / 12), 3.6 - 2.2 * k / 12)
            for k in range(int(15 * tat) + 2):                              # sidokvistar åt varannan sida
                t = .10 + .86 * k / (15 * tat + 2) + rng.uniform(-.03, .03)
                a, sg = P(t), 1 if k % 2 else -1
                v = sg * rng.uniform(.75, 1.25) * (1.1 - .35 * t)
                l = R * rng.uniform(.26, .42) * (1.05 - .55 * t) * (1 if j < 3 else .55)
                b = (a[0] + math.sin(v) * l, a[1] - math.cos(v) * l)
                pinne(x_, y_, a, b, 1.7)
                n = max(2, int(l / 30 * (1 if j < 2 else .8)))
                for q in range(n):
                    u = (q + 1) / n
                    L_.append((rng.random(), a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, v + rng.uniform(-1.2, 1.2)))
            L_.append((.9, *P(1), rng.uniform(-.3, .3)))
            ton0 = rng.integers(0, 5)
            for d, px, py, v in sorted(L_):
                bas = TON[ton0] * .55 + TON[rng.integers(0, 5)] * .45
                if rng.random() < .008:
                    bas = np.array((.20, .17, .035))                        # ett och annat gulnat blad
                blad(x_, y_, px, py, v, rng.uniform(44, 66), bas * rng.normal(1, .07), .62 + .50 * d)
    im = lambda a, m="RGB": np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")).resize((S, S), 1), "f4") / 255
    lag = np.asarray([im(C[..., k] * A) for k in range(3)]).transpose(1, 2, 0)
    a = im(A)
    sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055)
    F = np.where(a[..., None] > .02, lag / np.maximum(a, .02)[..., None], 0)
    fylld = a > .02
    for _ in range(40):                                                     # färgen fortsätter utanför kanten
        B, V = F * fylld[..., None], fylld.astype("f4")
        s = sum(np.roll(B, d, x) for d in (-1, 1) for x in (0, 1))
        v = sum(np.roll(V, d, x) for d in (-1, 1) for x in (0, 1))
        ny = ~fylld & (v > 0)
        F[ny], fylld = s[ny] / v[ny][:, None], fylld | ny
    F[~fylld] = TON.mean(0) * .7
    F = np.clip(F * 2.1, 0, .6)                                             # provet 2026-12-30: kronorna var mycket mörkare än spelets träd bredvid
    ut = Path(sys.argv[1])
    b8 = lambda x: (np.clip(x, 0, 1) * 255).round().astype("u1")
    Image.fromarray(np.dstack([b8(sr(F)), np.full((S, S), 150, "u1")]), "RGBA").save(ut / "SO_Miljo_LindLov_BCR.tif")
    Image.fromarray(np.repeat(b8(a)[..., None], 3, 2)).save(ut / "SO_Miljo_LindLov_A.tif")
    print("LIND OK", round(float(a.mean()), 2))
