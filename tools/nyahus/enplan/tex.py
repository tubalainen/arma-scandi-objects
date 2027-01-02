r"""python tools\nyahus\enplan\tex.py   Fasadtegel i tre färger (1,2 x 1,2 m: 16 skift, 75 mm) och liggande panel i gråton (1,2 x 1,2 m: sex brädor). BCR: alfa = strävhet. NMO: R/G = normal, B = metall, alfa = AO."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
B = Path(__file__).resolve().parents[3] / ".tmp/nyahus/in"; N = 1024; R = np.random.default_rng(1974); M = N / 1.2
S = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)


def brus(*s):
    """Sömlöst brus, medel 0 och spridning 1."""
    a = nd.gaussian_filter(R.standard_normal((N, N)), s, mode="wrap"); return (a - a.mean()) / a.std()


def spara(n, rgb, ro, h, ao, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * M / 2 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * M / 2 * k; L = np.sqrt(1 + gx * gx + gy * gy); f = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype("u1")
    Image.fromarray(f(np.dstack([S(np.clip(rgb, 0, 1)), ro])), "RGBA").save(B / f"SO_Enp_{n}_BCR.tif"); Image.fromarray(f(np.dstack([-gx / L * .5 + .5, gy / L * .5 + .5, 0 * h, ao])), "RGBA").save(B / f"SO_Enp_{n}_NMO.tif"); print(n, (S(np.clip(rgb, 0, 1)).mean((0, 1)) * 255).round())


y, x = np.mgrid[0:N, 0:N] / M; x = x + .0012 * brus(14, 14); y = y + .0009 * brus(10, 18); sk = np.floor(y / .075).astype(int) % 16; x0 = (x + .12 * (sk % 2)) % 1.2; br = np.floor(x0 / .24).astype(int) % 5
d = np.minimum(np.minimum(x0 % .24, .24 - x0 % .24), np.minimum(y % .075, .075 - y % .075)); sten = np.clip((d - .0052 - .0007 * brus(3, 3)) / .0030, 0, 1); sten = sten * sten * (3 - 2 * sten)      # fogen är drygt 10 mm
val = lambda a: a[sk, br]; ton, drag = val(R.standard_normal((16, 5))), val(R.random((16, 5))); fin, grov, stank = brus(1.1, 1.1), brus(5, 9), brus(60, 90)
h = sten * (.0042 + .0007 * val(R.standard_normal((16, 5)))) + .00022 * fin * sten + .0004 * grov * sten + .00022 * (1 - sten) * brus(1.5, 1.5); ao = .55 + .45 * np.clip(sten + .25, 0, 1)
for n, a, b, fog, sp in (("TegelRod", (.300, .088, .048), (.165, .046, .036), (.300, .275, .235), .15), ("TegelGul", (.460, .290, .125), (.300, .165, .068), (.345, .315, .260), .11), ("TegelVit", (.545, .520, .455), (.455, .425, .360), (.370, .350, .310), .050)):
    t = np.clip(.5 * drag ** 1.7 + .10 * grov, 0, 1)[..., None]; f = np.array(a) * (1 - t) + np.array(b) * t; f = f * (1 + sp * ton + .07 * fin + .05 * stank)[..., None]; g = np.array(fog) * (1 + .10 * brus(1.2, 1.2) + .07 * stank)[..., None]
    spara(n, g * (1 - sten[..., None]) + f * sten[..., None], .84 + .04 * fin * .5 - .03 * sten, h, ao, 1.)
y, x = np.mgrid[0:N, 0:N] / M; br = np.floor(y / .2).astype(int); u = y % .2; fas = np.clip(np.minimum(u, .2 - u) / .0065, 0, 1); spar = (u < .0045) * 1.; adr = brus(1.0, 46) * .6 + brus(2.6, 110) * .6; ton = R.standard_normal(6)[br]      # fasad panel: springa och fas
T = 1 + .028 * ton + .032 * adr + .030 * brus(50, 90); T = T * (.80 + .20 * fas) * (1 - .60 * spar); k = R.uniform(0, 1.2, 6); stumpt = np.abs((x - k[br] + .6) % 1.2 - .6) < .0012; T = T * (1 - .45 * stumpt); v = np.stack([T ** p for p in (1., 1.03, 1.10)], -1) * .88
spara("Brada", v, .80 + .03 * adr, .0045 * fas - .004 * spar - .002 * stumpt + .00016 * adr, .6 + .4 * fas, 1.)
