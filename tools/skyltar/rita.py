r"""Ritar skyltseriens gemensamma textur. Egna ritningar med de officiella svenska vägmärkena som förlaga.
    python tools\skyltar\rita.py <utmapp>        SO_Vagskylt_BCR.tif (A = strävhet), SO_Vagskylt_NMO.tif, ren.png och ark.png för granskning
Ritningens enhet är 500 = märkets bredd, y nedåt."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely import affinity as af
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union as uni
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import serie as D  # noqa: E402
GUL, ROD, BLA, VIT, SVART = (238, 189, 34), (176, 30, 32), (22, 80, 142), (226, 225, 218), (24, 24, 25)
SS = 3                                                                      # överritning
cirk = lambda x, y, r, ry=None: af.scale(Point(x, y).buffer(1, 48), r, ry or r, origin=(x, y))
linje = lambda P, b, cap=2: LineString(P).buffer(b / 2, cap_style=cap, join_style=1)      # cap 1 rund, 2 rak


def mjuk(P, n=10):
    """Mjuk kurva genom punkterna."""
    Q, ut = [P[0], *P, P[-1]], []
    for i in range(1, len(Q) - 2):
        for k in range(n):
            t = k / n
            ut.append(tuple(.5 * (2 * Q[i][c] + (Q[i + 1][c] - Q[i - 1][c]) * t + (2 * Q[i - 1][c] - 5 * Q[i][c] + 4 * Q[i + 1][c] - Q[i + 2][c]) * t * t + (3 * Q[i][c] - Q[i - 1][c] - 3 * Q[i + 1][c] + Q[i + 2][c]) * t ** 3) for c in (0, 1)))
    return ut + [P[-1]]


def figur(P, r=2.2):
    """Kontur med lätt rundade hörn."""
    return Polygon(P).buffer(0).buffer(-r).buffer(2 * r).buffer(-r)


# ------------------------------------------------------------------ siffror, höjd 233
def ring(x, y, ry, ri):
    return cirk(x, y, ry).difference(cirk(x, y, ri))


def kil(x, y, a0, a1, r=200):
    """Cirkelsektor, grader medurs från höger (y nedåt)."""
    return Polygon([(x, y)] + [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)])


SEXA = uni([ring(72, 161, 72, 33), Polygon([(76, 0), (126, 0), (78, 92), (60, 100), (38, 161), (0, 161), (6, 130)]).difference(cirk(72, 161, 33))])
SIFFRA = {
    "0": (cirk(81.5, 116.5, 81.5, 116.5).difference(cirk(81.5, 116.5, 43, 78)), 163),
    "1": (Polygon([(30, 0), (62, 0), (62, 233), (20, 233), (20, 54), (0, 62), (0, 22)]), 62),
    "2": (uni([ring(66, 66, 66, 28).difference(kil(66, 66, 38, 190)), Polygon([(118, 107), (54, 195), (134, 195), (134, 233), (0, 233), (0, 200), (88, 83)])]), 134),
    "3": (uni([ring(66, 66, 66, 28).difference(kil(66, 66, 90, 192)), ring(67, 166, 67, 28).difference(kil(67, 166, 168, 270)), box(50, 94, 72, 138)]).difference(uni([cirk(66, 66, 28), cirk(67, 166, 28)])), 134),
    "4": (uni([Polygon([(70, 0), (114, 0), (46, 138), (0, 138)]), box(0, 138, 156, 177), Polygon([(90, 92), (130, 72), (130, 233), (90, 233)])]), 156),
    "5": (uni([ring(68, 161, 72, 34).difference(kil(68, 161, 158, 222)), box(12, 0, 126, 38), Polygon([(12, 0), (50, 0), (47, 104), (42, 138), (6, 112)])]).difference(cirk(68, 161, 34)), 140),
    "6": (SEXA, 144),
    "7": (Polygon([(0, 0), (127, 0), (50, 233), (8, 233), (73, 38), (0, 38)]), 127),
    "8": (uni([ring(73, 61, 61, 25), ring(73, 161, 72, 34)]), 146),
    "9": (af.rotate(SEXA, 180, origin=(72, 116.5)), 144),
}


def tal(s):
    """Siffrorna utlagda och centrerade. Tre siffror med nolla på slutet har lägre höjd, som i verkligheten, aldrig hopklämda."""
    k = {"100": .77, "120": .77, "110": .94}.get(s, .97)
    mell = {"30": [32], "40": [20], "50": [17], "60": [28], "70": [15], "80": [28], "90": [22], "100": [22, 17], "110": [32, 20], "120": [28, 22]}[s]
    x, ut = 0, []
    for i, c in enumerate(s):
        g, b = SIFFRA[c]
        ut.append(af.translate(g, x, 0))
        x += b + (mell + [0])[i]
    g = uni(ut)
    a, t, b, n = g.bounds
    g = af.scale(af.translate(g, 250 - (a + b) / 2, 250 - 116.5), k, k, origin=(250, 250))
    return g


# ------------------------------------------------------------------ symboler
GAENDE = uni([cirk(243, 99, 18.5, 22.5), figur([(228, 108), (229, 118), (243, 124), (243, 129), (222, 143), (217, 157), (215, 183), (184, 205), (177, 212), (178, 220), (186, 224), (194, 221), (198, 215),
             (231, 193), (234, 226), (155, 351), (134, 349), (131, 354), (168, 376), (252, 267), (279, 316), (324, 357), (322, 361), (312, 364), (306, 375), (309, 378), (327, 374), (353, 347), (306, 291),
             (284, 242), (283, 222), (279, 176), (291, 194), (295, 236), (301, 241), (309, 238), (312, 222), (308, 172), (295, 147), (286, 141), (262, 133), (258, 124), (261, 108)])])
RANDER = [Polygon(p) for p in ([(74, 355), (120, 355), (99, 404), (46, 404)], [(183, 355), (222, 355), (219, 404), (165, 404)], [(278, 355), (317, 355), (335, 404), (281, 404)], [(380, 355), (426, 355), (454, 404), (401, 404)])]
OVERGANG = uni([GAENDE, uni(RANDER).difference(GAENDE.buffer(5))])
VUXEN = uni([figur([(213, 90), (244, 90), (244, 106), (245, 125), (270, 141), (277, 160), (284, 212), (294, 262), (294, 290), (285, 288), (284, 276), (267, 236), (257, 200),
              (258, 279), (250, 285), (251, 330), (243, 390), (251, 391), (253, 399), (236, 420), (226, 424), (220, 417), (226, 395), (222, 355), (217, 288), (211, 288), (206, 370), (202, 438), (197, 447), (185, 447), (169, 421), (170, 411), (182, 409),
              (180, 360), (174, 282), (169, 279), (175, 230), (176, 196), (152, 272), (149, 291), (141, 297), (134, 291), (135, 274), (150, 205), (167, 150), (180, 137), (212, 124), (213, 106)]), cirk(233, 72, 25.5, 32)])
BARN = uni([cirk(336, 267, 20, 23), figur([(322, 284), (325, 294), (316, 297), (296, 290), (286, 289), (288, 299), (305, 317), (300, 345), (286, 380), (301, 387), (306, 429), (298, 433), (298, 440), (311, 447), (318, 440), (322, 389), (330, 389), (342, 425), (343, 437),
             (350, 438), (355, 430), (350, 386), (355, 380), (354, 346), (365, 377), (372, 381), (376, 375), (358, 318), (348, 299), (346, 284)])])
CYKEL = uni([ring(127, 285, 70, 58), ring(371, 284, 70, 58), linje([(195, 158), (170, 222), (151, 266)], 9), linje(mjuk([(152, 264), (145, 278), (136, 284), (124, 286)]), 9, 1), linje([(182, 190), (318, 190)], 9), linje([(176, 212), (256, 282)], 9),
             linje([(324, 168), (276, 278)], 9), linje([(314, 184), (371, 285)], 9), linje([(286, 293), (371, 287)], 8), cirk(269, 293, 21), cirk(371, 286, 8), linje([(257, 253), (281, 333)], 7), linje([(248, 254), (268, 254)], 8), linje([(270, 333), (291, 333)], 8),
             linje(mjuk([(194, 166), (190, 152), (196, 140), (210, 136), (233, 142)]), 9), figur([(290, 150), (350, 150), (348, 160), (326, 171), (304, 163), (290, 156)], 1.5)])
GRIND = uni([box(151, 303, 349, 323), box(151, 401, 349, 420)] + [Polygon([(x - 10, 293), (x, 281), (x + 10, 293), (x + 10, 435), (x - 10, 435)]) for x in (170, 210, 250, 290, 330)])
LOK = uni([cirk(246, 207, 30), cirk(273, 221, 19.5), cirk(247, 245, 25), cirk(222, 262, 20), cirk(200, 270, 17), cirk(181, 281, 12), cirk(169, 291, 9), cirk(163, 299, 6), Polygon([(151, 300), (170, 300), (170, 342), (152, 342)]), box(140, 340, 332, 395),
            box(201, 321, 238, 342), cirk(219.5, 322, 12, 9), box(268, 327, 288, 342), cirk(278, 328, 10, 9), box(315, 301, 325, 342), box(315, 300, 343, 309), box(325, 378, 361, 395), box(355, 344, 362, 380), box(350, 340, 368, 346),
            box(130, 384, 141, 391), box(127, 377, 131, 396), box(361, 384, 371, 391), box(370, 377, 374, 396), box(127, 428, 374, 431.5)] + [cirk(x, 412, 18) for x in (186, 229, 271, 313)])
LOK = af.translate(LOK, 0, 0)


def stopp_text():
    b = 20.5
    s = linje(mjuk([(620, 211), (611, 197), (597, 193.5), (580, 199), (571.5, 219), (577, 235), (598, 246), (619, 257), (628.5, 277), (619, 299), (598, 307.5), (578, 300), (566, 281)]), b)
    o = Polygon(box(755, 183, 841, 318).buffer(-43 + .01).buffer(43, 32).exterior).difference(box(755, 183, 841, 318).buffer(-43 + .01).buffer(22.5, 32))
    p = uni([box(876, 183, 896, 318), box(886, 183, 919, 257), cirk(919, 220, 37)]).difference(uni([box(896, 203.5, 919, 236.5), cirk(919, 220, 16.5)]))
    return af.translate(uni([s, box(653, 183, 740, 203.5), box(686, 183, 707, 318), o, p]), -505, 0)


# ------------------------------------------------------------------ märkena: [(form, färg)] i ordning
def tri(ned=False):
    """Yttre och inre triangel, sida 500 och höjd 443 med rundade hörn. y 57..500."""
    inre = Polygon([(250, 110), (52, 454), (448, 454)])
    yttre = Polygon([(250, 97), (41, 460), (459, 460)]).buffer(40, 32)
    return [af.rotate(g, 180, origin=(250, 278.5)) if ned else g for g in (yttre, inre)]


def marke(n):
    form = D.SERIE[n][0]
    if form in ("triangel", "triangel_ner"):
        y, i = tri(form == "triangel_ner")
        L = [(y, ROD), (i, GUL)]
        if n == "Varning_Overgangsstalle":
            g = af.scale(OVERGANG, .72, .72, origin=(250, 404))
            L.append((af.translate(g, 0, 22), SVART))
        elif n != "Vajningsplikt":
            L.append((GRIND if n == "Jarnvag_Bommar" else LOK, SVART))
        return L
    if form == "atta":
        a = 250 * math.tan(math.pi / 8)
        o = Polygon([(250 + sx * x, 250 + sy * y) for sx, sy, x, y in ((1, -1, a, 250), (1, -1, 250, a), (1, 1, 250, a), (1, 1, a, 250), (-1, 1, a, 250), (-1, 1, 250, a), (-1, -1, 250, a), (-1, -1, a, 250))])
        return [(o.buffer(-6).buffer(6), VIT), (o.buffer(-23, join_style=2), ROD), (stopp_text(), VIT)]
    if form == "fyrkant":
        y = box(0, 0, 500, 500).buffer(-22).buffer(22, 24)
        return [(y, VIT), (box(13, 13, 487, 487).buffer(-16).buffer(16, 24), BLA), (Polygon([(250, 15), (14, 422), (486, 422)]), VIT), (OVERGANG, SVART)]
    y = cirk(250, 250, 250)
    if n.startswith("Hastighet"):
        return [(y, ROD), (cirk(250, 250, 191.5), GUL), (tal(n.split("_")[1]), SVART)]
    L = [(y, VIT), (cirk(250, 250, 237), BLA)]
    if n == "Cykelbana":
        return L + [(CYKEL, VIT)]
    if n == "Gangbana":
        return L + [(af.translate(uni([VUXEN, BARN]), -5, 5), VIT)]
    g = af.scale(uni([VUXEN, BARN]), .46, .46, origin=(255, 244))
    return L + [(af.translate(g, 0, -87), VIT), (af.translate(af.scale(CYKEL, .55, .55, origin=(249, 245)), 1, 116), VIT)]


def rita(lager, sida, k):
    """Rastrerar märket i en ruta. k = pixlar per enhet, MARG runt om."""
    n = sida * SS
    b = Image.new("RGB", (n, n), lager[0][1])                               # kantfärgen fyller rutan: inget annat blöder in på håll
    d = ImageDraw.Draw(b)
    q = lambda P: [((x * k + D.MARG) * SS, (y * k + D.MARG) * SS) for x, y in P]
    for g, f in lager:
        under = b.copy()
        for p in getattr(g, "geoms", [g]):
            m = Image.new("1", (n, n))
            e = ImageDraw.Draw(m)
            e.polygon(q(p.exterior.coords), fill=1)
            for h in p.interiors:
                e.polygon(q(h.coords), fill=0)
            b.paste(f, mask=m.convert("L"))
    return b.resize((sida, sida), Image.LANCZOS)


# ------------------------------------------------------------------ ytan
def brus(h, w, skala, fro, okt=4):
    r, ut, v = np.random.default_rng(fro), np.zeros((h, w), np.float32), 0
    for o in range(okt):
        sy, sx = skala if isinstance(skala, tuple) else (skala, skala)
        a, b = max(2, int(h / sy * 2 ** o) + 2), max(2, int(w / sx * 2 ** o) + 2)
        g = Image.fromarray(r.random((a, b), np.float32)).resize((w, h), Image.BICUBIC)
        ut += np.asarray(g) * .5 ** o
        v += .5 ** o
    return ut / v


steg = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def bruk(rgb, fro, kant, grad=1.):
    """Några år vid vägen: blekt reflexfolie, regnränder, damm nedtill, stänk och enstaka repor. kant = avstånd till märkets kant (0..1)."""
    h, w, _ = rgb.shape
    x = rgb.astype(np.float32) / 255
    r = np.random.default_rng(fro)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = x * .965 + np.float32([.60, .58, .52]) * .035                                  # blekt av sol
    flack = brus(h, w, w / 2.6, fro)
    x *= (1 + .13 * (flack - .5))[..., None]
    smuts = np.float32([.36, .32, .25])
    a = grad * (.05 + .17 * steg(yy, .45, 1.) * steg(brus(h, w, w / 5, fro + 1), .30, .72))           # damm från vägen nedtill
    a += grad * .17 * steg(brus(h, w, (h / 1.4, w / 34), fro + 2, 3), .55, .80) * steg(brus(h, w, w / 3, fro + 3), .35, .65)      # regnränder
    a += grad * .30 * (1 - steg(kant, .0, .055)) * steg(brus(h, w, w / 9, fro + 4), .38, .70)           # smuts längs kanten
    a += grad * .30 * steg(brus(h, w, w / 90, fro + 5, 2), .74, .84) * steg(yy, .35, 1.)                  # stänk
    a = np.clip(a, 0, .6)[..., None]
    x = x * (1 - a) + smuts * a
    rep = Image.new("L", (w, h))
    d = ImageDraw.Draw(rep)
    for _ in range(int(7 * grad)):
        px, py, v, l = r.uniform(0, w), r.uniform(0, h), r.uniform(-.7, .7), r.uniform(.03, .11) * w
        d.line([(px, py), (px + math.cos(v) * l, py + math.sin(v) * l)], fill=int(r.uniform(60, 130)), width=1)
    m = np.asarray(rep, np.float32)[..., None] / 255
    x = x * (1 - m) + np.float32([.62, .61, .58]) * m
    strav = np.clip(.40 + a[..., 0] * .9 + .10 * (flack - .5), .3, .95)
    return np.clip(x, 0, 1), strav


def stal(h, w, fro, ljus=.57, ran=.03):
    """Varmförzinkat stål: fläckig grå yta med svaga kristaller och vittring."""
    a, b, c = brus(h, w, 40, fro), brus(h, w, 9, fro + 1, 2), brus(h, w, (h * 2, 14), fro + 2, 2)
    v = ljus + .10 * (a - .5) + .09 * (b - .5) + ran * (c - .5)
    x = v[..., None] * np.float32([.985, 1., 1.0])
    k = .30 * steg(brus(h, w, 60, fro + 3), .55, .8)[..., None]
    return x * (1 - k) + np.float32([.40, .38, .33]) * k, np.clip(.56 + .25 * (a - .5) + .2 * k[..., 0], .4, .9)


def main(ut):
    ut = Path(ut)
    ut.mkdir(parents=True, exist_ok=True)
    B, R, MET = np.zeros((D.H, D.W, 3), np.float32) + .4, np.zeros((D.H, D.W), np.float32) + .6, np.zeros((D.H, D.W), np.float32)
    ren = Image.new("RGB", (D.W, D.H), (110, 110, 110))
    for i, (n, (form, matt, x, y, s)) in enumerate(D.SERIE.items()):
        L = marke(n)
        k = (s - 2 * D.MARG) / 500
        b = rita(L, s, k)
        ren.paste(b, (x, y))
        m = Image.new("L", (s, s))
        ImageDraw.Draw(m).polygon([(px * k + D.MARG, py * k + D.MARG) for px, py in L[0][0].exterior.coords], fill=255)
        from scipy.ndimage import distance_transform_edt as avst
        kant = avst(np.asarray(m) > 0) / s
        B[y:y + s, x:x + s], R[y:y + s, x:x + s] = bruk(np.asarray(b), 100 + 17 * i, kant, .85 + .3 * ((i * 7) % 5) / 4)
    x, y, w, h = D.KRYSS[3]                                                 # en arm: gul halva upptill, röd nedtill, smal springa mellan
    a = np.zeros((h, w, 3), np.uint8)
    a[:], a[int(h * .475):int(h * .525)], a[int(h * .525):] = GUL, (120, 122, 122), ROD
    ren.paste(Image.fromarray(a), (x, y))
    kant = np.minimum(np.linspace(0, 1, h)[:, None], np.linspace(1, 0, h)[:, None]) * .25 + np.zeros((h, w))
    B[y:y + h, x:x + w], R[y:y + h, x:x + w] = bruk(a, 900, kant, 1.1)
    x, y, w, h = D.STAL
    B[y:y + h, x:x + w], R[y:y + h, x:x + w] = stal(h, w, 50)
    MET[y:y + h, x:x + w] = .45
    x, y, w, h = D.BAKSIDA
    B[y:y + h, x:x + w], R[y:y + h, x:x + w] = stal(h, w, 55, .60, .05)
    MET[y:y + h, x:x + w] = .40
    x, y, w, h = D.BETONG
    v = .47 + .16 * (brus(h, w, 70, 60) - .5) + .16 * (brus(h, w, 5, 61, 2) - .5)
    B[y:y + h, x:x + w], R[y:y + h, x:x + w] = v[..., None] * np.float32([1., .97, .90]), .92
    x, y, w, h = D.SVART
    B[y:y + h, x:x + w], R[y:y + h, x:x + w] = (.085 + .03 * brus(h, w, 30, 70))[..., None], .7
    u8 = lambda q: np.clip(q * 255 + .5, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([u8(B), u8(R)]), "RGBA").save(ut / "SO_Vagskylt_BCR.tif", compression="tiff_lzw")
    h_ = brus(D.H, D.W, 260, 80, 3) * 5 + brus(D.H, D.W, 6, 81, 2) * .25                                  # svagt buktig plåt
    gy, gx = np.gradient(h_)
    nx, ny = np.clip(-gx * .8, -.25, .25), np.clip(gy * .8, -.25, .25)
    Image.fromarray(np.dstack([u8(nx * .5 + .5), u8(ny * .5 + .5), u8(MET), u8(np.ones_like(MET))]), "RGBA").resize((D.W // 2, D.H // 2), Image.LANCZOS).save(ut / "SO_Vagskylt_NMO.tif", compression="tiff_lzw")
    ren.crop((0, 0, 4096, 1024)).resize((2048, 512), Image.LANCZOS).save(ut / "ren.png")
    Image.fromarray(u8(B)).resize((2048, 1024), Image.LANCZOS).save(ut / "ark.png")


if __name__ == "__main__":
    main(sys.argv[1])
