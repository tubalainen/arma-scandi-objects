r"""Moraklockans texturer: hela framsidan i ett plan (u 0-.5), sidorna (u .5-.75), slät färg (u .75-1) och urtavlan (övre högra hörnet).

    python tools\moraklocka\make_texturer.py        -> .tmp\moraklocka\in\Data\SO_Moraklocka_{Bla,Gra,Rod}_BCR.tif + kontroll.png

Kurbitsen är egna genererade bilder på magenta botten (kalla\mage.png, kalla\bas.png).
"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from form import BAS, CY, H, HR, HY, K, LUCKA_B, LUCKA_M, MAGE, R, RD, TH, TW, falt, hw, krona  # noqa: E402
HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / ".tmp/moraklocka/in/Data"
OUT.mkdir(parents=True, exist_ok=True)
S = 2                                                         # ritas i dubbel storlek
W2, H2 = TW * S, TH * S
rng = np.random.default_rng(1837)
px = lambda x, y: ((.25 * TW - x * K) * S, (H - y) * K * S)  # spegelvänt i x: +x är åt vänster sett framifrån
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)


def brus(sx, sy, amp):
    a = rng.normal(0, 1, (max(2, H2 // sy), max(2, W2 // sx)))
    a = np.asarray(Image.fromarray(a.astype("float32")).resize((W2, H2), Image.BICUBIC))
    return a / a.std() * amp


def nyckel(fil):
    """Magenta botten -> alfa; kanternas magentaton tas bort."""
    a = np.asarray(Image.open(HERE / "kalla" / fil).convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.clip((np.minimum(r, b) - g - 18) / 110, 0, 1)
    m = np.where((b > r * .72) | (m > .75), m, 0)
    al = 1 - m
    ut = np.stack([np.minimum(r, np.where(m > 0, g + 60, r)), g, np.minimum(b, np.where(m > 0, g + 20, b)), al * 255], -1)
    im = Image.fromarray(ut.clip(0, 255).astype("uint8"), "RGBA")
    return im.crop(Image.fromarray(((al > .5) * 255).astype("uint8")).getbbox())


KUR = {n: nyckel(n + ".png") for n in ("mage", "bas")}


def ton(im, f):
    a = np.asarray(im).astype(float)
    a[..., :3] = f(a[..., :3])
    return Image.fromarray(a.clip(0, 255).astype("uint8"), "RGBA")


def grisaille(a):                                             # gråvit klocka: samma målning i blågrått och matt guld
    l = a @ [.3, .59, .11]
    v = np.clip((a[..., 0] - a[..., 2]) / 110, 0, 1)[..., None]
    k = l[..., None] / 255
    return (1 - v) * (np.array([70, 88, 100]) + k * 130) + v * (np.array([92, 74, 40]) + k * np.array([110, 100, 80]))


VAR = {   # färg, fält, list, linje, mörk rand, ljus rand, kurbits
    "Bla": ((90, 109, 115), (68, 86, 93), (40, 56, 64), (201, 184, 140), (112, 44, 34), (205, 194, 164), lambda a: a),
    "Gra": ((184, 180, 167), (170, 167, 156), (108, 116, 120), (150, 122, 66), (98, 110, 118), (206, 200, 184), grisaille),
    "Rod": ((108, 38, 29), (88, 29, 23), (44, 24, 20), (196, 158, 82), (36, 52, 50), (204, 186, 142), lambda a: a * [.96, 1.0, .96] + 6)}


def urtavla():
    n = 512 * S
    im = Image.new("RGB", (n, n), (214, 205, 180))
    d, c, r = ImageDraw.Draw(im), n / 2, n * .234 * 2 * .5 * .985     # RD = .234 av texturens bredd = .468 av rutan
    r = n * .468
    p = lambda q, t: (c + r * q * math.sin(t), c - r * q * math.cos(t))
    sv = (34, 30, 28)
    for q in (.965, .885):
        d.ellipse([c - r * q, c - r * q, c + r * q, c + r * q], outline=sv, width=3 * S // 2)
    for i in range(60):
        t = i * math.pi / 30
        d.line([p(.885, t), p(.965, t)], fill=sv, width=(5 if i % 5 == 0 else 2) * S // 2 + 1)
    f = F("timesbd.ttf", round(r * .235))
    for i, s in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        w = Image.new("L", (round(r * .62), round(r * .30)), 0)
        ImageDraw.Draw(w).text((w.width / 2, w.height / 2), s, font=f, fill=255, anchor="mm")
        w = w.resize((round(w.width * .80), w.height), Image.LANCZOS).rotate(-30 * i, expand=True, resample=Image.BICUBIC)
        x, y = p(.735, i * math.pi / 6)
        im.paste(sv, (round(x - w.width / 2), round(y - w.height / 2)), w)
    f = F("ITCEDSCR.TTF", round(r * .20))
    d.text((c, c + r * .30), "Mora", font=f, fill=sv, anchor="mm")
    for x in (-1, 1):                                        # uppdragshål
        d.ellipse([c + x * r * .30 - r * .035, c + r * .10 - r * .035, c + x * r * .30 + r * .035, c + r * .10 + r * .035], fill=(24, 20, 18), outline=(120, 90, 40), width=S * 2)
    a = np.asarray(im).astype(float)
    yy, xx = np.mgrid[0:n, 0:n]
    q = np.hypot(xx - c, yy - c) / r
    fl = brus(90, 90, 1)[:n, :n]
    a *= (1 - .16 * np.clip(q - .55, 0, 1) / .45 - .035 * np.clip(fl, 0, 2))[..., None]
    a *= [1, .985, .95]
    return a


def polygon(P, L, d=0):
    y0, y1 = L[0] + d, L[1] - d
    Y = np.linspace(y0, y1, 90)
    Q = [(max(.004, falt(P, L, y) - d), y) for y in Y]
    return [px(x, y) for x, y in Q] + [px(-x, y) for x, y in Q[::-1]]


def klocka(namn):
    farg, fa, li, lj, ma, ljus, kf = VAR[namn]
    im = Image.new("RGB", (W2, H2), farg)
    d = ImageDraw.Draw(im)
    lin = lambda P, c, w: d.line(P + P[:2], fill=c, width=round(w * K * S), joint="curve")
    rekt = lambda y0, y1, c, w=.249: d.rectangle([*px(w, y1), *px(-w, y0)], fill=c)
    for P, L in ((BAS, LUCKA_B), (MAGE, LUCKA_M)):
        Y = np.linspace(P[0][0], P[-1][0], 90)              # tunn linje längs kanten
        for s in (-1, 1):
            d.line([px(s * (hw(P, y) - .016), y) for y in Y], fill=lj, width=round(.0035 * K * S), joint="curve")
        d.polygon(polygon(P, L), fill=li)
        d.polygon(polygon(P, L, .009), fill=fa)
        lin(polygon(P, L, .015), lj, .0025)
    for y0, y1, n in ((.6045, .636, 26), (1.5165, 1.549, 22)):    # målade tandlister
        rekt(y0, y1, li)
        for i in range(n):
            x = -.20 + .40 * (i + .5) / n
            d.rectangle([*px(x + .0052, y1 - .004), *px(x - .0052, y0 + .004)], fill=(ljus, ma)[i % 2])
    for y0, y1 in ((.5855, .604), (.6365, .6545), (1.4955, 1.516), (1.5495, 1.575)):
        rekt(y0, y1, li if y0 > .6 else farg)
        d.line([px(-.2, (y0 + y1) / 2), px(.2, (y0 + y1) / 2)], fill=lj, width=round(.003 * K * S))
    rekt(0, .0595, tuple(int(c * .72) for c in farg))
    # huvudets ram
    cx, cy = px(0, CY)
    ring = lambda r, c: d.ellipse([cx - r * K * S, cy - r * K * S, cx + r * K * S, cy + r * K * S], fill=c)
    ring(R + .004, farg), ring(.199, li), ring(.196, farg), ring(.176, li)
    for i in range(48):
        t = math.pi * i / 24
        q = [(cx + r * K * S * math.sin(t + s), cy - r * K * S * math.cos(t + s)) for r, s in ((.1735, -.045), (.1735, .045), (.1625, .036), (.1625, -.036))]
        d.polygon(q, fill=(ljus, ma)[i % 2])
    ring(.1600, lj), ring(.1575, li)
    for t in (45, 135, 225, 315):                            # fyra små blad på ramen
        for s in (-1, 0, 1):
            a = math.radians(t + s * 9)
            x, y = cx + .186 * K * S * math.sin(a), cy - .186 * K * S * math.cos(a)
            e = Image.new("L", (round(.020 * K * S), round(.0085 * K * S)), 0)
            ImageDraw.Draw(e).ellipse([0, 0, e.width - 1, e.height - 1], fill=255)
            e = e.rotate(-(t + s * 9) + s * 35, expand=True, resample=Image.BICUBIC)
            im.paste(ma if s == 0 else ljus, (round(x - e.width / 2), round(y - e.height / 2)), e)
    # krönet: solfjäder
    P = krona(120)
    d.polygon([px(*p) for p in P], fill=li)
    for i in range(5):
        a0, a1 = math.pi * (i + .14) / 5, math.pi * (i + .86) / 5
        for k0, k1, c in ((.30, .93, farg), (.40, .82, ljus), (.46, .72, ma)):
            q = [(k1 * .108 * math.cos(t) * (.84 + .16 * abs(math.sin(5 * t)) ** .7), 1.935 + k1 * .172 * math.sin(t) * (.84 + .16 * abs(math.sin(5 * t)) ** .7))
                 for t in np.linspace(a0 + (1 - k1) * .25, a1 - (1 - k1) * .25, 20)]
            d.polygon([px(*p) for p in q] + [px(k0 * .108 * math.cos((a0 + a1) / 2), 1.935 + k0 * .172 * math.sin((a0 + a1) / 2))], fill=c)
    # kurbits
    def satt(bild, x0, x1, y0, y1):
        a, b = px(x1, y1), px(x0, y0)
        q = ton(bild, kf).resize((round(b[0] - a[0]), round(b[1] - a[1])), Image.LANCZOS)
        im.paste(q, (round(a[0]), round(a[1])), q)
    satt(KUR["bas"], -.118, .118, .142, .508)
    satt(KUR["mage"], -.124, .124, .728, 1.352)
    x, y = px(0, 1.449)
    d.text((x, y), "1837", font=F("ITCEDSCR.TTF", round(.046 * K * S)), fill=lj, anchor="mm")
    # ------------------------------------------------ slitage
    a = np.asarray(im).astype(float)
    adr = brus(5, 260, 1) * .6 + brus(24, 500, 1) * .4
    a *= (1 + adr * .030 + brus(3, 3, .012) + brus(160, 200, .022))[..., None]
    yy, xx = np.mgrid[0:H2, 0:W2]
    ym, xm = H - yy / (K * S), abs(.25 * TW * S - xx) / (K * S)
    kant = np.full((H2, W2), .2, "float32")                   # avstånd till närmaste kant som nöts
    Yr = H - np.arange(H2) / (K * S)
    for P in (BAS, MAGE):
        for j in np.where((Yr > P[0][0]) & (Yr < P[-1][0]))[0]:
            kant[j] = np.where(xx[j] < TW * S // 2, np.abs(hw(P, Yr[j]) - xm[j]), .2)
    kant = np.where(xx < TW * S // 2, np.minimum(kant, np.abs(np.hypot(xm, ym - CY) - R)), kant)
    sid = (xx > .505 * W2) & (xx < .745 * W2) & (ym < 1.56)
    kant = np.where(sid, np.minimum(np.abs(xx / W2 - .51), np.abs(xx / W2 - .735)) * TW / K, kant)
    for y in (.0, .0595, .6045, .636, 1.5165, 1.549):
        kant = np.where(xx < .75 * W2, np.minimum(kant, np.abs(ym - y) + .002), kant)
    flis = brus(14, 26, 1) * .6 + brus(5, 9, 1) * .5
    m = np.clip((flis - 1.05 - np.clip(kant, 0, .05) * 42) * 2.2 + .25, 0, 1)
    m = np.maximum(m, np.clip((flis - 2.15 - (ym > .25) * .45) * 3, 0, 1) * (xx < .75 * W2))
    m = np.maximum(m, np.clip((brus(34, 22, 1) * .8 + brus(8, 8, 1) * .3 - 1.05 - ym * 12) * 2, 0, 1) * (xx < .75 * W2))
    tra = np.array([116, 88, 60]) * (1 + adr * .09)[..., None]
    a = a * (1 - m[..., None]) + tra * m[..., None]
    skugga = 1 - .20 * np.exp(-ym / .05) - .08 * np.exp(-np.clip(kant - .002, 0, 1) / .006)
    a *= np.where(xx < .75 * W2, skugga, 1)[..., None]
    a = np.asarray(Image.fromarray(a.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.6))).astype(float)
    a[:512 * S, 512 * S:] = urtavla()
    glans = np.where(m > .4, 205, 128) + brus(30, 60, 9)      # matt linoljefärg, rått trä mattare
    glans[:512 * S, 512 * S:] = 92
    ut = Image.fromarray(np.dstack([a, glans]).clip(0, 255).astype("uint8"), "RGBA").resize((TW, TH), Image.LANCZOS)
    ut.save(OUT / f"SO_Moraklocka_{namn}_BCR.tif", compression=None)
    return ut.convert("RGB")


B = [klocka(n) for n in VAR]
k = Image.new("RGB", (TW * 3, TH))
for i, b in enumerate(B):
    k.paste(b, (i * TW, 0))
k.save(HERE.parents[1] / ".tmp/moraklocka/kontroll.png")
print("TEXTURER OK")
