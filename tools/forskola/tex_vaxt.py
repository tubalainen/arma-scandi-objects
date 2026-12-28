"""Växternas två kartor: Vaxt (blad och blommor med täckning) och Kruka (krukor, jord, mjölkkartong, lappar). Rutorna läggs i rutor.json.

    python tools\\forskola\\tex_vaxt.py"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent
UT, KA, RF = H.parents[1] / ".tmp/forskola/tex", H / "kalla", H / "rutor.json"
R = {k: v for k, v in json.loads(RF.read_text()).items() if not k.startswith(("vaxt_", "kruka_"))}
G, rnd = nd.gaussian_filter, np.random.default_rng(5)
N = 2048
F = lambda s, fet=True: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeprb.ttf" if fet else "segoepr.ttf"), s)


def las(n):
    a = np.asarray(Image.open(KA / f"vaxt_{n}.jpg").convert("RGB"), np.float32)
    return a


def mask(a, kram=False):
    """Skiljer föremålen från det vita: mättnad räcker, för skuggorna är grå. kram = de gräddvita bladkanterna ska med."""
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / (mx + 1)
    m = sat > .26
    if kram:
        m |= (sat > .05) & (a[..., 1] - a[..., 2] > 9) & (mx > 212)
    m |= mx < 70
    m = nd.binary_closing(nd.binary_opening(m, iterations=1), iterations=4)
    m = nd.binary_fill_holes(m)
    l, k = nd.label(m)
    st = nd.sum(m, l, range(1, k + 1))
    ut = []
    for i, s in enumerate(nd.find_objects(l)):
        if st[i] > 4000:
            ut.append((s, l[s] == i + 1))
    return ut


BCR, A = np.zeros((N, N, 3), np.float32), np.zeros((N, N), np.float32)
GILT = np.zeros((N, N), bool)


def lagg(namn, a, s, m, x, y, w, h, vrid=0, skaft=0., fast=False):
    """Skär ut, fyller färgen utanför masken och lägger i rutan. Bladets fäste sparas som (u, v)."""
    b, m = a[s].copy(), m.copy()
    if vrid:
        b = np.stack([nd.rotate(b[..., i], vrid, order=1, mode="nearest") for i in range(3)], 2)
        m = nd.rotate(m.astype(np.float32), vrid, order=1) > .5
        yy, xx = np.where(m)
        b, m = b[yy.min():yy.max() + 1, xx.min():xx.max() + 1], m[yy.min():yy.max() + 1, xx.min():xx.max() + 1]
    if skaft:                                                                   # bort med skaftet: rader nedifrån där masken är smal
        bredd = m.sum(1)
        i = len(bredd) - 1
        while i > 0 and bredd[i] < bredd.max() * skaft:
            i -= 1
        m[i + 1:] = False
        b, m = b[:i + 1], m[:i + 1]
        xx = np.where(m.any(0))[0]
        b, m = b[:, xx[0]:xx[-1] + 1], m[:, xx[0]:xx[-1] + 1]
    inre = nd.binary_erosion(m, iterations=3)
    j = nd.distance_transform_edt(~inre, return_distances=False, return_indices=True)
    b = b[j[0], j[1]]                                                           # kantpunkternas vita ljusring byts mot bladets färg
    p = 6
    q = (w - 2 * p, h - 2 * p)
    if not fast:
        k = min(q[0] / m.shape[1], q[1] / m.shape[0]); q = (round(m.shape[1] * k), round(m.shape[0] * k))
    bi = np.asarray(Image.fromarray(b.clip(0, 255).astype("uint8")).resize(q, Image.LANCZOS), np.float32)
    mi = np.asarray(Image.fromarray((m * 255).astype("uint8")).resize(q, Image.LANCZOS), np.float32) / 255
    X, Y = x + (w - q[0]) // 2, y + (h - q[1]) // 2
    BCR[Y:Y + q[1], X:X + q[0]], A[Y:Y + q[1], X:X + q[0]], GILT[Y:Y + q[1], X:X + q[0]] = bi, mi, True
    R["vaxt_" + namn] = [X / N, 1 - (Y + q[1]) / N, (X + q[0]) / N, 1 - Y / N]
    print(namn, m.shape, q)


vand = lambda s, m: (tuple(slice(N - q.stop, N - q.start) for q in s), m[::-1, ::-1])                # bladfästet nedåt
ordna = lambda L: sorted(L, key=lambda t: (round(t[0][0].start / 300), t[0][1].start))
a = las("pelargonblad"); L = ordna(mask(a)); print("pelargonblad", len(L))
for i, (k, v) in enumerate(((0, -8), (1, 0), (2, 25), (4, 5))):                 # skaftet rakt ned
    lagg(f"pel{i}", a, *L[k], i * 512, 0, 512, 512, -v if 0 else v, .22)
a = las("ampel"); L = ordna(mask(a, True)); L = sorted(L, key=lambda t: t[0][1].start); print("ampel", len(L))
for i, k in enumerate((0, 2, 4, 5)):
    lagg(f"amp{i}", a, *L[k], i * 160, 512, 160, 1024, fast=True)
a = las("violett"); L = ordna(mask(a)); print("violett", len(L), [(s[0].start, s[1].start) for s, _ in L])
lagg("vio0", a, *L[0], 640, 512, 384, 384, 0, .3), lagg("vio1", a, *L[1], 1024, 512, 384, 384, 0, .3)
lagg("sol", a[::-1, ::-1], *vand(*L[6]), 1408, 512, 384, 384), lagg("hjart", a, *L[7], 1792, 512, 256, 384)
lagg("viob0", a, *L[3], 640, 1216, 320, 320), lagg("viob1", a, *L[5], 960, 1216, 320, 320), lagg("krasse", a, *L[8], 1280, 1216, 440, 440)
a = las("pelargonblom"); L = ordna(mask(a)); print("blom", len(L))
for i, k in enumerate((0, 1, 3, 5)):
    lagg(("rod0", "rod1", "rosa0", "rosa1")[i], a, *L[k], 640 + 320 * i, 896, 320, 320)
lagg("knopp", a, *L[6], 1728, 1216, 160, 320), lagg("knopp1", a, *L[7], 1888, 1216, 160, 320)


def flat(namn, x, y, w, h, c, brus=.10):
    t = G(rnd.normal(0, 1, (h, w)), (2, 26)); t = t / t.std()
    BCR[y:y + h, x:x + w] = np.array(c, np.float32) * (1 + brus * t)[..., None]
    A[y:y + h, x:x + w], GILT[y:y + h, x:x + w] = 1, True
    R["vaxt_" + namn] = [(x + 8) / N, 1 - (y + h - 8) / N, (x + w - 8) / N, 1 - (y + 8) / N]


flat("stjalk", 0, 1700, 512, 96, (104, 132, 66)), flat("ljusstjalk", 512, 1700, 512, 96, (166, 186, 120)), flat("ved", 1024, 1700, 512, 96, (112, 96, 62)), flat("lila", 1536, 1700, 256, 96, (110, 84, 60))
j = nd.distance_transform_edt(~GILT, return_distances=False, return_indices=True)
BCR = BCR[j[0], j[1]]
lj = G(BCR.mean(2), 1.0); hojd = lj - G(lj, 14)
dx, dy = np.gradient(hojd * .10, axis=1), np.gradient(hojd * .10, axis=0)
Lg = np.sqrt(dx * dx + dy * dy + 1)
rough = .52 + .10 * np.clip((lj - G(lj, 30)) / 40, -1, 1)
spar = lambda n, *k: Image.fromarray(np.dstack([np.broadcast_to(np.asarray(q, np.float32), (len(k[0]), k[0].shape[1])) if np.ndim(q) < 3 else q for q in k]).clip(0, 255).astype("uint8")).save(UT / f"SO_Fsk_{n}.tif", compression=None)
spar("Vaxt_BCR", BCR, rough * 255)
spar("Vaxt_NTC", (-dx / Lg * .5 + .5) * 255, (dy / Lg * .5 + .5) * 255, 120., 255.)
Image.fromarray((np.dstack([A] * 3) * 255).clip(0, 255).astype("uint8")).save(UT / "SO_Fsk_Vaxt_A.tif", compression=None)
k = np.dstack([BCR * A[..., None] + np.array((200, 60, 200)) * (1 - A[..., None])]).clip(0, 255).astype("uint8")
Image.fromarray(k).resize((1200, 1200)).save(UT.parent / "vaxt/vaxtkarta.jpg")

# ------------------------------------------------------------------------------------------------ krukorna: varje band löper ett varv, 2048 x 256
K, KR = np.zeros((N, N, 3), np.float32), np.full((N, N), .8, np.float32)
src = np.asarray(Image.open(KA / "vaxt_krukor.jpg").convert("RGB"), np.float32)


def varv(b, n=150):
    """Korsblandar vänster och höger kant så att bandet sluter runt krukan."""
    w = np.linspace(0, 1, n, dtype=np.float32)[None, :, None]
    ut = b[:, :-n].copy()
    ut[:, :n] = b[:, -n:] * (1 - w) + b[:, :n] * w
    return ut


def band(namn, i, b, rough, h=256):
    b = np.asarray(Image.fromarray(b.clip(0, 255).astype("uint8")).resize((N, h), Image.LANCZOS), np.float32)
    K[i:i + h], KR[i:i + h] = b, rough
    R["kruka_" + namn] = [0, 1 - (i + h - 4) / N, 1, 1 - (i + 4) / N]


def jamn(b, s=130):
    """Bort med krukans ljusfall så att bandet blir jämnt runt om."""
    l = G(b.mean(2), (s, s), mode="nearest")
    return b * (l.mean() / l)[..., None]


def smuts(b, k=1.):
    """Kalkrand och fingrar: ojämnt, mest nedtill."""
    h, w = b.shape[:2]
    n = G(rnd.normal(0, 1, (h, w)), (9, 24), mode="wrap"); n /= n.std()
    f = np.clip(n * .5 + np.linspace(-1.0, 1.0, h)[:, None] ** 3 * .9 - .35, 0, 1) * .4 * k
    return b * (1 - f[..., None]) + np.array((196, 184, 166), np.float32) * f[..., None]


tk = varv(jamn(src[292:505, 110:1930]))
band("terra", 0, tk, .88), band("sol", 256, smuts(varv(jamn(src[520:1018, 60:1960]) * .93), .5), .42), band("prick", 512, smuts(varv(jamn(src[1034:1530, 90:1950])), .8), .85)
ter = np.asarray(Image.fromarray(tk.clip(0, 255).astype("uint8")).resize((N, 256)), np.float32)
g = G(rnd.normal(0, 1, (256, N)), 1.2); g /= g.std(); g2 = G(rnd.normal(0, 1, (256, N)), (30, 60), mode="wrap"); g2 /= g2.std()
pr = (G((rnd.random((256, N)) > .9985).astype(np.float32), 1.3) * 9).clip(0, 1)[..., None]
glas = lambda c: (np.array(c, np.float32) * (1 + g2 * .035 + g * .006)[..., None]) * (1 - pr * .45)
band("bla", 768, smuts(glas((70, 104, 128)), .5), .30), band("creme", 1024, smuts(glas((206, 194, 168)), .6), .34)
j_ = src[1545:2040, 20:2030]
band("jord", 1280, varv(j_), .95, 384)
# mjölkkartong: fyra sidor i rad, 4 x 256 bred, 320 hög; påhittat mejeri
W, HH = 1024, 320
im = Image.new("RGB", (W * 2, HH * 2), (226, 224, 214)); d = ImageDraw.Draw(im)
for s in range(4):                                                              # avklippt vid cirka halva höjden: allt viktigt ligger nedtill
    x = s * 512
    gr = (74, 124, 74) if s % 2 == 0 else (92, 142, 88)
    d.polygon([(x, 560), (x + 130, 528), (x + 260, 556), (x + 390, 522), (x + 512, 560), (x + 512, 640), (x, 640)], fill=gr)
    if s % 2 == 0:
        d.text((x + 256, 420), "MJÖLK", font=ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", 112), fill=(40, 84, 52), anchor="mm")
        d.text((x + 256, 500), "från Älgdalen", font=F(44), fill=(60, 62, 58), anchor="mm")
        d.text((x + 256, 602), "1 liter", font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 48), fill=(232, 230, 220), anchor="mm")
        d.rectangle((x, 60, x + 512, 200), fill=gr)
    else:
        for r in range(8):
            d.line((x + 70, 330 + r * 24, x + 70 + (372 if r % 3 else 250), 330 + r * 24), fill=(128, 130, 124), width=6)
kart = np.asarray(im.resize((W, HH), Image.LANCZOS), np.float32)
n = G(rnd.normal(0, 1, (HH, W)), 14); n /= n.std()
K[1664:1664 + HH, :W] = kart * (.95 + n * .015)[..., None] * (1 - .25 * np.clip((np.arange(HH) - 250) / 70, 0, 1) ** 2)[:, None, None]
KR[1664:1664 + HH, :W] = .5
R["kruka_kartong"] = [0, 1 - (1664 + HH) / N, W / N, 1 - 1664 / N]
# namnlappar, skrivna av barnen själva
NA = ("ALVA", "NILS", "TUVA", "OMAR", "LEILA", "HUGO", "KRASSE", "SIXTEN")
FAR = ((178, 52, 46), (44, 92, 150), (52, 122, 70), (190, 110, 30))
for i, t in enumerate(NA):
    w, h = 256, 96
    x, y = 1024 + i % 4 * 256, 1664 + i // 4 * 96
    im = Image.new("RGB", (w * 2, h * 2), (222, 214, 192)); dd = ImageDraw.Draw(im)
    fs, xx = (108 if len(t) < 6 else 84), 0
    tw = sum(dd.textlength(c, font=F(fs)) for c in t)
    xx = (w * 2 - tw) / 2
    for c in t:
        dd.text((xx, h + rnd.integers(-10, 11)), c, font=F(fs), fill=FAR[i % 4], anchor="lm"); xx += dd.textlength(c, font=F(fs))
    K[y:y + h, x:x + w] = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) * (1 + G(rnd.normal(0, 1, (h, w)), 3) * .12)[..., None]
    KR[y:y + h, x:x + w] = .85
    R[f"kruka_lapp{i}"] = [(x + 3) / N, 1 - (y + h - 3) / N, (x + w - 3) / N, 1 - (y + 3) / N]
K[1856:1984, 1024:2048] = np.array((206, 200, 184), np.float32) * (1 + .05 * G(rnd.normal(0, 1, (128, 1024)), 2) / .14)[..., None].clip(.8, 1.1)   # bomull
R["kruka_bomull"] = [1028 / N, 1 - 1980 / N, 2044 / N, 1 - 1860 / N]
K[1984:] = np.array((150, 116, 78), np.float32) * (1 + .06 * G(rnd.normal(0, 1, (64, N)), (1, 20)) / .05)[..., None].clip(.8, 1.2)               # träpinne
R["kruka_pinne"] = [0, 4 / N, 1, 60 / N]
lj = G(K.mean(2), .8); hojd = lj - G(lj, 10)
st = np.full((N, 1), .03, np.float32); st[1280:1664] = .16; st[256:512] = st[768:1280] = .012
dx, dy = np.gradient(hojd, axis=1) * st, np.gradient(hojd, axis=0) * st
Lg = np.sqrt(dx * dx + dy * dy + 1)
spar("Kruka_BCR", K, KR * 255), spar("Kruka_NMO", (-dx / Lg * .5 + .5) * 255, (dy / Lg * .5 + .5) * 255, 0., 255.)
Image.fromarray(K.clip(0, 255).astype("uint8")).resize((1200, 1200)).save(UT.parent / "vaxt/krukkarta.jpg")
RF.write_text(json.dumps(R, indent=0), encoding="utf-8")
