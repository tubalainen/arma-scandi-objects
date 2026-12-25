r"""Vattentornens egna texturer: ärgad koppar (från Nano Banana 3-bilden, gjord sömlös) och rinnmärken (opacitet).

    python tools\vattentorn\make_tex.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / ".tmp/vattentorn/tex/koppar_raw.png"
OUT = ROOT / "mod/SkandinaviskaObjekt/Assets/Structures/Industrial/Nordic/Vattentorn/Data"
PNG = ROOT / ".tmp/vattentorn/png"
OUT.mkdir(parents=True, exist_ok=True)
N = 1024


def seamless(a, ax, w):
    """Kantens sista w bildpunkter tonas över till bilden före kanten: samma värde på båda sidor om sömmen."""
    a = np.moveaxis(a, ax, 0)
    n = len(a) - w
    t = np.linspace(0, 1, w)[(...,) + (None,) * (a.ndim - 1)]
    out = a[:n].copy()
    out[:w] = a[n:] * (1 - t) + a[:w] * t
    return np.moveaxis(out, 0, ax)


c = np.asarray(Image.open(SRC).convert("RGB")).astype(float) / 255
c = seamless(c, 1, 256)                                  # i sidled; på höjden ligger skarvarna redan på jämna fjärdedelar
c = seamless(c, 0, 64)
g = c.mean(2, keepdims=True)
c = np.clip((g + (c - g) * 0.72) * 0.86, 0, 1)           # mattare och mörkare än bilden
c = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).resize((N, N), Image.LANCZOS))
rough = np.full((N, N, 1), 200, np.uint8)
Image.fromarray(np.concatenate([c, rough], 2), "RGBA").save(OUT / "SO_VTorn_Copper_BCR.tif", compression="tiff_lzw")
Image.fromarray(c).save(PNG / "SO_VTorn_Copper.png")

rng = np.random.default_rng(1964)
x, y = np.arange(N), np.linspace(0, 1, N)[:, None]        # y 0 = överkant
A = np.zeros((N, N))
for _ in range(150):
    x0, w = rng.uniform(0, N), rng.choice([2, 4, 8, 18, 40], p=[.2, .3, .25, .15, .1]) * rng.uniform(.7, 1.3)
    ln, s = rng.beta(1.6, 2.2) * .95 + .05, rng.uniform(.15, .6) * (0.5 if w > 15 else 1)
    wob = 3 * np.sin(y * rng.uniform(3, 9) + rng.uniform(0, 6))
    d = (x - x0 - wob + N / 2) % N - N / 2
    A = 1 - (1 - A) * (1 - s * np.exp(-(d / w) ** 2) * np.clip(1 - y / ln, 0, 1) ** .7)
f = np.fft.fft2(rng.standard_normal((N, N)))
k = np.hypot(np.fft.fftfreq(N)[:, None] * .5, np.fft.fftfreq(N)[None])
n = np.fft.ifft2(f * np.exp(-(k * 60) ** 2)).real
n = np.clip(.5 + n / n.std() * .2, 0, 1)
A = np.clip(A * (.55 + .7 * n) + .10 * (1 - y) ** 3 * n, 0, .8) * np.clip(y * 60, 0, 1) * np.clip((1 - y) * 20, 0, 1)
a = (A * 255).astype(np.uint8)
Image.fromarray(a, "L").convert("RGB").save(OUT / "SO_VTorn_Streak_A.tif", compression="tiff_lzw")
Image.fromarray(a, "L").save(PNG / "SO_VTorn_Streak.png")
print("koppar medel", c.mean((0, 1)).round(), "rinnmärken medel", a.mean().round(1))
