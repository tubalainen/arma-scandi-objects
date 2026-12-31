r"""Väskornas ytor, målade per panel som yta.py: nylonväv, kantband, dragkedjor, ficka, reflex, nätrygg, vadderade remmar.
    python tools\skola\klader\vyta.py <mapp>"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent)); import yta as Y, vaska as VA  # noqa: E402
S, SK = 2048, 1500.
# del -> (x0, y0) i pixlar för panelens origo (x=0, z=0) respektive (längs=0, tvärs=0)
ORG = {0: (260, 20), 1: (760, 20), 3: (10, 700), 4: (1260, -260), 5: (10, 960), 6: (10, 1120), 7: (10, 1250)}
FARG = {"Ryggsack": ((46, 54, 68), (28, 30, 34), (120, 58, 46)), "Ryggsack2": ((58, 62, 58), (30, 31, 32), (112, 96, 66))}


def uv(x, z, d):
    x, z, d = np.broadcast_arrays(x, z, d); X, Yp = np.zeros(d.shape), np.zeros(d.shape)
    for k, (a, b) in ORG.items(): m = d == k; pl = k in (0, 1, 4); X[m] = a + x[m] * SK; Yp[m] = b - z[m] * SK if pl else b + z[m] * (SK if k < 6 else 110)
    return np.stack([X / S, 1 - Yp / S], -1)


class Duk(Y.Duk):
    def __init__(s, n): s.n, s.p, s.r = n, VA.VASKA[n], np.random.default_rng(len(n) + 3); s.f = FARG[n]; s.H = np.zeros((S, S), np.float32); s.C = np.zeros((S, S, 3), np.float32) + np.array(s.f[0], np.float32); s.M = np.zeros((S, S), np.float32) + .66
    def P(s, x, z, d=0): q = uv(x, z, np.array(d)); return (float(q[..., 0]) * S, float(1 - q[..., 1]) * S)


def gor(n):
    s = Duk(n); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); p = s.p; mork = np.array(s.f[1], np.float32)
    s.H += (np.sign(np.sin(xx * np.pi / 2.6)) * np.sign(np.sin(yy * np.pi / 2.6))) * .07 + s.brus(1.2, 1) * .15; s.C *= (1 + .035 * np.sign(np.sin(xx * np.pi / 2.6)) * np.sign(np.sin(yy * np.pi / 2.6)) + .025 * s.brus(2, 2))[..., None]
    s.H += np.clip(s.brus(12, 9) * s.brus(30, 10), -2, 2) * 1.1
    # rygg och remmar i svart nät/skum
    a, b = ORG[1]; r = ((xx > a - 245) & (xx < a + 245) & (yy < 690)).astype(np.float32); rem = ((yy > 1110) & (yy < 1370)).astype(np.float32); nat = np.clip(np.sin(xx * np.pi / 4.2) * np.sin((yy + (xx // 8.4) * 4) * np.pi / 4.2), 0, 1)
    for m in (r, rem): s.C = s.C * (1 - m[..., None]) + mork * (1.15 - .5 * nat)[..., None] * m[..., None]; s.H -= m * nat * 1.1; s.M = s.M * (1 - m) + .9 * m
    for x0 in (-.075, .075): s.som([(x0, -.05), (x0, -p["h"] + .05)], 1, False)
    H, L = VA.ram(p["b"] - .007, -p["h"] + .007, -.007, p["rt"], p["rb"]); ram = [tuple(q) for q in H] + [tuple(H[0])]
    for d in (0, 1):                                                                             # kantband runt panelen
        m = s.linje(ram, d, 13); m = np.clip(m, 0, 1); s.C = s.C * (1 - m[..., None]) + mork * 1.1 * m[..., None]; s.H += Y.gaussian_filter(m, 2.2) * 3.4; s.som([(q[0] * .955, (q[1] + p["h"] / 2) * .97 - p["h"] / 2) for q in ram], d, False)
    # kilen: dragkedja över överdelen, två löpare, band i kanterna
    n0 = L * .33; w = p["d"]
    def dk(x0, x1, z, d, br=.0042):
        a, b = s.P(x0, z, d), s.P(x1, z, d); y = a[1]; q = br * SK; band = s.mask(lambda t: t.rectangle([a[0], y - q, b[0], y + q], fill=255), .8); s.C = s.C * (1 - band[..., None]) + mork * .9 * band[..., None]; s.H = s.H * (1 - band) - .8 * band; m = s.mask(lambda t: [t.rectangle([k, y - q * .40 + (.9 if j % 2 else -.9), k + 1.3, y + q * .40 + (.9 if j % 2 else -.9)], fill=255) for j, k in enumerate(np.arange(a[0], b[0], 2.6))], .4); s.H += m * 2.6; s.C = s.C * (1 - m[..., None]) + np.array((94, 94, 96)) * m[..., None]; s.M = s.M * (1 - m) + .4 * m
        for g in (-1, 1): s.som([(x0, z + g * br * 1.35), (x1, z + g * br * 1.35)], d, False)
    dk(0, n0, w * .60, 3), dk(L - n0, L, w * .60, 3)
    for z in (.006, w - .006): m = s.linje([(0, z), (L, z)], 3, 11); s.C = s.C * (1 - m[..., None]) + mork * 1.1 * m[..., None]; s.H += Y.gaussian_filter(m, 2) * 2.6
    # ytterfickan: egen dragkedja, reflexrand, påsydd lapp
    Hf, Lf = VA.ram(p["fb"] - .006, p["fz"][0] + .006, p["fz"][1] - .006, p["frt"], .03); fr = [tuple(q) for q in Hf] + [tuple(Hf[0])]; m = s.linje(fr, 4, 11); s.C = s.C * (1 - m[..., None]) + mork * 1.1 * m[..., None]; s.H += Y.gaussian_filter(m, 2) * 3.; dk(-p["fb"] + .025, p["fb"] - .025, p["fz"][1] - .032, 4)
    zr = (p["fz"][0] + p["fz"][1]) / 2 - .012; m = s.linje([(-p["fb"], zr), (p["fb"], zr)], 4, 21); s.C = s.C * (1 - m[..., None]) + (np.array((146, 148, 146)) * (1 - .10 * np.clip(s.brus(5, 21), 0, 2))[..., None]) * m[..., None]; s.M = s.M * (1 - m) + .42 * m; s.som([(-p["fb"], zr + .010), (p["fb"], zr + .010)], 4, False), s.som([(-p["fb"], zr - .010), (p["fb"], zr - .010)], 4, False)
    a, b = s.P(-.030, -.085, 0), s.P(.030, -.112, 0); m = s.mask(lambda t: t.rounded_rectangle([*a, *b], 6, fill=255), .6); s.C = s.C * (1 - m[..., None]) + np.array(s.f[2], np.float32) * m[..., None]; s.H += m * 1.8; s.som([(-.028, -.087), (.028, -.087), (.028, -.110), (-.028, -.110), (-.028, -.087)], 0, False)
    s.som([(-p["b"], -.150), (p["b"], -.150)], 0)
    for k in (6, 7):
        for t in (.0, .25, .5, .75): pass
        m = s.linje([(.0, .25), (.60, .25)], k, 7) + s.linje([(.0, .0), (.60, .0)], k, 7); m = np.clip(m, 0, 1); s.H += Y.gaussian_filter(m, 1.6) * 2.4; s.C = s.C * (1 - m[..., None]) + np.array(s.f[0], np.float32) * .8 * m[..., None]
    # bruk: hörn och botten nötta och dammiga, blekt upptill
    for d in (0, 1):
        ox, oy = ORG[d]; z = (yy - oy) / SK; m = (np.abs(xx - ox) < 245) & (yy < 690); bot = np.clip((z - p["h"] + .06) / .06, 0, 1) * m; s.C = s.C * (1 - (bot * .22)[..., None]) + np.array((112, 104, 92)) * (bot * .22 * np.clip(.6 + .5 * s.brus(9, 41), 0, 1.4))[..., None]
    ny = np.clip(s.brus(4, 51) * .5 + Y.gaussian_filter(np.clip(s.H - 2.2, 0, 3), 1), 0, 1) * .05; s.C = s.C * (1 - ny[..., None]) + np.array((132, 128, 120)) * ny[..., None]; s.C *= (1 + .035 * s.brus(55, 31))[..., None]; s.C *= (1 + np.clip((s.H - Y.gaussian_filter(s.H, 3)) * .06, -.2, .13))[..., None]; return s


if __name__ == "__main__":
    M = Path(sys.argv[1])
    for n in VA.VASKA: s = gor(n); Image.fromarray(s.C.clip(6, 235).astype("uint8")).save(M / f"{n}_farg.png"); Image.fromarray((s.H * 900 + 32768).clip(0, 65535).astype("uint16")).save(M / f"{n}_hojd.png"); Image.fromarray((s.M.clip(.2, .98) * 255).astype("uint8")).save(M / f"{n}_matt.png"); print(n)
    for n, c, d in (("Pennfodral", (64, 78, 96), (30, 31, 34)), ("Gympapase", (58, 64, 74), (150, 150, 146))):            # två stycken, 0 och 1, bredvid varandra i en egen ruta
        s = Duk.__new__(Duk); s.n, s.p, s.r, s.f = n, VA.KUDDE[n], np.random.default_rng(4), (c, d); S_ = Y.S; s.H = np.zeros((S, S), np.float32); s.C = np.zeros((S, S, 3), np.float32) + np.array(c, np.float32); s.M = np.zeros((S, S), np.float32) + .8; yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); p = s.p; mork = np.array(d, np.float32)
        s.H += (np.sin(xx * np.pi / 2.2) + np.sin(yy * np.pi / 2.2)) * .2 + s.brus(1.2, 1) * .2; s.C *= (1 + .04 * s.brus(1, 2) + .03 * s.brus(30, 3))[..., None]; H, L = VA.ram(p["b"] - .006, -p["h"] + .006, -.006, p["r"], p["r"]); r = [tuple(q) for q in H] + [tuple(H[0])]
        for k in (0, 1): s.som(r, k, False)
        if n == "Pennfodral":
            a, b = s.P(-p["b"] + .012, -.020, 0), s.P(p["b"] - .012, -.020, 0); y = a[1]; m = s.mask(lambda t: t.rectangle([a[0], y - 9, b[0], y + 9], fill=255), .8); s.C = s.C * (1 - m[..., None]) + mork * m[..., None]; s.H = s.H * (1 - m) - m; q = s.mask(lambda t: [t.rectangle([k, y - 2.6 + 1.4 * (j % 2), k + 1.3, y + 1.6 + 1.4 * (j % 2)], fill=255) for j, k in enumerate(np.arange(a[0], b[0], 2.6))], .4); s.H += q * 2.6; s.C = s.C * (1 - q[..., None]) + 100 * q[..., None]; s.M = s.M * (1 - q) + .4 * q; f = s.linje([(-.03, -.055), (.0, -.050), (.02, -.060), (.045, -.054)], 0, 3); s.C = s.C * (1 - f[..., None] * .7) + np.array((190, 188, 180)) * f[..., None] * .7
        else:
            m = s.mask(lambda t: t.rectangle([*s.P(-.20, -.255, 0), *s.P(.20, -.285, 0)], fill=255), .8); s.C = s.C * (1 - m[..., None]) + mork * .95 * m[..., None]; s.som([(-.155, -.045), (.155, -.045)], 0)
        smuts = np.clip(s.brus(26, 7) - 1.1, 0, 1) * .16; s.C *= (1 - smuts)[..., None]; s.C *= (1 + np.clip((s.H - Y.gaussian_filter(s.H, 3)) * .06, -.2, .13))[..., None]; Image.fromarray(s.C.clip(6, 235).astype("uint8")).save(M / f"{n}_farg.png"); Image.fromarray((s.H * 900 + 32768).clip(0, 65535).astype("uint16")).save(M / f"{n}_hojd.png"); Image.fromarray((s.M.clip(.2, .98) * 255).astype("uint8")).save(M / f"{n}_matt.png"); print(n)
