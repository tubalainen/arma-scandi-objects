"""Köksradions ytor till hembok-atlasen: front (högtalargaller, frekvensskala, programknappar), låda och ratt. 3000 pixlar per meter. Ger färg, höjd och matthet som bokryggarna."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
B, H_, PM = .260, .155, 3000
F = lambda n, s: ImageFont.truetype("C:/Windows/Fonts/" + n, int(s))                                                     # noqa: E731


def brus(h, w, g, r):
    q = gaussian_filter(r.normal(size=(h, w)), g, mode="wrap"); return q / q.std()


def rita(brus_=None):
    r = np.random.default_rng(77); ut = {}; w, h = round(B * PM), round(H_ * PM); X = 2; im = Image.new("RGB", (w * X, h * X), (104, 38, 35)); d = ImageDraw.Draw(im); mm = PM / 1000 * X; hd = np.zeros((h, w)); ma = np.full((h, w), .52)
    d.rounded_rectangle([9 * mm, 9 * mm, (260 - 9) * mm, (155 - 9) * mm], 8 * mm, fill=(158, 148, 124))                          # panel i varmt grått
    d.rounded_rectangle([14 * mm, 14 * mm, 150 * mm, 141 * mm], 5 * mm, fill=(66, 56, 46))                                     # gallrets botten
    d.rounded_rectangle([158 * mm, 16 * mm, 246 * mm, 58 * mm], 3 * mm, fill=(30, 31, 30))                                     # skalans glas
    f, fl, g = F("arialbd.ttf", 4.6 * mm), F("arial.ttf", 3.5 * mm), (196, 180, 132)
    for y, namn, tal in ((27, "FM", (88, 92, 96, 100, 104, 108)), (47, "MV", (530, 650, 800, 1100, 1600))):
        d.text((161 * mm, y * mm), namn, font=f, fill=(176, 84, 60), anchor="lm"); x0, x1 = 176, 241
        for i, t in enumerate(tal): x = x0 + (x1 - x0) * i / (len(tal) - 1); d.text((x * mm, y * mm), str(t), font=fl, fill=g, anchor="mm")
        yl = 33 if namn == "FM" else 41
        for i in range(31): x = x0 + (x1 - x0) * i / 30; d.line([x * mm, yl * mm, x * mm, (yl + (2.6 if i % 6 == 0 else 1.4) * (1 if namn == "FM" else -1)) * mm], fill=g, width=int(.45 * mm))
    d.line([205 * mm, 19 * mm, 205 * mm, 55 * mm], fill=(188, 58, 44), width=int(.9 * mm)); d.text((241 * mm, 52.5 * mm), "MHz", font=F("arial.ttf", 2.6 * mm), fill=g, anchor="rm")
    for i, t in enumerate(("P1", "P2", "P3", "P4")): x = 160 + i * 22; d.rounded_rectangle([x * mm, 65 * mm, (x + 19) * mm, 75 * mm], 1.6 * mm, fill=(198, 188, 162)); d.text(((x + 9.5) * mm, 70 * mm), t, font=f, fill=(58, 50, 44), anchor="mm")
    for cx, t in ((181, "VOLYM"), (224, "STATION")):
        for k in range(21): a = np.radians(135 + 270 * k / 20); d.line([(cx + 18.4 * np.cos(a)) * mm, (106 + 18.4 * np.sin(a)) * mm, (cx + 20 * np.cos(a)) * mm, (106 + 20 * np.sin(a)) * mm], fill=(70, 62, 52), width=int(.5 * mm))
        d.text((cx * mm, 135 * mm), t, font=F("arial.ttf", 3.6 * mm), fill=(66, 58, 50), anchor="mm")
    a = np.asarray(im.resize((w, h), Image.LANCZOS), float); yy, xx = np.mgrid[0:h, 0:w] / (PM / 1000)
    rr = lambda x0, y0, x1, y1: np.clip(np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)) * 3, 0, 1)                                 # noqa: E731
    gal = rr(14.5, 14.5, 149.5, 140.5); vav = .5 + .25 * np.sign(np.sin(xx * 2 * np.pi / 1.9)) * np.sign(np.sin(yy * 2 * np.pi / 1.9)) + .25 * np.sin(yy * 2 * np.pi / .95); tyg = np.array((134, 116, 84)) * (.62 + .50 * vav + .05 * brus(h, w, 1.2, r))[..., None]; a = a * (1 - gal[..., None]) + tyg * gal[..., None]; hd += gal * (vav * 1.1 - 2.2)
    for k in range(9): y = 24 + k * 13.4; q = np.clip(1 - np.abs(yy - y) / 1.9, 0, 1) ** .5 * gal; sk = np.clip(1 - np.abs(yy - y - 2.8) / 1.6, 0, 1) * gal; a = a * (1 - .5 * sk[..., None]); a = a * (1 - (q > .2)[..., None]) + np.array((168, 156, 128)) * (q > .2)[..., None]; hd += q * 7          # spjälor framför tyget
    gl = rr(158, 16, 246, 58); hd -= gl * 2; ma = np.where(gl > .5, .22, ma); ma = np.where(gal > .5, .88, ma); a += (gl * np.clip(1 - np.abs(xx - 176 - (yy - 16) * .5) / 15, 0, 1) * 13)[..., None]
    for i in range(4): hd += np.clip(rr(160 + i * 22, 65, 179 + i * 22, 75), 0, 1) * 4
    damm = np.clip((yy - 128) / 22, 0, 1) * .10 + np.clip(brus(h, w, 30, r), 0, 2) * .05; a = a * (1 - damm[..., None]) + np.array((112, 100, 84)) * damm[..., None]; a *= (1 + .025 * brus(h, w, 25, r) + .010 * brus(h, w, .8, r))[..., None]
    fett = sum(np.exp(-(((xx - c) / 13) ** 2 + ((yy - 106) / 13) ** 2)) for c in (181, 224)); ma += .10 * fett * brus(h, w, 6, r).clip(-1, 1); ut["radio_fram"] = (a, hd, ma.clip(.2, .95))
    w, h = 480, 330; a = np.zeros((h, w, 3)) + (104, 38, 35); hd = .10 * brus(h, w, 1.1, r); a *= (1 + .035 * brus(h, w, 40, r) + .02 * brus(h, w, .8, r))[..., None]; yy, xx = np.mgrid[0:h, 0:w]; k = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)); nt = np.clip(np.exp(-k / 5.) * (.9 + brus(h, w, 3, r)) - .35, 0, 1)
    rep = np.zeros((h, w)); i = Image.new("L", (w, h)); q = ImageDraw.Draw(i)
    for _ in range(16): x, y, v, l = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 3.1), r.uniform(8, 60); q.line([x, y, x + l * np.cos(v), y + l * np.sin(v)], fill=int(r.uniform(60, 170)), width=1)
    rep = gaussian_filter(np.asarray(i, float) / 255, .5); a = a * (1 - nt[..., None] * .75) + np.array((138, 112, 82)) * nt[..., None] * .75; a = a * (1 - rep[..., None] * .5) + np.array((150, 96, 84)) * rep[..., None] * .5; damm = np.clip(brus(h, w, 22, r) + .3, 0, 2) * .07; a = a * (1 - damm[..., None]) + np.array((126, 116, 102)) * damm[..., None]; hd -= rep * .8 + nt
    ut["radio_lada"] = (a, hd, .50 + .10 * nt + damm * 2)
    n = 128; yy, xx = (np.mgrid[0:n, 0:n] - n / 2 + .5) / (n / 2); R = np.hypot(xx, yy); a = np.zeros((n, n, 3)) + (190, 179, 152); a *= (1 + .03 * np.cos(R * 90) + .03 * brus(n, n, 8, r))[..., None]; s = np.clip(1 - np.abs(R - .80) / .05, 0, 1); a *= (1 - .35 * s)[..., None]; p = (np.abs(xx) < .055) & (yy < -.30) & (yy > -.92); a[p] = (74, 40, 36); a *= (1 - .18 * np.clip(R - .6, 0, 1))[..., None]; ut["radio_ratt"] = (a, -s * 1.5 - p, np.full((n, n), .46))
    w, h = 300, 44; yy, xx = np.mgrid[0:h, 0:w]; rf = .5 + .5 * np.cos(xx * 2 * np.pi / 7.5); a = (np.array((178, 166, 138)) * (.62 + .42 * rf)[..., None]) * (1 + .03 * brus(h, w, 5, r))[..., None]; ut["radio_raffla"] = (a, rf * 2.5, np.full((h, w), .55)); return ut
