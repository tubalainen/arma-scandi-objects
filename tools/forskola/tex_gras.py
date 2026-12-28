r"""Klippt gräs: kort med strån (4 x 2 rutor) och dekalens täckning. Skriver SO_Fsk_Gras_{BCR,NTC,A}.tif och SO_Fsk_Matta_A.tif i .tmp\forskola\tex, rutorna gras_0..7 i rutor.json."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent
UT = HERE.parents[1] / ".tmp/forskola/tex"
q = np.random.default_rng(31)
W, H, S = 1024, 512, 4                                                         # rutan 256 x 256, ritas i fyrdubbel storlek
BAS = np.array((92, 108, 46), np.float32)
rgb, a = Image.new("RGB", (W * S, H * S), (84, 98, 44)), Image.new("L", (W * S, H * S), 0)
dr, da = ImageDraw.Draw(rgb), ImageDraw.Draw(a)
R = json.loads((HERE / "rutor.json").read_text())
K = 256 * S
for i in range(8):
    ox, oy = i % 4 * K, i // 4 * K
    for j in range(26):
        x0, L = K * q.uniform(.10, .90), K * q.uniform(.45, .93)
        lut, boj, w = q.normal(0, .16), q.normal(0, .22), K * q.uniform(.011, .021)
        c = BAS * q.uniform(.72, 1.22) * np.array((1 + max(0, q.normal(0, .16)), 1, 1))
        if q.random() < .16:
            c = np.array((158, 142, 84)) * q.uniform(.8, 1.1)                    # torrt strå
        P = []
        for t in np.linspace(0, 1, 12):
            P.append((np.clip(x0 + (lut * t + boj * t * t) * L, K * .02, K * .98), K - 1 - L * t * (1 - .12 * abs(boj) * t), w * (1 - t ** 2.2) + (.4 if t < 1 else 0)))
        klippt = q.random() < .55                                               # klippt av gräsklipparen: rak, lite brun topp
        if klippt:
            P = P[:int(q.integers(7, 11))]
        for k, ((x, y, b), (x2, y2, b2)) in enumerate(zip(P, P[1:])):
            t = k / 11
            f = tuple(int(v) for v in np.clip(c * (.55 + .55 * t) if not (klippt and k == len(P) - 2) else c * .6 + np.array((60, 52, 30)), 0, 255))
            poly = [(ox + x - b, oy + y), (ox + x + b, oy + y), (ox + x2 + b2, oy + y2), (ox + x2 - b2, oy + y2)]
            dr.polygon(poly, fill=f), da.polygon(poly, fill=255)
            dr.line((ox + x, oy + y, ox + x2, oy + y2), fill=tuple(int(v * 1.12) if v < 220 else v for v in f), width=max(1, int(b * .4)))
    R[f"gras_{i}"] = [i % 4 / 4 + .002, 1 - (i // 4 + 1) / 2 + .002, (i % 4 + 1) / 4 - .002, 1 - i // 4 / 2 - .004]
b, m = np.asarray(rgb.resize((W, H), Image.LANCZOS), np.float32), np.asarray(a.resize((W, H), Image.LANCZOS), np.float32) / 255
hel = G(m, 6)[..., None]                                                        # färgen fortsätter utanför stråna, så att kanten inte blir mörk på håll
fyll = np.stack([G(b[..., k] * m, 6) for k in range(3)], 2) / (hel + 1e-3)
b = np.where(m[..., None] > .5, b, np.where(hel > .01, fyll, BAS))
Image.fromarray(np.dstack([b, np.full((H, W), 205.)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Fsk_Gras_BCR.tif", compression=None)
Image.fromarray(np.dstack([np.full((H, W), v, np.uint8) for v in (128, 128, 150, 255)]), "RGBA").save(UT / "SO_Fsk_Gras_NTC.tif", compression=None)
spara = lambda x, n: Image.fromarray(np.dstack([(x * 255).clip(0, 255).astype("uint8")] * 3)).save(UT / n, compression=None)       # RGB: Workbench läser inte gråskala
spara(np.clip(m * 1.35, 0, 1), "SO_Fsk_Gras_A.tif")
n = 1024                                                                        # mattans täckning: hel, med mjuk ojämn kant
y, x = np.mgrid[0:n, 0:n] / n
br = sum(G(q.normal(size=(n, n)), s, mode="wrap") * s * v for s, v in ((40, 1.), (14, .7), (5, .5)))
br /= br.std()
kant = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) + br * .008
spara(np.clip((kant - .012) / .05, 0, 1) * np.clip(.90 + br * .06, .7, 1), "SO_Fsk_Matta_A.tif")
fl = sum(G(q.normal(size=(n, n)), s, mode="wrap") * s * v for s, v in ((60, 1.), (22, .8), (6, .5)))
fl /= fl.std()
spara(np.clip((kant - .012) / .05, 0, 1) * np.clip(.62 + fl * .30, .06, .95), "SO_Fsk_Matta2_A.tif")
(HERE / "rutor.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
print("gras OK")

# ---- mattan uppifrån: 2048 px på 4,3 m, korta strån åt alla håll, klöver och torra fläckar. Sluter tätt åt båda hållen.
n = 2048
fl = lambda *S: (lambda b: b / b.std())(sum(G(q.normal(size=(n, n)).astype(np.float32), s, mode="wrap") * s * v for s, v in S))
f1, f2 = fl((90, 1.), (30, .6)), fl((55, 1.), (12, .5))
im = Image.new("RGB", (n, n), (62, 70, 33))
hm = Image.new("L", (n, n), 0)
d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm)
N = 150000
xs, ys, vs, Ls, ls = q.uniform(0, n, N), q.uniform(0, n, N), q.uniform(0, 2 * np.pi, N), q.lognormal(2.75, .30, N), q.uniform(.55, 1.25, N)
torr = q.random(N)
for i in range(N):
    x, y, L = xs[i], ys[i], Ls[i]
    t = f1[int(y) % n, int(x) % n]
    ljus = ls[i] * (.55 + .45 * i / N) * (1 + .07 * f2[int(y) % n, int(x) % n])
    c = (np.array((172, 154, 96)) if torr[i] < .07 + .05 * max(0, t) else np.array((122 + 4 * t, 138, 62))) * ljus
    dx, dy, k = np.cos(vs[i]) * L, np.sin(vs[i]) * L, tuple(int(v) for v in np.clip(c, 0, 255))
    for ox in ((0, -n) if x + dx > n else (0, n) if x + dx < 0 else (0,)):
        for oy in ((0, -n) if y + dy > n else (0, n) if y + dy < 0 else (0,)):
            d.line((x + ox, y + oy, x + dx + ox, y + dy + oy), fill=k, width=2)
            dh.line((x + ox, y + oy, x + dx + ox, y + dy + oy), fill=int(60 + 190 * i / N), width=2)
a = np.asarray(im, np.float32)
h = G(np.asarray(hm, np.float32) / 255, .7, mode="wrap") * 1.6
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, 1, 0) - np.roll(h, -1, 0))
nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
Image.fromarray(np.dstack([a, np.full((n, n), 215.)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Fsk_Matta_BCR.tif", compression=None)
Image.fromarray(np.dstack([(-gx * nz * .5 + .5) * 255, (-gy * nz * .5 + .5) * 255, np.zeros((n, n)), np.clip(.62 + .4 * h / h.max(), 0, 1) * 255]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Fsk_Matta_NMO.tif", compression=None)
print("matta medel", a.mean((0, 1)).round())
