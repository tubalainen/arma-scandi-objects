r"""python tools\skola\klader\atlas.py <mapp>    packar alla plagg och väskor i en gemensam atlas: plagg_{farg,matt,normal,ao}.png (4096) + tools\skola\klader\plagg.npz med näten
Varje jacka finns i två färger, så att samma plagg aldrig hänger bredvid sin like."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
M, S = Path(sys.argv[1]), 4096; PL = ["Parkas", "Tackjacka", "Skaljacka", "Huvtroja", "Ullrock"]
FARG2 = {"Parkas": (1.62, 1.36, 1.28), "Tackjacka": (2.0, 1.75, 1.15), "Skaljacka": (.36, 1.18, 1.62), "Huvtroja": (.33, .37, .46), "Ullrock": (.62, .70, .84)}          # gånger grundfärgen: khaki, grågrön, blågrå, mörkblå, mörkgrå
las = lambda f, m="RGB": np.asarray(Image.open(M / f).convert(m) if m else Image.open(M / f), np.float32)        # noqa: E731
C, N, MA, AO = np.zeros((S, S, 3), np.float32) + 60, np.zeros((S, S, 2), np.float32) + .5, np.zeros((S, S), np.float32) + 210, np.ones((S, S), np.float32); RUTA = {}


def lagg(n, i, box, x, y, k, farg=None, bak=None):
    """Kopierar en ruta ur plaggets 2048-bild till atlasen i skala k."""
    x0, y0, x1, y1 = box; w, h = round((x1 - x0) * k), round((y1 - y0) * k); assert x + w <= S and y + h <= S, (n, i, x + w, y + h); d = np.load(M / f"{bak or n}_bak.npz"); sk = lambda a: np.stack([np.asarray(Image.fromarray(a[..., j]).resize((w, h), Image.LANCZOS, box=box)) for j in range(a.shape[2])], -1)         # noqa: E731
    c = las(f"{n}_farg.png"); r = las(f"{n}_matt.png", "L"); ao = np.where(d["t"], d["ao"], 1).astype("f4"); ao = gaussian_filter(ao, 1.2)
    if farg: g = c.mean(-1, keepdims=True); m = np.clip(1 - np.abs(c / np.maximum(g, 1) - np.median(c[100:600, 300:460].reshape(-1, 3), 0) / np.median(g[100:600, 300:460])).sum(-1, keepdims=True) * 2.2, 0, 1); c = c * (1 - m) + c * np.array(farg, np.float32) * m
    c = c * (.80 + .20 * np.clip(ao * 1.15, 0, 1))[..., None]; sl = (slice(y, y + h), slice(x, x + w)); C[sl], MA[sl], N[sl], AO[sl] = sk(c), sk(r[..., None])[..., 0], sk(d["n"].astype("f4")), sk(ao[..., None])[..., 0]; RUTA.setdefault(n + ("2" if farg else ""), []).append((box, x, y, k))


finns = lambda n: (M / f"{n}_bak.npz").exists()                                                  # noqa: E731
for v in (0, 1):
    y = v * 1000; x = 0
    for j, n in enumerate(PL):
        if not finns(n): continue
        f = FARG2[n] if v else None; lagg(n, 0, (0, 40, 1024, 900), (2 * j % 5) * 819, y * 0 + v * 1720 + (2 * j // 5) * 690, .80 * .999, f); lagg(n, 1, (1024, 40, 2048, 900), ((2 * j + 1) % 5) * 819, v * 1720 + ((2 * j + 1) // 5) * 690, .80 * .999, f); lagg(n, 2, (50, 1616, 572, 2046), j * 412, v * 1720 + 1384, .76, f)
Y = 3440
for n, box, x, y, k in (("Ryggsack", (0, 0, 1880, 1380), 2064, 1384, .235), ("Ryggsack2", (0, 0, 1880, 1380), 2064, 3104, .235)): pass
for n, x, y, k in (("Ryggsack", 0, 3432, .47), ("Ryggsack2", 915, 3432, .47)):
    if finns(n): lagg(n, 0, (0, 0, 1944, 1400), x, y, k)
if finns("Gympapase"): lagg("Gympapase", 0, (16, 4, 1004, 664), 1830, 3432, .70)
if finns("Pennfodral"): lagg("Pennfodral", 0, (80, 4, 940, 170), 1830, 3900, .95)


def smatt():
    """Skor, lackerad plåt, krom och en skylt: det som ting.py använder."""
    from PIL import ImageDraw, ImageFont
    q = np.random.default_rng(8); br = lambda h, w, s: (lambda a: a / a.std())(gaussian_filter(q.normal(size=(h, w)), s, mode="wrap"))                # noqa: E731
    def lagg_in(x, y, c, ma, hojd):
        h, w = ma.shape; gy, gx = np.gradient(hojd); sl = (slice(y, y + h), slice(x, x + w)); C[sl], MA[sl], AO[sl] = c, ma, 1; N[sl] = np.stack([-gx, gy], -1) / np.sqrt(1 + gx ** 2 + gy ** 2)[..., None] * .5 + .5
    for i, (ov, su, lader) in enumerate((((38, 38, 41), (176, 172, 160), 0), ((44, 54, 74), (150, 147, 138), 0), ((78, 56, 40), (40, 37, 34), 1))):
        w, h = 1186, 206; yy, xx = np.mgrid[0:h, 0:w]; u, v = xx / w, 1 - yy / h; duk_ = np.sin(xx * 2.1) * np.sin(yy * 2.1) * (1 - lader); H = br(h, w, 5) * .25 + duk_ * .20 + (br(h, w, 1.3) * .18 if lader else 0); c = np.array(ov, float) * (1 + .05 * br(h, w, 22) + .035 * br(h, w, 1.2) + .05 * duk_)[..., None]; ma = np.full((h, w), 140. if lader else 214.) + 8 * br(h, w, 9)
        def falt(m, f, hj, mm=None):
            nonlocal c, H, ma
            m = gaussian_filter(m.astype(float), .8); sk = np.clip(gaussian_filter(m, 3) * 1.3 - m, 0, 1); c = c * (1 - .45 * sk)[..., None]; c = c * (1 - m[..., None]) + np.array(f, float) * (1 + .04 * br(h, w, 14))[..., None] * m[..., None]; H = H + hj * m; ma = ma if mm is None else ma * (1 - m) + mm * m
        d = np.abs(u - .5)
        if not lader: falt((v > .24) & (v < .24 + .30 * np.sqrt(np.clip(1 - (d / .105) ** 2, 0, 1))) & (d < .105), np.array(su) * .96, 1.6, 170)        # tåhätta
        falt((np.minimum(u, 1 - u) < .055 + .02 * v) & (v > .24), np.array(ov) * .88, 1.3)                                                             # hälkappa
        falt((v > .955), np.array(ov) * .72, 1.2)
        for b, m in ((.0035, np.abs(np.minimum(u, 1 - u) - (.050 + .02 * v))), (.0035, np.abs(d - (.088 + .16 * np.clip(v - .5, 0, 1))) + 9 * (v < .5)), (.0035, np.abs(np.minimum(u, 1 - u) - .22 - .10 * (v - .5)) + 9 * (v < .24))):
            s_ = (m < b * .45) & (v > .25) & ((yy // 4) % 2 == 0); H = H + 1.0 * gaussian_filter(s_.astype(float), .6); c = c * (1 + .5 * gaussian_filter(s_.astype(float), .6))[..., None]
        for e in range(5):
            for sg in (-1, 1): r2 = np.hypot((u - .5 - sg * .098) * w * .75, (v - .62 - .078 * e) * h); falt(r2 < 4.6, (128, 126, 120), 1.5, 90); falt(r2 < 2.2, (16, 16, 16), -2)
        m = v < .235; su_ = np.array(su, float) * (1 + .03 * br(h, w, 12))[..., None]; c = np.where(m[..., None], su_, c); ma = np.where(m, 190, ma); H = np.where(m, br(h, w, 3) * .10, H); lin = (np.abs(v - .165) < .010); falt(lin, np.array(ov) * .9 if not lader else (24, 22, 20), .8); ra = m & (v < .10) & ((xx // 5) % 2 == 0); H = H + 1.2 * gaussian_filter(ra.astype(float), .7)
        sm = np.clip(br(h, w, 30) * .25 + br(h, w, 9) * .12 + .75 - v * 2.4, 0, 1) * .42; c = c * (1 - sm[..., None]) + np.array((92, 82, 68), float) * sm[..., None] * .8; no = np.clip(1 - d / .08, 0, 1) * np.clip((v - .3) * 4, 0, 1) * np.clip(br(h, w, 6), 0, 1); c = c * (1 + .22 * no)[..., None]; H = H + 1.1 * no * np.sin((v + .02 * br(h, w, 20)) * 60) * .4
        lagg_in(2900, 3440 + i * 218, c, ma, H * .55)
    for x, y, w, h, f, m, k in ((2540, 3450, 340, 200, (143, 145, 132), 112, 1), (2540, 3670, 160, 90, (34, 34, 35), 170, .6), (2720, 3670, 160, 90, (128, 129, 130), 70, .5)):
        rep = np.zeros((h, w)); t = Image.new("L", (w, h)); dr = ImageDraw.Draw(t); [dr.line([(a, b), (a + q.normal() * 26, b + q.normal() * 9)], fill=int(q.integers(60, 180))) for a, b in zip(q.uniform(0, w, 26), q.uniform(0, h, 26))]; rep = np.asarray(t, float) / 255; lagg_in(x, y, np.array(f, float) * (1 + .025 * br(h, w, 16) * k - .22 * rep + .012 * br(h, w, 1))[..., None], m + 40 * rep + 7 * br(h, w, 6), br(h, w, 2.2) * .035)
    e = Image.new("RGB", (160, 90), (112, 40, 36)); d = ImageDraw.Draw(e); d.rectangle([5, 5, 154, 84], outline=(186, 180, 164), width=2); f = ImageFont.truetype("C:/Windows/Fonts/georgiai.ttf", 38); d.text((80, 40), "Norna", font=f, fill=(196, 190, 174), anchor="mm"); d.text((80, 70), "ZIGZAG 260", font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13), fill=(186, 180, 164), anchor="mm"); lagg_in(2540, 3780, np.asarray(e, float), np.full((90, 160), 120.), np.zeros((90, 160)))
    w, h = 480, 260; yy, xx = np.mgrid[0:h, 0:w]; c = np.array((46, 58, 78), float) * (1 + .06 * br(h, w, 12) + .04 * br(h, w, 1))[..., None]; vav = np.sin(xx * 1.6) * np.sin(yy * 1.6); H = .10 * vav + 1.6 * br(h, w, 16) * .5; d = np.abs(yy - 130); m = (d < 9).astype(float); H = H * (1 - m) + m * (.5 + .7 * ((xx // 3) % 2) * (d < 3.2)); c = np.where((d < 9)[..., None], np.array((28, 29, 32), float) + 74 * ((d < 3.2) & ((xx // 3) % 2 == 0))[..., None], c)
    for a in (15, 245, 114, 146): st = (np.abs(yy - a) < 1.3) & ((xx // 6) % 2 == 0); c = np.where(st[..., None], c * 1.45, c)
    no = np.clip(br(h, w, 9) - .9, 0, 1) * .35; c = c * (1 - no[..., None]) + 120 * no[..., None]; lagg_in(2100, 1400, c, np.full((h, w), 205.) - 60 * m, H * .5)
    e = Image.new("RGB", (160, 90), (190, 184, 166)); d = ImageDraw.Draw(e); d.rectangle([0, 0, 160, 20], fill=(58, 84, 112)); d.text((80, 10), "SKOLANS KEMI", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 13), fill=(196, 194, 184), anchor="mm"); d.text((80, 44), "NaCl", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 27), fill=(40, 40, 42), anchor="mm"); d.text((80, 70), "Natriumklorid", font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15), fill=(52, 52, 54), anchor="mm"); lagg_in(2720, 3780, np.asarray(e, float) * (1 + .05 * br(90, 160, 9))[..., None], np.full((90, 160), 200.), np.zeros((90, 160)))


smatt()
r = np.random.default_rng(3); q = gaussian_filter(r.normal(size=(180, 180)), .8); yy, xx = np.mgrid[0:180, 0:180]; C[3900:4080, 2700:2880] = (np.array((50, 49, 50)) * (1 + .12 * q / q.std() * .5 + .06 * np.sin((xx + yy) * 1.4))[..., None]); FODER = (2720, 3920, 140)
Image.fromarray(C.clip(4, 235).astype("uint8")).save(M / "plagg_farg.png"); Image.fromarray(MA.clip(50, 250).astype("uint8")).save(M / "plagg_matt.png"); AO = .42 + .58 * AO.clip(0, 1); Image.fromarray((AO * 255).astype("uint8")).save(M / "plagg_ao.png"); z = np.sqrt(np.clip(1 - ((N * 2 - 1) ** 2).sum(-1), 0, 1)); Image.fromarray((np.dstack([N, z * .5 + .5]).clip(0, 1) * 255 + .5).astype("uint8")).save(M / "plagg_normal.png")
HZ = lambda n: (lambda q: q['V'][json.loads(str(q['G']))['hals_bak'][0]][2])(np.load(M / f'{n}.npz'))          # noqa: E731  stolsplaggens origo = ryggbrickans mitt
ut = {}
for f in sorted(q for q in M.glob("*_nat.npz") if "@" not in q.name):          # plaggen över stolsryggar blev inte bra och är inte med
    helt = f.stem[:-4]; n = helt.partition("@")[0]; d = np.load(f)
    for v in ("", "2"):
        if n + v not in RUTA: continue
        for l in range(3):
            U = d[f"U{l}"]; X, Yp = U[..., 0] * 2048, (1 - U[..., 1]) * 2048; W = np.zeros_like(U); klart = U[:, 0, 0] < 0; FO = FODER if n != 'Huvtroja' else next((x + (1450 - b[0]) * k, y + (330 - b[1]) * k, 140) for b, x, y, k in RUTA[n + v] if b[0] <= 1450 <= b[2] and b[1] <= 330 <= b[3]); P = d[f"P{l}"].copy(); P -= np.array([d["P0"][..., 0].mean(), d["P0"][..., 1].mean(), d["P0"][..., 2].min()], "f4") if n == "Pennfodral" else 0; P -= np.array([0, .035, HZ(n) - .118], "f4") if "@" in helt else 0; W[klart, :, 0] = (FO[0] + 70 + P[klart, :, 0] * 120) / S; W[klart, :, 1] = 1 - (FO[1] + 70 + (P[klart, :, 2] + .35) * 100) / S; fx, fy = X.mean(1), Yp.mean(1)
            for box, x, y, k in RUTA[n + v]: m = ~klart & (fx >= box[0]) & (fx <= box[2]) & (fy >= box[1]) & (fy <= box[3]); W[m, :, 0] = (x + (X[m] - box[0]) * k) / S; W[m, :, 1] = 1 - (y + (Yp[m] - box[1]) * k) / S; klart = klart | m
            for i in np.nonzero(~klart)[0]:                                                       # enstaka trianglar precis utanför rutans kant hamnar i närmaste ruta
                ut_ = [max(b[0] - fx[i], fx[i] - b[2], b[1] - fy[i], fy[i] - b[3]) for b, *_ in RUTA[n + v]]; b, x, y, k = RUTA[n + v][int(np.argmin(ut_))]; assert min(ut_) < 30, (helt, l, fx[i], fy[i]); W[i, :, 0] = (x + (X[i].clip(b[0], b[2]) - b[0]) * k) / S; W[i, :, 1] = 1 - (y + (Yp[i].clip(b[1], b[3]) - b[1]) * k) / S
            ut[f"{n + v}{helt[len(n):]}|P{l}"], ut[f"{n + v}{helt[len(n):]}|U{l}"], ut[f"{n + v}{helt[len(n):]}|N{l}"] = P.astype("f4"), W.astype("f4"), d[f"N{l}"].astype("f2")
        ut[f"{n + v}{helt[len(n):]}|hank"] = d["hank"]
np.savez_compressed(Path(__file__).with_name("plagg.npz"), **ut); print(sorted({k.split("|")[0] for k in ut}), round(Path(__file__).with_name("plagg.npz").stat().st_size / 1e6, 2), "MB")
