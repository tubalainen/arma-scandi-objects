r"""Stadskärnehusens grafik.   python tools\nyahus\stad\tex.py   -> .tmp\nyahus\in\SO_Stad_Grafik_BCR.tif och stad\rutor.json. Ort, gata, namn och konditori är påhittade."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; UT = ROOT / ".tmp/nyahus/in"
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", s)
CREME, GRON, BLA, MORK, GULD, PAPP = (226, 218, 198), (38, 66, 50), (32, 56, 108), (40, 41, 42), (196, 154, 74), (220, 215, 201)
B, q = {}, np.random.default_rng(20); HAND = "segoepr" if Path("C:/Windows/Fonts/segoepr.ttf").exists() else "comic"


def ny(w, h, c=PAPP): im = Image.new("RGB", (w * 2, h * 2), c); return im, ImageDraw.Draw(im)
def in_(n, im): B[n] = im.resize((im.size[0] // 2, im.size[1] // 2), Image.LANCZOS)
def t(d, xy, s, f, st, c=MORK, ank="mm", mx=None):
    while mx and d.textlength(s, F(f, st)) > mx: st -= 1
    d.text(xy, s, font=F(f, st), fill=c, anchor=ank)


im, d = ny(1500, 210, GRON); d.rectangle((16, 16, 2983, 403), outline=GULD, width=7); t(d, (1500, 206), "Björkåsa Konditori", "georgiab", 230, CREME, mx=2500); in_("kond", im)
for n in ("12", "14"): im, d = ny(130, 100, BLA); d.rounded_rectangle((8, 8, 251, 191), 14, outline=CREME, width=6); t(d, (130, 100), n, "arialbd", 130, CREME); in_("nr" + n + "s", im)
im, d = ny(520, 110, BLA); d.rounded_rectangle((8, 8, 1031, 211), 14, outline=CREME, width=6); t(d, (520, 108), "Storgatan", "arialbd", 130, CREME); in_("gata", im)
im, d = ny(360, 540, (44, 48, 46)); t(d, (360, 100), "Dagens", HAND, 110, CREME); d.line((150, 180, 570, 176), fill=CREME, width=5)
for i, (a, b) in enumerate((("Räksmörgås", "65 kr"), ("Kaffe och bulle", "35 kr"), ("Prinsesstårta", "32 kr"), ("Ärtsoppa, tors", "60 kr"))): t(d, (60, 280 + i * 150), a, HAND, 62, CREME, "lm", 420); t(d, (670, 350 + i * 150), b, HAND, 62, GULD, "rm")
t(d, (360, 980), "Välkommen in!", HAND, 76, CREME, mx=620); in_("pratare", im)
im, d = ny(280, 330, PAPP); t(d, (280, 70), "ÖPPET", "georgiab", 90, GRON)
for i, (a, b) in enumerate((("Mån-fre", "8-18"), ("Lördag", "9-15"), ("Söndag", "11-15"))): t(d, (50, 210 + i * 110), a, "georgia", 64, ank="lm"); t(d, (510, 210 + i * 110), b, "georgia", 64, ank="rm")
t(d, (280, 580), "Beställ tårta i tid", "georgiai", 48, GRON, mx=500); in_("oppet", im)
im, d = ny(200, 300, (150, 148, 140)); d.rectangle((40, 40, 360, 380), fill=(196, 192, 180))
for i, s in enumerate(("Andersson", "Berglund", "Eklöf", "Fors, S och K", "Karlsson", "Östlund")): t(d, (58, 72 + i * 54), s, "arial", 38, ank="lm", mx=280); d.line((44, 98 + i * 54, 356, 98 + i * 54), fill=(150, 146, 136), width=2)
for i in range(12): x, y = 90 + i % 3 * 110, 420 + i // 3 * 44; d.rounded_rectangle((x - 34, y - 17, x + 34, y + 17), 6, fill=(92, 94, 94)); t(d, (x, y), "123456789*0#"[i], "arialbd", 28, CREME)
in_("porttel", im)
im, d = ny(900, 560, (46, 50, 47)); t(d, (900, 90), "Konditoriet bjuder", HAND, 110, GULD)
for i, (a, b) in enumerate((("Bryggkaffe med påtår", "18"), ("Te", "16"), ("Varm choklad", "25"), ("Kanelbulle", "17"), ("Kardemummabulle", "17"), ("Dammsugare", "15"), ("Prinsesstårta", "32"), ("Budapestbakelse", "32"), ("Ostfralla", "25"), ("Räksmörgås", "65"), ("Mazarin", "18"), ("Saft och bulle, barn", "22"))):
    x, y = 70 + i // 6 * 880, 240 + i % 6 * 125; t(d, (x, y), a, HAND, 60, CREME, "lm", 620); t(d, (x + 780, y), b, HAND, 60, CREME, "rm")
t(d, (900, 1050), "Semlor från januari till påsk", HAND, 60, GULD); in_("meny", im)
for i, (a, b) in enumerate((("Kanelbulle", "17:-"), ("Prinsesstårta", "32:-"), ("Dammsugare", "15:-"), ("Mazarin", "18:-"), ("Budapest", "32:-"), ("Ostfralla", "25:-"), ("Chokladboll", "15:-"), ("Limpa", "38:-"), ("Fralla", "6:-"))): im, d = ny(160, 90, PAPP); t(d, (160, 62), a, HAND, 48, mx=290); t(d, (160, 130), b, "georgiab", 56, GRON); in_(f"pris{i + 1}", im)


def vav(c, h, w): y, x = np.mgrid[0:h, 0:w]; return np.array(c, "f4") * (1 + .08 * np.sin(x * np.pi / 2) * np.sin(y * np.pi / 2) + G(q.normal(size=(h, w)), 3, mode="wrap") * .2 + G(q.normal(size=(h, w)), 40, mode="wrap") * 1.2)[..., None]


a = vav((206, 199, 180), 512, 1024); r = (np.arange(1024) // 64) % 2 == 0; a[:, r] = vav((52, 84, 64), 512, 1024)[:, r]; a *= np.linspace(1.05, .93, 512)[:, None, None]; B["markis"] = Image.fromarray(a.clip(0, 255).astype("uint8"))
y, x = np.mgrid[0:512, 0:512]; k = ((x // 32) % 2).astype("f4") + ((y // 32) % 2); a = vav((208, 200, 182), 512, 512); a = a * (1 - k[..., None] * np.array((.10, .30, .31))); B["t_rutig"] = Image.fromarray(a.clip(0, 255).astype("uint8"))                      # hemvävd rutig
a = vav((208, 200, 180), 512, 512); bl = [(64 + 128 * i + 64 * (j % 2), 64 + 128 * j) for i in range(4) for j in range(4)]                   # små rosor
for cx, cy in bl:
    cx, cy = cx + q.normal(0, 7), cy + q.normal(0, 7); v0 = q.uniform(0, 6.28)
    for v, l in ((v0, 40), (v0 + 2.3, 34), (v0 + 4.1, 37)): dx, dy = (x - cx + 256) % 512 - 256, (y - cy + 256) % 512 - 256; u, w = dx * np.cos(v) + dy * np.sin(v), -dx * np.sin(v) + dy * np.cos(v); a[((u - l * .75) / (l * .42)) ** 2 + (w / 7.5) ** 2 < 1] = (112, 128, 92)
    dx, dy = (x - cx + 256) % 512 - 256, (y - cy + 256) % 512 - 256; r = np.hypot(dx, dy); m = r < 19 + 2.5 * np.sin(np.arctan2(dy, dx) * 5 + v0); a[m] = (np.array((176, 92, 88)) * (.86 + .22 * np.sin(r * .75 + np.arctan2(dy, dx) * 2)[..., None]))[m]
B["t_ros"] = Image.fromarray(a.clip(0, 255).astype("uint8"))
a = vav((198, 190, 170), 512, 512); r = np.hypot((x % 128) - 64, (y % 128) - 64); a *= (1 + .07 * np.sin(r * .55) - .20 * ((r % 16) < 3) * (r < 62) - .22 * ((x % 128 < 3) | (y % 128 < 3)))[..., None]; a[(r > 40) & (r < 48)] *= (.72, .80, .92); B["t_overkast"] = Image.fromarray(a.clip(0, 255).astype("uint8"))     # virkat överkast i rutor
a = vav((214, 208, 192), 256, 512); yy, xx = np.mgrid[0:256, 0:512]; kant = np.minimum(np.minimum(xx, 511 - xx), np.minimum(yy, 255 - yy)); a[(kant < 40) & (((xx // 8 + yy // 8) % 2) == 0)] *= .72; a[(kant > 40) & (kant < 46)] *= .85; B["t_spets"] = Image.fromarray(a.clip(0, 255).astype("uint8"))
for n in ("t_rutig", "t_ros", "t_overkast"): B[n] = B[n].resize((384, 384), Image.LANCZOS)
y, x = np.mgrid[0:128, 0:256]                                                                                                              # bröd: ljus undersida, mörkare skorpa, snitt och mjöl
for n, c0, c1 in (("t_brod", (196, 146, 84), (150, 88, 38)), ("t_rag", (138, 92, 54), (92, 58, 34)), ("t_fralla", (222, 190, 138), (196, 146, 84))):
    k = np.sin(np.pi * y / 127)[..., None] ** 1.6; a = np.array(c0) * (1 - k) + np.array(c1) * k; br = G(q.normal(size=(128, 256)), 5); a *= (1 + br / br.std() * .06)[..., None]
    for i in range(5): m = np.exp(-(((x - 45 - i * 42 - (y - 64) * .35) / 5.5) ** 2)) * (abs(y - 64) < 34) * .42; a = a * (1 - m[..., None]) + np.array((206, 166, 112)) * m[..., None]
    mj = np.clip(G(q.normal(size=(128, 256)), 2) * 3 - (.0 if n == "t_rag" else .25), 0, .42 if n == "t_rag" else .24) * k[..., 0]; a = a * (1 - mj[..., None]) + 205 * mj[..., None]; B[n] = Image.fromarray(a.clip(0, 255).astype("uint8"))
y, x = np.mgrid[-1:1:256j, -1:1:256j]; r, v = np.hypot(x, y), np.arctan2(y, x); sp = np.sin(r * 21 - v); a = np.array((178, 116, 58)) * (1 + .20 * sp + .05 * G(q.normal(size=(256, 256)), 4) * 8)[..., None] * (1.10 - .30 * r)[..., None]; a[sp < -.72] *= (.62, .52, .42)
for i in range(95): cx, cy = q.normal(0, .38, 2); a[((x - cx) ** 2 + (y - cy) ** 2) < q.uniform(.012, .026) ** 2] = (226, 220, 206)                  # pärlsocker
B["t_bulle"] = Image.fromarray(a.clip(0, 255).astype("uint8"))
a = np.array((142, 172, 104)) * (1 + .5 * G(q.normal(size=(256, 256)), 22))[..., None]; mj = np.clip(1.0 - r * 1.25, 0, 1) * np.clip(.35 + G(q.normal(size=(256, 256)), 1.6) * 2.2, 0, .8); a = a * (1 - mj[..., None]) + np.array((228, 224, 212)) * mj[..., None]; B["t_marsipan"] = Image.fromarray(a.clip(0, 255).astype("uint8"))
for n, c in (("t_soffrod", (124, 62, 44)), ("t_soffgron", (74, 90, 66))): y, x = np.mgrid[0:256, 0:256]; a = vav(c, 256, 256) * (1 + .10 * np.sin(x * 2 * np.pi / 8))[..., None]; B[n] = Image.fromarray(a.clip(0, 255).astype("uint8"))      # manchester
for n, P_ in (("t_trasa_bla", ((58, 78, 108), (196, 190, 172), (104, 126, 148), (196, 190, 172), (46, 58, 78), (150, 144, 128))), ("t_trasa_rod", ((136, 52, 44), (196, 188, 168), (92, 104, 74), (182, 142, 70), (70, 66, 62), (196, 188, 168), (150, 84, 58)))):
    y, x = np.mgrid[0:256, 0:640]; a = np.zeros((256, 640, 3)); p = 0; i = 0
    while p < 640: w = int(q.integers(10, 44)); a[:, p:p + w] = np.array(P_[i % len(P_)]) * q.uniform(.9, 1.06); p += w; i += 1
    rad = q.uniform(.88, 1.08, (1, 128)).repeat(5, 1); a *= (rad * (1 + .10 * np.sin(x * 2 * np.pi / 5) + .05 * np.sin(y * 2 * np.pi / 7 + (x // 5 % 2) * np.pi)) * (1 + .5 * G(q.normal(size=(256, 640)), 9)))[..., None]; B[n] = Image.fromarray(a.clip(0, 255).astype("uint8"))
S = 2048; A = np.zeros((S, S, 3), "f4") + 120; R = {}; RADER = []; hh = 0
for n, im in sorted(B.items(), key=lambda k: -k[1].size[1]):
    w, h = im.size; rad = next((r for r in RADER if r[0] + w + 8 <= S), None)                                  # första hyllan med plats, höga bilder först
    if rad is None: rad = [0, hh, h]; RADER.append(rad); hh += h + 8
    x, y = rad[:2]; rad[0] += w + 8
    A[y:y + h, x:x + w] = np.asarray(im, "f4"); R[n] = [(x + 1.5) / S, 1 - (y + h - 1.5) / S, (x + w - 1.5) / S, 1 - (y + 1.5) / S]
assert hh <= S + 8, hh
def platta_(n, a, ro):
    Image.fromarray(np.dstack([a, np.full(a.shape[:2], ro * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / f"SO_Stad_{n}_BCR.tif"); Image.fromarray(a.clip(0, 255).astype("uint8")).save(ROOT / f".tmp/nyahus/a_{n}.jpg")


def brusa(a, s, k): a = G(a, (.8, .8, 0), mode="wrap"); b = G(q.normal(size=a.shape[:2]), s, mode="wrap"); return a * (1 + b / b.std() * k)[..., None]


N = 512; y, x = np.mgrid[0:N, 0:N]; w = lambda u, p: (u + p / 2) % p - p / 2                                                                 # sömlösa ytor: tapeter och golv
f = np.array((184, 176, 142.)); a = np.tile(f, (N, N, 1)); X, Y = w(x - (y // 128 % 2) * 64, 128), w(y - 64, 128); r = np.hypot(X, Y * .74); v = np.arctan2(Y * .74, X); m = ((r < 40 + 6 * np.cos(v * 6)) & (r > 31 + 6 * np.cos(v * 6))) | (r < 9 + 4 * np.cos(v * 4)) | ((abs(X) < 1.6) & (r > 44)); a[m] = f * (.86, .865, .82); platta_("TapetA", brusa(a, 60, .015), .82)
f = np.array((172, 180, 176.)); a = np.tile(f, (N, N, 1)); a[(x % 64) < 3] = f * .88; a[((x + 9) % 64) < 1.5] = f * .93; X, Y = w(x - 32 - ((y + 32) // 64 % 2) * 64, 128), w(y, 64); m = np.zeros((N, N), bool)
for dx, dy, vi in ((0, -8, 1.57), (-8, 2, .5), (8, 2, 2.64)): U, V = (X - dx) * np.cos(vi) + (Y - dy) * np.sin(vi), -(X - dx) * np.sin(vi) + (Y - dy) * np.cos(vi); m |= (U / 9) ** 2 + (V / 3.6) ** 2 < 1
a[m] = (118, 138, 142); a[np.hypot(X, Y - 11) < 3] = (170, 120, 104); platta_("TapetB", brusa(a, 60, .015), .82)
f = np.array((190, 184, 160.)); a = np.tile(f, (N, N, 1)); F4 = ((158, 98, 80), (104, 132, 146), (186, 152, 84), (112, 136, 100))
for i in range(4):
    for j in range(4): cx, cy = i * 128 + 64 * (j % 2) + 20, j * 128 + 40; X, Y = w(x - cx, N), w(y - cy, N); r, v = np.hypot(X, Y), np.arctan2(Y, X) + i; m = r < 12 + 5 * np.cos(v * 5); a[m] = F4[(i + j * 3) % 4]
platta_("TapetC", brusa(a, 60, .015), .82)
a = np.zeros((N, N, 3)); L_ = ((158, 124, 84), (150, 117, 78), (165, 131, 91), (154, 122, 83))                                                      # lackad furu, 4 brädor på 0,5 m
for i in range(4):
    s = slice(i * 128, i * 128 + 128); g = G(q.normal(size=(128, N)), (2.2, 70), mode="wrap"); a[s] = np.array(L_[i]) * (1 + g / g.std() * .07)[..., None]; Yb = np.arange(128)
    for k in range(2): cx, cy = q.integers(40, 470), q.integers(25, 100); d = np.hypot((w(x[s] - cx, N)) / 1.6, y[s] - i * 128 - cy); a[s] *= (1 - .32 * np.exp(-(d / 4) ** 2) + .03 * np.sin(d * .7) * np.exp(-d / 22))[..., None]
    a[i * 128:i * 128 + 2] *= .45; e = (i * 190 + 60) % N; a[s, e:e + 2] *= .5
platta_("GolvFuru", brusa(a, 45, .03), .46)
k = ((x // 256 + y // 256) % 2)[..., None]; a = np.array((176, 168, 146.)) * k + np.array((86, 104, 86.)) * (1 - k); g = G(q.normal(size=(N, N)), 1.6, mode="wrap"); a *= (1 + g / g.std() * .045)[..., None]; a[((x % 256) < 2) | ((y % 256) < 2)] *= .7; platta_("GolvSchack", brusa(a, 50, .03), .5)
p = G(q.normal(size=(S, S)), 24); A *= (.97 + .02 * p / p.std())[..., None]; gr = np.full((S, S), .62 * 255)
for n in ("t_brod", "t_rag", "t_fralla", "t_bulle", "t_ros"): gr[slice(*sorted(int(round(v * S)) for v in (1 - R[n][1], 1 - R[n][3]))), int(R[n][0] * S):int(R[n][2] * S)] = .93 * 255      # bröd och tyg är matta
Image.fromarray(np.dstack([A, gr]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Stad_Grafik_BCR.tif")
(HERE / "rutor.json").write_text(json.dumps(R, indent=0)); Image.fromarray(A.clip(0, 255).astype("uint8")).resize((1400, 1400)).save(ROOT / ".tmp/nyahus/a_stadgraf.jpg"); print(len(R), "rutor, fyllt till", hh)
# frostat glas till innerdörrarna: ljust, svagt molnigt, fint korn
z = np.random.default_rng(77); n = 512; m = sum(G(z.normal(size=(n, n)), s_, mode="wrap") / G(z.normal(size=(n, n)), s_, mode="wrap").std() * w_ for s_, w_ in ((60, 5), (22, 3), (1.1, 2.2)))
Image.fromarray(np.dstack([np.array((172, 179, 174.)) + m[..., None], np.full((n, n), .42 * 255)]).clip(0, 255).astype("uint8"), "RGBA").save(UT / "SO_Stad_Frost_BCR.tif")
