r"""python tools\skola\klader\atlas.py <mapp>    packar alla plagg och väskor i en gemensam atlas: plagg_{farg,matt,normal,ao}.png (4096) + tools\skola\klader\plagg.npz med näten
Varje jacka finns i två färger, så att samma plagg aldrig hänger bredvid sin like."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
M, S = Path(sys.argv[1]), 4096; PL = ["Parkas", "Tackjacka", "Skaljacka", "Huvtroja", "Ullrock"]
FARG2 = {"Parkas": (1.62, 1.24, 1.02), "Tackjacka": (1.25, 1.02, .72), "Skaljacka": (.36, 1.18, 1.62), "Huvtroja": (.33, .37, .46), "Ullrock": (.50, .56, .66)}          # gånger grundfärgen: khaki, grågrön, blågrå, mörkblå, mörkgrå
las = lambda f, m="RGB": np.asarray(Image.open(M / f).convert(m) if m else Image.open(M / f), np.float32)        # noqa: E731
C, N, MA, AO = np.zeros((S, S, 3), np.float32) + 60, np.zeros((S, S, 2), np.float32) + .5, np.zeros((S, S), np.float32) + 210, np.ones((S, S), np.float32); RUTA = {}


def lagg(n, i, box, x, y, k, farg=None, bak=None):
    """Kopierar en ruta ur plaggets 2048-bild till atlasen i skala k."""
    x0, y0, x1, y1 = box; w, h = round((x1 - x0) * k), round((y1 - y0) * k); assert x + w <= S and y + h <= S, (n, i, x + w, y + h); d = np.load(M / f"{bak or n}_bak.npz"); sk = lambda a: np.stack([np.asarray(Image.fromarray(a[..., j]).resize((w, h), Image.LANCZOS, box=box)) for j in range(a.shape[2])], -1)         # noqa: E731
    c = las(f"{n}_farg.png"); r = las(f"{n}_matt.png", "L"); ao = np.where(d["t"], d["ao"], 1).astype("f4"); ao = gaussian_filter(ao, 1.2)
    if farg: g = c.mean(-1, keepdims=True); m = np.clip(1 - np.abs(c / np.maximum(g, 1) - np.median(c[100:600, 300:460].reshape(-1, 3), 0) / np.median(g[100:600, 300:460])).sum(-1, keepdims=True) * 2.2, 0, 1); c = c * (1 - m) + c * np.array(farg, np.float32) * m
    c = c * (.58 + .42 * np.clip(ao * 1.15, 0, 1))[..., None]; sl = (slice(y, y + h), slice(x, x + w)); C[sl], MA[sl], N[sl], AO[sl] = sk(c), sk(r[..., None])[..., 0], sk(d["n"].astype("f4")), sk(ao[..., None])[..., 0]; RUTA.setdefault(n + ("2" if farg else ""), []).append((box, x, y, k))


finns = lambda n: (M / f"{n}_bak.npz").exists()                                                  # noqa: E731
for v in (0, 1):
    y = v * 1000; x = 0
    for j, n in enumerate(PL):
        if not finns(n): continue
        f = FARG2[n] if v else None; lagg(n, 0, (0, 40, 1024, 900), (2 * j % 5) * 819, y * 0 + v * 1720 + (2 * j // 5) * 690, .80 * .999, f); lagg(n, 1, (1024, 40, 2048, 900), ((2 * j + 1) % 5) * 819, v * 1720 + ((2 * j + 1) // 5) * 690, .80 * .999, f); lagg(n, 2, (50, 1642, 560, 2046), j * 412, v * 1720 + 1384, .80, f)
Y = 3440
for n, box, x, y, k in (("Ryggsack", (0, 0, 1880, 1380), 2064, 1384, .235), ("Ryggsack2", (0, 0, 1880, 1380), 2064, 3104, .235)): pass
for n, x, y, k in (("Ryggsack", 0, 3432, .48), ("Ryggsack2", 910, 3432, .48)):
    if finns(n): lagg(n, 0, (0, 0, 1880, 1380), x, y, k)
if finns("Gympapase"): lagg("Gympapase", 0, (16, 4, 1004, 664), 1830, 3432, .70)
if finns("Pennfodral"): lagg("Pennfodral", 0, (80, 4, 940, 170), 1830, 3900, .95)
r = np.random.default_rng(3); q = gaussian_filter(r.normal(size=(180, 180)), .8); yy, xx = np.mgrid[0:180, 0:180]; C[3900:4080, 2700:2880] = (np.array((50, 49, 50)) * (1 + .12 * q / q.std() * .5 + .06 * np.sin((xx + yy) * 1.4))[..., None]); FODER = (2720, 3920, 140)
Image.fromarray(C.clip(4, 235).astype("uint8")).save(M / "plagg_farg.png"); Image.fromarray(MA.clip(50, 250).astype("uint8")).save(M / "plagg_matt.png"); Image.fromarray((AO.clip(0, 1) * 255).astype("uint8")).save(M / "plagg_ao.png"); z = np.sqrt(np.clip(1 - ((N * 2 - 1) ** 2).sum(-1), 0, 1)); Image.fromarray((np.dstack([N, z * .5 + .5]).clip(0, 1) * 255 + .5).astype("uint8")).save(M / "plagg_normal.png")
ut = {}
for f in sorted(M.glob("*_nat.npz")):
    helt = f.stem[:-4]; n = helt.partition("@")[0]; d = np.load(f)
    for v in ("", "2"):
        if n + v not in RUTA: continue
        for l in range(3):
            U = d[f"U{l}"]; X, Yp = U[..., 0] * 2048, (1 - U[..., 1]) * 2048; W = np.zeros_like(U); klart = U[:, 0, 0] < 0; P = d[f"P{l}"]; W[klart, :, 0] = (FODER[0] + (P[klart, :, 0] * 4 % 1) * 0 + 70 + P[klart, :, 0] * 120) / S; W[klart, :, 1] = 1 - (FODER[1] + 70 + (P[klart, :, 2] + .35) * 100) / S; fx, fy = X.mean(1), Yp.mean(1)
            for box, x, y, k in RUTA[n + v]: m = ~klart & (fx >= box[0]) & (fx <= box[2]) & (fy >= box[1]) & (fy <= box[3]); W[m, :, 0] = (x + (X[m] - box[0]) * k) / S; W[m, :, 1] = 1 - (y + (Yp[m] - box[1]) * k) / S; klart = klart | m
            assert klart.all(), (helt, l, (~klart).sum()); ut[f"{n + v}{helt[len(n):]}|P{l}"], ut[f"{n + v}{helt[len(n):]}|U{l}"], ut[f"{n + v}{helt[len(n):]}|N{l}"] = P.astype("f4"), W.astype("f4"), d[f"N{l}"].astype("f2")
        ut[f"{n + v}{helt[len(n):]}|hank"] = d["hank"]
np.savez_compressed(Path(__file__).with_name("plagg.npz"), **ut); print(sorted({k.split("|")[0] for k in ut}), round(Path(__file__).with_name("plagg.npz").stat().st_size / 1e6, 2), "MB")
