r"""Gemensamma ytor för de nya husen: gjutgods, galvad plåt, väderbiten vit träfärg och trappbetong.   python tools\nyahus\tex_yta.py   -> .tmp\nyahus\in\SO_Bst_<yta>_BCR.tif   Sömlösa, alfa = strävhet."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
ROOT = Path(__file__).resolve().parents[2]; UT = ROOT / ".tmp/nyahus/in"; q = np.random.default_rng(37)


def b(n, s, k=1.):
    """Sömlöst brus, medel 0 och spridning 1. s = storlek i bildpunkter (rad, kolumn)."""
    a = gaussian_filter(q.normal(size=(n, n)), s, mode="wrap"); return (a - a.mean()) / a.std() * k


def mjuk(x, a, c): t = np.clip((x - a) / (c - a), 0, 1); return t * t * (3 - 2 * t)
def bl(A, f, m): return A * (1 - m[..., None]) + np.array(f, float) * m[..., None]
def spara(n, A, ro): Image.fromarray(np.dstack([np.minimum(A, 216), ro * 255]).clip(0, 255).astype("uint8"), "RGBA").save(UT / f"SO_Bst_{n}_BCR.tif"); Image.fromarray(np.minimum(A, 216).clip(0, 255).astype("uint8")).save(ROOT / f".tmp/nyahus/a_y{n}.jpg", quality=90)


# gjutgods: sandig yta, torkad olja, damm och lite rost. 0,5 m per varv
N = 512; g = b(N, 1.0) * .05 + b(N, 2.4) * .05 + b(N, 40) * .06; A = np.ones((N, N, 1)) * np.array((122, 118, 112.)) * (1 + g)[..., None]; ro = .74 + b(N, 6) * .03
m = mjuk(b(N, 26) + .5 * b(N, 5), .7, 1.7); A = bl(A, (126, 92, 66), m * .55)                                               # flygrost
m = mjuk(b(N, (34, 17)) + .45 * b(N, 4), .25, 1.3); A = bl(A, (58, 52, 45), m * .72); ro -= .26 * m                       # oljefilm med damm i
m = mjuk(b(N, 9) + .4 * b(N, 2), 1.5, 2.4); A = bl(A, (44, 40, 36), m * .7); spara("Gjut", A, ro)

# galvad plåt efter trettio år: matt, blek, svag kristallstruktur, vitrost och smuts i stråk. 1 m per varv
N = 1024; P = q.uniform(0, N, (900, 2)); from scipy.spatial import cKDTree  # noqa: E402
yy, xx = np.mgrid[0:N, 0:N]; i = cKDTree(P, boxsize=N).query(np.stack([(yy + b(N, 7, 3)) % N, (xx + b(N, 7, 3)) % N], -1).reshape(-1, 2))[1].reshape(N, N); kr = gaussian_filter(q.normal(size=900)[i], .8, mode="wrap")
A = np.ones((N, N, 1)) * np.array((150, 151, 149.)) * (1 + kr * .014 + b(N, 90) * .045 + b(N, 24) * .022 + b(N, 1.2) * .012)[..., None]; ro = .62 + kr * .02 + b(N, 40) * .04
m = mjuk(b(N, 34) + .5 * b(N, 7) + .25 * b(N, 2), .9, 2.0); A = bl(A, (178, 177, 170), m * .42); ro += .14 * m           # vitrost
m = mjuk(b(N, 60) + .45 * b(N, 10), .5, 1.8); A = bl(A, (112, 109, 100), m * .42); ro += .08 * m                          # smuts
m = mjuk(b(N, 3.2) + .7 * b(N, 40), 3.0, 4.0); A = bl(A, (124, 86, 58), m * .55); spara("Galv", A, ro)                    # enstaka rostprickar

# vit linoljefärg på bräda, fibern längs u: kritad, sprickor längs fibern, lite trä som tittar fram, grå strimmor. 1 m per varv
fib = b(N, (1.1, 60)); A = np.ones((N, N, 1)) * np.array((197, 191, 173.)) * (1 + fib * .018 + b(N, (3, 110)) * .022 + b(N, 70) * .03)[..., None]; ro = .72 + fib * .02
m = mjuk(b(N, (9, 90)) + .5 * b(N, (3, 22)), .8, 2.1); A = bl(A, (150, 145, 126), m * .55)                                # grånat smutsstråk
s = mjuk(b(N, (.9, 34)), 2.05, 2.7) * mjuk(b(N, (30, 60)), -.2, .9); A = bl(A, (98, 90, 76), s * .8)                      # torrsprickor
f = b(N, (4.5, 20)) + .9 * b(N, (16, 60)) + .35 * b(N, 1.6); m = mjuk(f, 2.45, 2.75); k = mjuk(f, 2.25, 2.45) * (1 - m); A = bl(A, (214, 209, 192), k * .5); tr = np.array((128, 114, 94.)) * (1 + fib * .10)[..., None]; A = A * (1 - m[..., None] * .9) + tr * m[..., None] * .9; ro += .14 * m
spara("Vit", A, ro)

# trappbetong: nött, ballast som syns, mörka vattenfläckar, alger och järnfläckar. 1 m per varv
A = np.ones((N, N, 1)) * np.array((139, 135, 125.)) * (1 + b(N, 1.1) * .035 + b(N, 4) * .03 + b(N, 70) * .06)[..., None]; ro = .86 + b(N, 20) * .03
P = q.uniform(0, N, (2600, 2)); r = q.uniform(1.5, 6.5, 2600); d, i = cKDTree(P, boxsize=N).query(np.stack([yy, xx], -1).reshape(-1, 2)); d, i = d.reshape(N, N), i.reshape(N, N); m = mjuk(r[i] - d + b(N, 1.5, .8), 0, 1.6) * mjuk(b(N, 45), -.1, 1.0); st = np.array([(118, 112, 104), (156, 148, 134), (98, 95, 92), (150, 134, 116)], float)[q.integers(0, 4, 2600)][i]; A = A * (1 - .55 * m[..., None]) + st * .55 * m[..., None]
m = mjuk(b(N, 50) + .5 * b(N, 9) + .2 * b(N, 2.5), .3, 1.7); A = bl(A, (92, 89, 80), m * .55); ro -= .06 * m
m = mjuk(b(N, 38) + .6 * b(N, 5) + .3 * b(N, 1.6), 1.2, 2.3); A = bl(A, (84, 88, 62), m * .50)                            # alger
m = mjuk(b(N, 1.6), 2.9, 3.4); A = bl(A, (70, 67, 61), m * .7); m = mjuk(b(N, (24, 12)) + .4 * b(N, 4), 2.1, 3.0); A = bl(A, (138, 102, 72), m * .4); spara("Betong", A, ro); print("klart")
