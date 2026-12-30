r"""Hemmens grafik: papper, tyger och bakverk (Stad_Hem) och fasadens smuts (Stad_Smuts med alfa).   python tools\nyahus\stad\tex_hem.py   Alla namn är påhittade."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
H = Path(__file__).resolve().parent; ROOT = H.parents[2]; UT = ROOT / ".tmp/nyahus/in"; q = np.random.default_rng(14); B = {}
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s); HAND = "segoepr"
PAPP, MORK, BLA, ROD, GRON = (218, 212, 196), (44, 46, 50), (46, 74, 122), (158, 58, 46), (74, 104, 68)


def ny(w, h, c=PAPP): im = Image.new("RGB", (w * 2, h * 2), c); return im, ImageDraw.Draw(im)
def in_(n, im): B[n] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
def t(d, xy, s, f, st, c=MORK, ank="mm"): d.text(xy, s, font=F(f, st), fill=c, anchor=ank)


im, d = ny(150, 220, (222, 214, 178)); [d.line((0, 70 + i * 44, 300, 70 + i * 44), fill=(170, 178, 184), width=2) for i in range(9)]
for i, s in enumerate(("Handla", "mjölk 2 l", "kaffe", "smör", "potatis", "ägg", "frimärken", "tvättmedel")): t(d, (24, 48 + i * 44), s, HAND, 34 if i else 38, BLA, "lm")
d.line((22, 136, 150, 132), fill=BLA, width=4); in_("p_inkop", im)
im, d = ny(200, 140, (150, 178, 192)); d.rectangle((0, 150, 400, 280), fill=(72, 104, 122)); d.polygon([(0, 160), (90, 128), (190, 140), (250, 160)], fill=(92, 98, 92)); d.rectangle((250, 96, 330, 160), fill=ROD); d.polygon([(240, 98), (290, 60), (340, 98)], fill=(66, 58, 54)); d.rectangle((274, 116, 298, 138), fill=PAPP); d.polygon([(230, 170), (400, 150), (400, 210), (280, 200)], fill=(112, 112, 102)); t(d, (12, 252), "Hälsningar från kusten", "georgiai", 28, PAPP, "lm"); in_("p_vykort1", im)
im, d = ny(200, 140, (196, 172, 130)); d.polygon([(0, 180), (110, 70), (190, 150), (270, 60), (400, 190), (400, 280), (0, 280)], fill=(92, 104, 122)); d.polygon([(110, 70), (84, 98), (140, 100)], fill=PAPP); d.polygon([(270, 60), (240, 94), (306, 96)], fill=PAPP); d.rectangle((0, 200, 400, 280), fill=(120, 112, 62)); [d.polygon([(x, 236), (x + 14, 170), (x + 28, 236)], fill=(48, 70, 52)) for x in (20, 56, 310, 350)]; t(d, (200, 258), "Fjällen i september", "georgiai", 28, PAPP); in_("p_vykort2", im)
im, d = ny(256, 180, (224, 219, 206))                                                                    # barnteckning: hus, sol, familj
d.line([(20, 300), (180, 292), (340, 302), (495, 294)], fill=(76, 128, 70), width=12); d.polygon([(70, 300), (72, 180), (190, 178), (194, 298)], outline=ROD, width=8); d.line([(60, 184), (130, 110), (204, 180)], fill=(110, 70, 44), width=9); d.rectangle((112, 236, 146, 298), outline=BLA, width=6)
d.ellipse((400, 24, 466, 88), outline=(206, 160, 40), width=9); [d.line((433 + 44 * np.cos(v), 56 + 42 * np.sin(v), 433 + 66 * np.cos(v), 56 + 62 * np.sin(v)), fill=(206, 160, 40), width=6) for v in np.arange(0, 6.2, .8)]
for x, h, c in ((260, 110, BLA), (322, 98, ROD), (382, 62, (196, 120, 40)), (426, 48, GRON)): d.ellipse((x - 15, 296 - h - 26, x + 15, 300 - h), outline=MORK, width=4); d.line((x, 298 - h, x, 268), fill=c, width=9); d.line((x - 24, 288 - h * .7, x + 24, 284 - h * .7), fill=c, width=6); d.line((x, 268, x - 12, 298), fill=MORK, width=5); d.line((x, 268, x + 12, 298), fill=MORK, width=5)
t(d, (330, 334), "mamma pappa jag Alva", HAND, 26, BLA); in_("p_barn1", im)
im, d = ny(180, 240, (222, 217, 204)); d.ellipse((70, 170, 270, 330), outline=(150, 96, 50), width=10); d.ellipse((210, 90, 310, 190), outline=(150, 96, 50), width=10); [d.line((x, 320, x + 4, 400), fill=(150, 96, 50), width=9) for x in (110, 150, 200, 240)]; d.ellipse((268, 126, 280, 138), fill=MORK); d.line([(74, 230), (30, 180), (20, 200)], fill=(150, 96, 50), width=9); d.line([(225, 98), (215, 50), (250, 92)], fill=(150, 96, 50), width=7); t(d, (180, 446), "HUNDEN  Elis 5", HAND, 36, ROD); in_("p_barn2", im)
im, d = ny(200, 270, (178, 82, 66)); d.rectangle((0, 110, 400, 540), fill=(168, 176, 140)); t(d, (200, 58), "Lugna Veckan", "georgiab", 54, PAPP)
for i in range(26): x, y, r = q.uniform(20, 380), q.uniform(250, 520), q.uniform(16, 34); d.ellipse((x - r, y - r, x + r, y + r), fill=[(196, 120, 110), (206, 176, 96), (176, 150, 176), (212, 204, 188)][i % 4]); d.ellipse((x - r * .3, y - r * .3, x + r * .3, y + r * .3), fill=(160, 118, 52))
t(d, (20, 150), "Baka med rabarber", "arialbd", 34, MORK, "lm"); t(d, (20, 194), "Så får du fina pelargoner", "arial", 30, MORK, "lm"); in_("p_tidning", im)
im, d = ny(200, 270); t(d, (200, 34), "Veckans korsord", "georgiab", 40)
for i in range(11):
    for j in range(13):
        x, y = 24 + i * 32, 70 + j * 34; s = q.random() < .17; d.rectangle((x, y, x + 32, y + 34), fill=(188, 180, 160) if s else (228, 223, 210), outline=(90, 90, 88), width=2)
        if not s and q.random() < .45: t(d, (x + 16, y + 18), "ABDEFGHIKLMNORSTUVÅÄÖ"[q.integers(21)], HAND, 22, BLA)
        elif s: d.line((x + 5, y + 12, x + 27, y + 12), fill=MORK, width=2); d.line((x + 5, y + 20, x + 22, y + 20), fill=MORK, width=2)
in_("p_korsord", im)
im, d = ny(400, 270, (224, 218, 200)); d.line((400, 0, 400, 540), fill=(160, 152, 136), width=4); t(d, (200, 34), "Vals i a-moll", "georgiai", 34)
for s in (0, 1):
    for r in range(6):
        y0 = 80 + r * 76; [d.line((30 + s * 400, y0 + k * 9, 372 + s * 400, y0 + k * 9), fill=(90, 88, 84), width=1) for k in range(5)]; [d.line((x + s * 400, y0, x + s * 400, y0 + 36), fill=MORK, width=2) for x in (30, 144, 258, 372)]
        for k in range(15): x, y = 46 + k * 22 + s * 400, y0 + 4.5 * q.integers(0, 9); d.ellipse((x - 6, y - 4, x + 6, y + 4), fill=MORK); d.line((x + 5, y, x + 5, y - 26), fill=MORK, width=2)
in_("p_noter", im)
im, d = ny(170, 280, (222, 216, 200)); d.rectangle((14, 14, 326, 250), fill=(132, 152, 116)); d.rectangle((14, 14, 326, 110), fill=(166, 188, 196)); d.polygon([(40, 250), (150, 130), (176, 130), (230, 250)], fill=(182, 164, 124)); [d.rectangle((x, 60, x + 9, 220), fill=(216, 212, 200)) for x in (60, 96, 262, 296)]; t(d, (170, 290), "SEPTEMBER", "georgiab", 38, ROD)
for i in range(30): t(d, (40 + i % 7 * 43, 340 + i // 7 * 44), str(i + 1), "arial", 26, ROD if i % 7 == 6 else MORK)
d.ellipse((150, 408, 190, 446), outline=BLA, width=4); in_("p_almanacka", im)
im, d = ny(200, 280, (58, 72, 92)); t(d, (200, 80), "Vårkonsert", "georgiab", 62, (214, 200, 160)); t(d, (200, 150), "Björkåsa musikskola", "georgia", 34, PAPP); [d.line((60, 230 + k * 22, 340, 214 + k * 22), fill=(150, 156, 160), width=3) for k in range(5)]
for x, y in ((110, 292), (170, 262), (232, 276), (292, 240)): d.ellipse((x - 17, y - 12, x + 17, y + 12), fill=(214, 200, 160)); d.line((x + 15, y, x + 15, y - 76), fill=(214, 200, 160), width=5)
t(d, (200, 420), "Söndag 14 maj kl 15", "georgia", 32, PAPP); t(d, (200, 470), "Bygdegården, fri entré", "georgia", 30, PAPP); in_("p_konsert", im)


def vav(c, h, w, s=.08): y, x = np.mgrid[0:h, 0:w]; b = G(q.normal(size=(h, w)), 3, mode="wrap"); return np.array(c, "f4") * (1 + s * np.sin(x * np.pi / 2) * np.sin(y * np.pi / 2) + b / b.std() * .025)[..., None]
def ut(n, a): B[n] = Image.fromarray(a.clip(0, 255).astype("uint8"))


y, x = np.mgrid[0:256, 0:256]; a = np.zeros((256, 256, 3)); C = ((92, 116, 142), (176, 96, 84), (206, 196, 172), (126, 144, 108), (200, 164, 96), (150, 128, 150), (206, 196, 172))      # lapptäcke
for i in range(6):
    for j in range(6):
        s = (slice(j * 43, min(256, j * 43 + 43)), slice(i * 43, min(256, i * 43 + 43))); c = C[(i * 3 + j * 5) % 7]; v = vav(c, 256, 256)[s]; xx, yy = x[s], y[s]; k = (i + 2 * j) % 4
        m = ((xx % 11 < 4) if k == 0 else ((xx % 14 - 7) ** 2 + (yy % 14 - 7) ** 2 < 8) if k == 1 else ((xx % 12 < 6) ^ (yy % 12 < 6)) if k == 2 else np.zeros(xx.shape, bool)); v[m] *= .80; a[s] = v
a[(x % 43 < 2) | (y % 43 < 2)] *= .72; ut("t_lapp", a)
a = vav((98, 112, 124), 256, 256); m1, m2 = (x % 64 < 22), (y % 64 < 22); a[m1] *= (.66, .70, .78); a[m2] *= (.66, .70, .78); a[(abs(x % 64 - 43) < 2) | (abs(y % 64 - 43) < 2)] = (176, 160, 126); ut("t_rutfilt", a)                          # yllefilt
for n, c in (("t_stickr", (142, 48, 42)), ("t_stickb", (62, 80, 108)), ("t_stickg", (126, 122, 112))):
    y, x = np.mgrid[0:128, 0:128]; u = (x % 8) / 8; k = .72 + .34 * np.abs(np.sin(np.pi * ((y / 7) + np.abs(u - .5) * 1.4))) * (1 - .55 * (np.abs(u - .5) > .44)); a = np.array(c)[None, None] * k[..., None]; b = G(q.normal(size=(128, 128)), 2); ut(n, a * (1 + b / b.std() * .05)[..., None])
yy, xx = np.mgrid[0:96, 0:128]; b = G(q.normal(size=(96, 128)), 1.2); b /= b.std(); a = np.array((206, 170, 108))[None, None] * (1 + b * .07)[..., None]                       # tårtsnitt: marsipan, grädde, bottnar, sylt, kräm
for y0, y1, c in ((0, 6, (132, 164, 96)), (6, 36, (224, 217, 200)), (56, 62, (150, 44, 44)), (62, 66, (224, 217, 200)), (80, 86, (214, 190, 120))): a[y0:y1] = np.array(c) * (1 + b[y0:y1] * .02)[..., None]
ut("t_snitt", a)
y, x = np.mgrid[-1:1:128j, -1:1:128j]; r, v = np.hypot(x, y), np.arctan2(y, x); sp = np.sin(r * 13 - v); b = G(q.normal(size=(128, 128)), 1.5); b /= b.std(); a = np.where(sp[..., None] > -.1, np.array((226, 218, 200)), np.array((170, 124, 78))) * (1 + b * .05)[..., None]; m = np.hypot(x - .25, y + .2) < .2; a[m] = (208, 122, 44); ut("t_budapest", a)
b = G(q.normal(size=(64, 128)), 1.4); b /= b.std(); s = np.clip(G(q.normal(size=(64, 128)), 2) * 6, 0, .5); a = np.array((184, 142, 92))[None, None] * (1 + b * .13)[..., None]; ut("t_nots", a * (1 - s[..., None]) + 214 * s[..., None])
ut("t_ost", np.array((206, 172, 92))[None, None] * np.ones((32, 32, 1))); ut("t_opal", np.array((206, 198, 176))[None, None] * np.ones((32, 32, 1)))
S = 1024; A = np.zeros((S, S, 3), "f4") + 120; R = {}; RAD = []; hh = 0
for n, im in sorted(B.items(), key=lambda k: -k[1].size[1]):
    w, h = im.size; rad = next((r for r in RAD if r[0] + w + 8 <= S), None)
    if rad is None: rad = [0, hh, h]; RAD.append(rad); hh += h + 8
    x, y = rad[:2]; rad[0] += w + 8; assert y + h <= S, n; A[y:y + h, x:x + w] = np.asarray(im, "f4"); R[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S]
Image.fromarray(np.dstack([A, np.full((S, S), .66 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Stad_Hem_BCR.tif"); Image.fromarray(A.clip(0, 255).astype("uint8")).save(ROOT / ".tmp/nyahus/a_hem.jpg")
# tapet till musikläraren: varm, ljus tegelton med smala dubbelränder och strödda kvistar
N = 512; y, x = np.mgrid[0:N, 0:N]; w = lambda u, p: (u + p / 2) % p - p / 2; f = np.array((186, 158, 130.)); a = np.tile(f, (N, N, 1)); a[(x % 128 < 40)] = f * (.955, .945, .93); a[(abs(x % 128 - 44) < 1.5) | (abs(x % 128 - 124) < 1.5)] = f * (.86, .80, .76)
X, Y = w(x - 84, 128), w(y - (x // 128 % 2) * 64 - 40, 128)
for dx, dy, vi in ((0, -16, 1.57), (-9, -4, .7), (9, 0, 2.44), (-8, 14, .7), (8, 18, 2.44)): U, V = (X - dx) * np.cos(vi) + (Y - dy) * np.sin(vi), -(X - dx) * np.sin(vi) + (Y - dy) * np.cos(vi); a[(U / 9) ** 2 + (V / 3.6) ** 2 < 1] = (134, 122, 92)
a[(abs(X) < 1.2) & (abs(Y) < 24)] = (134, 122, 92); a = G(a, (.8, .8, 0), mode="wrap"); b = G(q.normal(size=(N, N)), 60, mode="wrap"); a *= (1 + b / b.std() * .015)[..., None]; Image.fromarray(np.dstack([a, np.full((N, N), .82 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Stad_TapetD_BCR.tif")
f = np.array((206, 192, 156.)); a = np.tile(f, (N, N, 1)); a[(x % 64 < 32)] = f * (.955, .955, .94); a[(abs(x % 64 - 16) < 1.2)] = f * (.90, .87, .80); X, Y = w(x - 48, 64), w(y - (x // 64 % 2) * 64, 128); a[(X / 5) ** 2 + (Y / 9) ** 2 < 1] = f * (.90, .87, .78)      # barnfamiljens: ljusgul med ränder
a = G(a, (.8, .8, 0), mode="wrap"); b = G(q.normal(size=(N, N)), 60, mode="wrap"); a *= (1 + b / b.std() * .012)[..., None]; Image.fromarray(np.dstack([a, np.full((N, N), .8 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Stad_TapetE_BCR.tif")
# fasadsmuts: övre halvan ett band mot sockeln (nederkant = mest), nedre halvan fyra regnspår under fönsterbleck (överkant = mest)
hS, wS = 512, 1024; al = np.zeros((hS, wS)); yy, xx = np.mgrid[0:256, 0:1024]; b1, b2 = G(q.normal(size=(256, 1024)), (14, 22), mode="wrap"), G(q.normal(size=(256, 1024)), 4, mode="wrap"); b1 /= b1.std(); b2 /= b2.std(); hojd = yy / 255 + b1 * .10
al[:256] = np.clip((hojd - .25) / .75, 0, 1) ** 1.8 * (.23 + .04 * b2) * np.clip(yy / 30, 0, 1)
for k in range(4):
    yy, xx = np.mgrid[0:256, 0:256]; m = np.zeros((256, 256))
    for i in range(9): c, br, L = q.uniform(45, 210), q.uniform(3, 11), q.uniform(90, 235); m += np.exp(-((xx - c - 3 * np.sin(yy / 40 + i)) / br) ** 2) * np.clip(1 - yy / L, 0, 1) ** 1.3 * q.uniform(.10, .24)
    al[256:, k * 256:k * 256 + 256] = np.clip(m, 0, .32) * np.clip(yy / 5, 0, 1)
    R[f"s_regn{k}"] = [(k * 256 + 2) / wS, 2 / hS, (k * 256 + 254) / wS, 254 / hS]
R["s_band"] = [2 / wS, 258 / hS, (wS - 2) / wS, 510 / hS]; c = np.tile(np.array((92, 86, 72.)), (hS, wS, 1)); Image.fromarray(np.dstack([c, np.full((hS, wS), .85 * 255)]).astype("uint8"), "RGBA").save(UT / "SO_Stad_Smuts_BCR.tif"); Image.fromarray((al * 255).clip(0, 255).astype("uint8")).save(UT / "SO_Stad_Smuts_A.tif")
(H / "rutor_hem.json").write_text(json.dumps(R, indent=0)); print(len(R), "rutor, fyllt till", hh)
