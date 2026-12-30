r"""Butiksinredningen i CIPCA (SO_Butik_*): gondoler, vägghyllor, mejerikyl, fruktdiskar, kassor, kioskhylla och hyllgavlar.

    .tmp\blender\blender-4.5.18-windows-x64\blender.exe -b --factory-startup --python tools\butik\hyllor.py -- <ut-mapp> [--render <png-mapp>] [--bara namn,namn]

Fristående från lanthandel.py (byggnaden). Samma namn, mått och kolliderande lådor som 2026-12-22, så planen i gen_butik.py gäller.
Koordinater som i lanthandel.py: x, y upp, z; framsidan mot +z. Varorna hämtar sina rutor ur varor.json (make_varor.py).
Skriver hyllor.json med måtten, som lanthandel.py läser."""
import bpy, json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; os.makedirs(OUT, exist_ok=True)
RENDER = argv[argv.index("--render") + 1] if "--render" in argv else None
BARA = argv[argv.index("--bara") + 1].split(",") if "--bara" in argv else None
REG = json.load(open(os.path.join(HERE, "atlas.json"), encoding="utf-8"))
V = json.load(open(os.path.join(HERE, "varor.json"), encoding="utf-8"))
PRE = "SO_Butik_"
WHITE, DARK, GREEN, SIGN, GOODS, SHELF, WOOD, STEEL, RED, REK = [PRE + n for n in ("Vit", "Mork", "Gron", "Skylt", "Varor", "Hylla", "Tra", "Stal", "Rod", "Reklam")]
GM = {WHITE: "wood_EA270CE454C419FD", GOODS: "wood_EA270CE454C419FD", WOOD: "wood_EA270CE454C419FD", REK: "wood_EA270CE454C419FD"}
METAL = "metal_CE9253778DD8FBDE"
TILE = 2.0
sin, cos, pi = math.sin, math.cos, math.pi


def B(p):
    return (p[0], p[2], p[1])


class Geo:
    def __init__(self):
        self.f = []

    def face(self, pts, mat, n, uv=None, nrm=None):
        """pts i valfri ordning runt ytan, n = ungefär utåt, nrm = normal per hörn (mjuka ytor)."""
        a, b, c = B(pts[0]), B(pts[1]), B(pts[2])
        k = [0, 0, 0]
        for i in range(len(pts)):                 # Newell, i Blenders koordinater
            p, q = B(pts[i]), B(pts[(i + 1) % len(pts)])
            k[0] += (p[1] - q[1]) * (p[2] + q[2]); k[1] += (p[2] - q[2]) * (p[0] + q[0]); k[2] += (p[0] - q[0]) * (p[1] + q[1])
        l = math.sqrt(sum(x * x for x in k))
        if l < 1e-9:
            return
        k = [x / l for x in k]
        if uv is None:
            m = max(range(3), key=lambda i: abs(k[i]))   # Blender-axlar: x, z(djup), y(upp)
            uv = [((p[0], p[2]) if m == 2 else (p[2], p[1]) if m == 0 else (p[0], p[1])) for p in pts]
            uv = [(q[0] / TILE, q[1] / TILE) for q in uv]
        if sum(x * y for x, y in zip(k, B(n))) < 0:
            pts, uv, k = pts[::-1], uv[::-1], [-x for x in k]
            nrm = nrm[::-1] if nrm else None
        self.f.append((pts, mat, uv, [B(q) for q in nrm] if nrm else [k] * len(pts)))

    def solid(self, p8, mats, skip=(), uv=None):
        """8 hörn: undersida 0-3, ovansida 4-7. Sidor: under, över, x0, x1, z0, z1."""
        q = [(0, 1, 2, 3), (4, 5, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5), (0, 1, 5, 4), (3, 2, 6, 7)]
        c = [sum(p[k] for p in p8) / 8 for k in range(3)]
        for i, f in enumerate(q):
            if i in skip:
                continue
            pts = [p8[j] for j in f]
            m = [sum(p[k] for p in pts) / 4 - c[k] for k in range(3)]
            self.face(pts, mats if isinstance(mats, str) else mats[i], m, uv)

    def box(self, mn, mx, mats, skip=(), farg=None):
        (a, b, c), (d, e, f) = mn, mx
        self.solid([(a, b, c), (d, b, c), (d, b, f), (a, b, f), (a, e, c), (d, e, c), (d, e, f), (a, e, f)], mats, skip, ruta("f:" + farg) if farg else None)

    def bild(self, c, w, h, n, reg, mat=GOODS):
        """Lodrät ruta med mitt c, normal n (längs en axel)."""
        r = (-n[2], 0, n[0]); u0, v0, u1, v1 = reg[:4]
        pts = [(c[0] + r[0] * w / 2 * a, c[1] + h / 2 * b, c[2] + r[2] * w / 2 * a) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.face(pts, mat, n, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def ruta(namn):
    u0, v0, u1, v1 = V[namn]
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


# ------------------------------------------------------------------ varorna
# namn: (form, bredd, höjd, djup, högsta stapel[, färg på vätska, kork])
VARA = {
    "knacke": ("box", .145, .195, .065, 1), "havregryn": ("box", .125, .17, .075, 1), "musli": ("box", .15, .205, .07, 1), "cornflakes": ("box", .19, .27, .07, 1),
    "spagetti": ("box", .105, .145, .05, 2), "makaroner": ("pase", .145, .2, .07, 1), "pannkaksmix": ("box", .12, .165, .055, 1), "ris": ("box", .11, .15, .07, 2),
    "brygg": ("block", .1, .14, .068, 2), "morkrost": ("block", .1, .14, .068, 2), "te": ("box", .088, .118, .07, 2), "kakao": ("box", .1, .138, .065, 2),
    "socker": ("block", .1, .14, .07, 2), "vetemjol": ("block", .13, .185, .09, 1), "ragmjol": ("block", .13, .185, .09, 1), "strobrod": ("box", .115, .155, .055, 2),
    "havrekakor": ("box", .13, .175, .06, 1), "pepparkakor": ("box", .145, .19, .06, 1), "skorpor": ("pase", .15, .21, .09, 1), "digestive": ("box", .12, .16, .06, 1),
    "chips1": ("pase", .2, .275, .1, 1), "chips2": ("pase", .2, .275, .1, 1), "choklad": ("box", .095, .13, .03, 2), "godis": ("pase", .15, .205, .05, 1),
    "tvatt": ("box", .17, .23, .09, 1), "disk": ("flaska", .08, .25, .06, 1, "vatska_disk", "vit"), "sapa": ("flaska", .095, .27, .075, 1, "vatska_sapa", "gron"),
    "schampo": ("flaska", .072, .2, .05, 1, "vatska_schampo", "vit"), "toapapper": ("pase", .225, .29, .19, 1), "hushallspapper": ("pase", .23, .29, .13, 1),
    "blojor": ("pase", .24, .3, .19, 1), "tval": ("box", .07, .095, .035, 3),
    "artsoppa": ("burk", .083, .112, .083, 2), "tomater": ("burk", .075, .108, .075, 2), "majs": ("burk", .075, .1, .075, 3), "bonor": ("burk", .075, .108, .075, 2),
    "ravioli": ("burk", .083, .112, .083, 2), "ananas": ("burk", .083, .112, .083, 2), "kattmat": ("burk", .075, .108, .075, 2), "fiskbullar": ("burk", .083, .1, .083, 3),
    "cola": ("pet", .088, .315, .088, 1, "vatska_cola", "rod"), "sockerdricka": ("pet", .088, .315, .088, 1, "vatska_klar", "bla"), "paronsoda": ("pet", .088, .315, .088, 1, "vatska_gron", "gron"),
    "apelsin": ("pet", .088, .315, .088, 1, "vatska_orange", "gul"), "vatten": ("pet", .088, .315, .088, 1, "vatska_bla", "bla"), "saft": ("pet", .08, .26, .08, 1, "vatska_rod", "vit"),
    "folkol": ("burk", .066, .115, .066, 2), "lattol": ("burk", .066, .115, .066, 2),
    "rostbrod": ("limpa", .23, .15, .12, 1), "graham": ("limpa", .23, .14, .12, 1), "kavring": ("limpa", .2, .13, .11, 2), "tunnbrod": ("limpa", .23, .17, .05, 1),
    "kanelbullar": ("limpa", .24, .17, .09, 1), "hamburger": ("limpa", .24, .17, .09, 1), "sockerkaka": ("limpa", .22, .13, .11, 1), "frallor": ("limpa", .24, .17, .09, 1),
    "smor": ("box", .12, .1, .07, 2), "ost": ("box", .17, .14, .08, 1), "skinka": ("box", .16, .13, .022, 1), "bacon": ("box", .15, .12, .022, 1), "falukorv": ("box", .19, .155, .045, 1),
    "leverpastej": ("box", .105, .088, .05, 2), "agg": ("box", .2, .13, .08, 1), "kottbullar": ("box", .17, .14, .055, 1),
    "mjolk": ("kartong", .075, .225, .075, 1), "mellan": ("kartong", .075, .225, .075, 1), "latt": ("kartong", .075, .225, .075, 1), "fil": ("kartong", .075, .225, .075, 1),
    "yog1": ("kartong", .075, .225, .075, 1), "yog2": ("kartong", .075, .225, .075, 1), "gradde": ("kartong", .06, .165, .06, 1), "juice": ("kartong", .075, .225, .075, 1),
    "cigg1": ("box", .056, .087, .022, 1), "cigg2": ("box", .056, .087, .022, 1), "cigg3": ("box", .056, .087, .022, 1), "cigg4": ("box", .056, .087, .022, 1),
    "snus1": ("box", .068, .07, .024, 1), "snus2": ("box", .068, .07, .024, 1), "chokladkaka": ("box", .068, .075, .02, 1), "tuggummi": ("box", .06, .064, .02, 1),
    "fiskpinnar": ("box", .165, .212, .038, 1), "pytt": ("pase", .19, .245, .05, 1), "pizza": ("box", .20, .258, .032, 1), "glass": ("box", .15, .193, .085, 1),
    "artor": ("pase", .165, .212, .045, 1), "pommes": ("pase", .20, .258, .055, 1), "blabar": ("pase", .15, .193, .045, 1), "kottbullar_f": ("pase", .19, .245, .055, 1)}


def vara(g, namn, x, y, zf, s, lod, rad=0, dj=None, vrid=0.0, sidor=True, topp=True):
    """En vara med framsidan i zf (mot s*z). rad 0 = främst; bakre rader är enklare. lod 1 = framsida och topp."""
    form, w, h, d = VARA[namn][:4]
    w -= .003; d = dj or d
    u0, v0, u1, v1 = V[namn]
    zc = zf - s * d / 2
    cv, sv = cos(vrid), sin(vrid)

    def P(a, b, c):
        """lokalt: a höger för betraktaren, b upp, c mot betraktaren (0 = framsidan)"""
        X, Z = -s * a, s * (c + d / 2)
        return (x + X * cv + Z * sv, y + b, zc - X * sv + Z * cv)

    def N(a, b, c):
        X, Z = -s * a, s * c
        return (X * cv + Z * sv, b, -X * sv + Z * cv)
    U = lambda a, b: (u0 + (u1 - u0) * (a / w + .5), v0 + (v1 - v0) * b / h)
    e = (u1 - u0) * .05; f = (v1 - v0) * .035
    if lod:
        g.face([P(-w / 2, 0, 0), P(w / 2, 0, 0), P(w / 2, h, 0), P(-w / 2, h, 0)], GOODS, N(0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if topp and form not in ("pet", "flaska"):
            g.face([P(-w / 2, h, 0), P(w / 2, h, 0), P(w / 2, h, -d), P(-w / 2, h, -d)], GOODS, (0, 1, 0), [(u0, v1 - f), (u1, v1 - f), (u1, v1), (u0, v1)])
        return
    if form in ("box", "block"):
        r = .006 if form == "block" and rad == 0 else 0
        if rad == 0:
            if r:                                                          # vakuumpaket och mjölpåsar: rundade kanter
                q = [(-w / 2 + r, r), (w / 2 - r, r), (w / 2 - r, h - r), (-w / 2 + r, h - r)]
                o = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
                g.face([P(a, b, 0) for a, b in q], GOODS, N(0, 0, 1), [U(*p) for p in q])
                for i, m in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                    j = (i + 1) % 4
                    g.face([P(*o[i], -r), P(*o[j], -r), P(*q[j], 0), P(*q[i], 0)], GOODS, N(m[0], m[1], 1), [U(*o[i]), U(*o[j]), U(*q[j]), U(*q[i])],
                           [N(m[0], m[1], .3)] * 2 + [N(0, 0, 1)] * 2)
            else:
                g.face([P(-w / 2, 0, 0), P(w / 2, 0, 0), P(w / 2, h, 0), P(-w / 2, h, 0)], GOODS, N(0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if topp:
            g.face([P(-w / 2, h, -r), P(w / 2, h, -r), P(w / 2, h, -d), P(-w / 2, h, -d)], GOODS, (0, 1, 0), [(u0, v1 - f), (u1, v1 - f), (u1, v1), (u0, v1)])
        if sidor:
            for a in (-1, 1):
                uu = (u0, u0 + e) if a < 0 else (u1, u1 - e)
                g.face([P(a * w / 2, 0, -r), P(a * w / 2, 0, -d), P(a * w / 2, h, -d), P(a * w / 2, h, -r)], GOODS, N(a, 0, 0), [(uu[0], v0), (uu[1], v0), (uu[1], v1), (uu[0], v1)])
    elif form in ("pase", "limpa"):                                        # kudde: buktig framsida, hopsvetsad över- och underkant
        nx, ny = (4, 4) if rad == 0 else (2, 2)
        by = form == "limpa"

        def H(a, b):
            ta, tb = abs(2 * a / w), abs(2 * b / h - 1)
            return -d / 2 * (1 - (1 - ta ** (4 if by else 3)) ** .5 * (1 - tb ** (3 if by else 5)) ** .5)
        G = [[None] * (ny + 1) for _ in range(nx + 1)]
        for i in range(nx + 1):
            for j in range(ny + 1):
                a = w * (-.5 + [0, .16, .5, .84, 1][i] if nx == 4 else -.5 + i / nx); b = h * ([0, .14, .5, .86, 1][j] if ny == 4 else j / ny)
                c = H(a, b); k = .004
                am, ap, bm, bp = max(-w / 2, a - k), min(w / 2, a + k), max(0, b - k), min(h, b + k)
                da = (H(ap, b) - H(am, b)) / (ap - am); db = (H(a, bp) - H(a, bm)) / (bp - bm)
                da, db = max(-2, min(2, da)), max(-2, min(2, db)); l = math.sqrt(da * da + db * db + 1)
                G[i][j] = (P(a, b, c), N(-da / l, -db / l, 1 / l), U(a, b))
        for i in range(nx):
            for j in range(ny):
                q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]
                g.face([t[0] for t in q], GOODS, N(0, 0, 1), [t[2] for t in q], [t[1] for t in q])
        if by and topp:                                                   # brödpåsens ovansida bakåt
            g.face([P(-w / 2 * .9, h, -d / 2), P(w / 2 * .9, h, -d / 2), P(w / 2 * .9, h * .9, -d), P(-w / 2 * .9, h * .9, -d)], GOODS, (0, 1, 0), [(u0, v1 - 2 * f), (u1, v1 - 2 * f), (u1, v1), (u0, v1)])
    elif form in ("burk", "pet", "flaska"):
        n = (6 if form == "burk" else 5) if rad == 0 else 3
        hal = pi / 2 * 1.06
        ang = [-hal + 2 * hal * i / n for i in range(n + 1)]
        rx, rz = w / 2, d / 2
        if form == "burk":
            prof = [(1, 0, None), (1, .955, "f:tenn"), (.95, 1, None)]
        elif form == "pet":
            prof = [(.86, 0, "L"), (1, .05, "L"), (1, .30, None), (1, .60, "L"), (.93, .70, "L"), (.62, .82, "L"), (.33, .90, "K"), (.33, .985, None)]
        else:
            prof = [(.95, 0, "L"), (1, .04, None), (1, .68, "L"), (.8, .80, "L"), (.36, .87, "K"), (.36, .985, None)]
        if rad:
            prof = [p for i, p in enumerate(prof) if form == "burk" and i in (0, 1) or form != "burk" and i not in (0, 4 if form == "pet" else 99)]
        L, K = ("f:" + VARA[namn][5], "f:" + VARA[namn][6]) if len(VARA[namn]) > 5 else (None, None)
        for (r0, y0, m), (r1, y1, _) in zip(prof, prof[1:]):
            reg = V[{"L": L, "K": K, None: namn}.get(m, m)]
            sl = (r0 - r1) * rx / max(1e-4, (y1 - y0) * h); sl = max(-1.5, min(1.5, sl))
            for i in range(n):
                a, b = ang[i], ang[i + 1]
                pts = [P(rx * r0 * sin(a), y0 * h, rz * r0 * cos(a) - d / 2), P(rx * r0 * sin(b), y0 * h, rz * r0 * cos(b) - d / 2),
                       P(rx * r1 * sin(b), y1 * h, rz * r1 * cos(b) - d / 2), P(rx * r1 * sin(a), y1 * h, rz * r1 * cos(a) - d / 2)]
                k = 1 / math.sqrt(1 + sl * sl)
                nn = [N(sin(t) * k, sl * k, cos(t) * k) for t in (a, b, b, a)]
                ua, ub = reg[0] + (reg[2] - reg[0]) * i / n, reg[0] + (reg[2] - reg[0]) * (i + 1) / n
                g.face(pts, GOODS, N(sin((a + b) / 2), 0, cos((a + b) / 2)), [(ua, reg[1]), (ub, reg[1]), (ub, reg[3]), (ua, reg[3])], nn)
        r1, y1 = prof[-1][:2]
        if topp or form != "burk":                                        # lock, hel cirkel för burkar
            m = 8 if form == "burk" else 5
            tk = [2 * pi * i / m for i in range(m)]; reg = V[K or "f:tenn"]
            uc, vc = (reg[0] + reg[2]) / 2, (reg[1] + reg[3]) / 2; ur = (reg[2] - reg[0]) / 2
            yy = y1 * h - (.004 if form == "burk" else 0)
            g.face([P(rx * r1 * sin(t), yy, rz * r1 * cos(t) - d / 2) for t in tk], GOODS, (0, 1, 0), [(uc + ur * sin(t), vc + ur * cos(t)) for t in tk])
    elif form == "kartong":                                               # mjölkpaket med taknock
        hb, hn = h * .80, h * .93; vb = v0 + (v1 - v0) * .84
        if rad == 0:
            g.face([P(-w / 2, 0, 0), P(w / 2, 0, 0), P(w / 2, hb, 0), P(-w / 2, hb, 0)], GOODS, N(0, 0, 1), [(u0, v0), (u1, v0), (u1, vb), (u0, vb)])
            for a in ((-1, 1) if sidor else ()):
                uu = (u0, u0 + e) if a < 0 else (u1, u1 - e)
                g.face([P(a * w / 2, 0, 0), P(a * w / 2, 0, -d), P(a * w / 2, hb, -d), P(a * w / 2, hb, 0)], GOODS, N(a, 0, 0), [(uu[0], v0), (uu[1], v0), (uu[1], vb), (uu[0], vb)])
        g.face([P(-w / 2, hb, 0), P(w / 2, hb, 0), P(w / 2, hn, -d / 2 + .003), P(-w / 2, hn, -d / 2 + .003)], GOODS, N(0, 1, 1), [(u0, vb), (u1, vb), (u1, v1), (u0, v1)])
        g.face([P(-w / 2, hn, -d / 2 + .003), P(w / 2, hn, -d / 2 + .003), P(w / 2, h, -d / 2 + .003), P(-w / 2, h, -d / 2 + .003)], GOODS, N(0, 0, 1), [(u0, v1 - f), (u0 + e, v1 - f), (u0 + e, v1), (u0, v1)])
        if rad == 0:
            g.face([P(-w / 2, hb, -d), P(w / 2, hb, -d), P(w / 2, hn, -d / 2), P(-w / 2, hn, -d / 2)], GOODS, N(0, 1, -1), [(u0, v1 - f), (u1, v1 - f), (u1, v1), (u0, v1)])


def fyll(g, rnd, y, fri, x0, x1, zf, s, sort, lod, djup, glest=.06):
    """Fyller ett hyllplan: varje vara får flera ansikten i rad, staplas och står i rader inåt. Ett och annat ansikte är plockat."""
    gr = random.Random(f"{sort} {y:.3f} {s}")                              # egen följd: samma varor på samma plats i alla LOD
    x, i, ut = x0, gr.randrange(len(sort)), []
    slut = x1 + 1e-6
    while True:
        namn = sort[i % len(sort)]; i += 1
        form, w, h, d, st = VARA[namn][:5]
        st = min(st, int((fri - .015) / h))
        if st < 1:
            raise SystemExit(f"{namn} {h} får inte plats i {fri:.3f}")
        kvar = int((slut - x) / w)
        if kvar < 1:
            smal = [n for n in sort if VARA[n][1] <= slut - x and VARA[n][2] < fri - .015]
            if not smal:
                break
            i = sort.index(smal[0]); continue
        ant = min(kvar, max(2 if w > .16 else 3, round(gr.uniform(.3, .5) / w)))
        ut.append((namn, x, x + w * ant))
        rader = max(1, min(5, int(djup / d)))
        if lod == 2:                                                       # långt bort: en ruta per varugrupp
            m = min(ant, 2)
            for k in range(m):
                u = V[namn]; W = w * ant / m
                g.bild((x + W * (k + .5), y + h * st / 2, zf - s * .02), W - .004, h * st, (0, 0, s), u)
            x += w * ant + .004; continue
        for k in range(ant):
            xc = x + w * (k + .5)
            bort = 1 if rnd.random() < glest and rader > 1 else 0          # främsta plockad
            lag = st - (1 if st > 1 and rnd.random() < .18 else 0)
            j, v = rnd.uniform(.004, .016), rnd.gauss(0, .02) if form not in ("burk",) else rnd.uniform(-.35, .35)
            kant = k in (0, ant - 1) or bort or form in ("kartong",) and False
            for q in range(st):
                for r in range(bort, rader if not lod else bort + 1):
                    if r == bort and q >= lag:
                        continue
                    oppen = q == st - 1 or r == bort and q == lag - 1
                    framme = r == bort or r == bort + 1 and q >= lag
                    if not framme and (form in ("box", "block") and not oppen or r > bort + (2 if form in ("burk", "pet", "flaska") else 9) and form in ("pet", "flaska", "pase", "limpa")):
                        continue
                    if form == "burk" and r > bort + 1 and not oppen:
                        continue
                    vara(g, namn, xc, y + q * h, zf - s * (j + r * d), s, lod, 0 if framme else 1, None, v if framme else 0, True, oppen)
        if not lod and x + w * ant < slut - .06:                           # avdelare i plexi
            g.box((x + w * ant - .0015, y, min(zf - s * .01, zf - s * min(.30, djup))), (x + w * ant + .0005, y + .045, max(zf - s * .01, zf - s * min(.30, djup))), GOODS, (0, 4, 5) , "gra")
        x += w * ant + .004
    return ut


def list_(g, x0, x1, y, z, s, grupper, lut=.0, lod=0, h=.041):
    """Prislist på hyllkanten, 40 mm, lutad uppåt med lut meter. Varje varugrupp på planet ovanför har sin egen lapp mitt under sig."""
    bitar, x = [], x0
    for namn, a, b in sorted(grupper, key=lambda q: q[1]):
        w = min(.0704 * h / .041, b - a)
        m = min(max((a + b) / 2, x + w / 2), x1 - w / 2)
        if bitar and bitar[-1][0] == "list:" + namn and b - a < .12:
            continue                                                       # samma vara fortsätter: en lapp räcker
        bitar += [("list:", x, m - w / 2), ("list:" + namn, m - w / 2, m + w / 2)]; x = m + w / 2
    for reg, a, b in bitar + [("list:", x, x1)]:
        if b - a > 1e-4:
            l, r = (b, a) if s > 0 else (a, b)                        # höger för betraktaren är -x på framsidan
            u0, v0, u1, v1 = V[reg]
            g.face([(l, y - h, z + s * lut), (r, y - h, z + s * lut), (r, y, z), (l, y, z)], GOODS, (0, abs(lut) * 20, s), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if not lod and lut > 0:
        g.face([(x0, y - h, z + s * lut), (x1, y - h, z + s * lut), (x1, y - h, z - s * .004), (x0, y - h, z - s * .004)], SHELF, (0, -1, 0))


def lapp(g, x, y, z, s, reg, w, h):
    """Hängande extraprisskylt på hyllkanten, syns från båda håll."""
    g.bild((x, y - h / 2, z), w, h, (0, 0, s), REG[reg], SIGN); g.bild((x, y - h / 2, z - s * .001), w, h, (0, 0, -s), REG[reg], SIGN)


TORR = ["knacke", "havregryn", "musli", "cornflakes", "spagetti", "makaroner", "pannkaksmix", "ris"]
BAK = ["brygg", "morkrost", "te", "kakao", "socker", "vetemjol", "ragmjol", "strobrod"]
KONS = ["artsoppa", "tomater", "majs", "bonor", "ravioli", "ananas", "kattmat", "fiskbullar"]
KAK = ["havrekakor", "pepparkakor", "skorpor", "digestive", "chips1", "chips2", "choklad", "godis"]
HUSH = ["tvatt", "disk", "sapa", "schampo", "tval"]
PAPP = ["toapapper", "hushallspapper", "blojor"]
LASK = ["cola", "sockerdricka", "paronsoda", "apelsin", "vatten", "saft"]
OL = ["folkol", "lattol"]
BROD = ["rostbrod", "graham", "kavring", "tunnbrod", "kanelbullar", "hamburger", "sockerkaka", "frallor"]


def hylla(dubbel, rader, seed, lod, sort):
    g, rnd = Geo(), random.Random(seed)
    a = .64
    H, sidor = (1.62, ((1, .45), (-1, .45))) if dubbel else (2.02, ((1, .50),))
    plan = [.17, .53, .89, 1.25] if dubbel else [.17, .54, .91, 1.28, 1.65]
    zb = 0 if dubbel else .03
    for s, d in sidor:
        z0 = zb + s * .012
        for i, y in enumerate(plan):                                        # ryggplåt per fack, skuggad upptill
            y1 = plan[i + 1] - .02 if i + 1 < len(plan) else H - .03
            u0, v0, u1, v1 = V["rygg"]
            g.face([(-a, y, z0), (a, y, z0), (a, y1, z0), (-a, y1, z0)], GOODS, (0, 0, s), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if not lod:
            u0, v0, u1, v1 = V["stolpe"]                                    # stolpar med hakrad
            for x in (-a, a - .022):
                y = .17
                while y < H - .001:
                    yy = min(H, y + .25); t = (yy - y) / .25
                    g.box((x, y, min(z0, z0 + s * .014)), (x + .022, yy, max(z0, z0 + s * .014)), SHELF, (0, 1, 4, 5))
                    g.face([(x, y, z0 + s * .014), (x + .022, y, z0 + s * .014), (x + .022, yy, z0 + s * .014), (x, yy, z0 + s * .014)], GOODS, (0, 0, s),
                           [(u0, v0), (u1, v0), (u1, v0 + (v1 - v0) * t), (u0, v0 + (v1 - v0) * t)])
                    y = yy
        # sockel: indragen sparkplåt, bottenplan med framkant
        lo, hi = sorted((z0, s * (d - .055))); g.box((-a, 0, lo), (a, .122, hi), DARK, (0, 1))
        lo, hi = sorted((z0, s * d)); g.box((-a, .122, lo), (a, .17, hi), SHELF, () if not lod else (0,))
        for i, y in enumerate(plan):
            dd = d if i == 0 else d - .06
            if i:
                lo, hi = sorted((z0, s * (dd - .006))); g.box((-a + .001, y - .022, lo), (a - .001, y, hi), SHELF)
                if not lod:                                                 # konsoler under planet
                    for x in (-a + .001, a - .005):
                        zz = s * (dd - .10)
                        g.solid([(x, y - .075, z0), (x + .004, y - .075, z0), (x + .004, y - .036, zz), (x, y - .036, zz), (x, y - .022, z0), (x + .004, y - .022, z0), (x + .004, y - .022, zz), (x, y - .022, zz)], SHELF, (1, 4))
            nxt = plan[i + 1] - .026 if i + 1 < len(plan) else H + (.02 if dubbel else .06)
            varor = fyll(g, rnd, y + .0006, nxt - y, -a + .012, a - .012, s * (dd - .012), s, rader[i % len(rader)], lod, dd - .06)
            list_(g, -a + .001 * (i > 0), a - .001 * (i > 0), *((y + .004, s * (dd - .005)) if i else (.1685, s * (d + .002))), s, varor, .010 * (i > 0), lod)
            if i and not lod and rnd.random() < .34:
                lapp(g, rnd.uniform(-.45, .45), y - .03, s * (dd + .010), s, "extrapris", .075, .107)
    g.box((-a, H - .03, zb - .014), (a, H, zb + .014), SHELF, () if not lod else (0,))
    if not dubbel:
        g.box((-a, 0, 0), (a, H, .018), SHELF, (0, 5))
    return g


def mejeri(lod):
    g, rnd = Geo(), random.Random(5)
    a = 1.25
    g.box((-a, .002, 0), (a, 2.08, .05), WHITE, (0, 5))
    for s in (-1, 1):                                                       # gavlar med snedskuren framkant
        lo, hi = sorted((s * a, s * (a - .045)))
        prof = [(.05, .002), (.88, .002), (.90, .10), (.90, .50), (.70, .74), (.66, 1.80), (.72, 1.86), (.72, 2.08), (.05, 2.08)]
        for x, n in ((lo, -1), (hi, 1)):
            g.face([(x, y, z) for z, y in prof], WHITE, (n, 0, 0))
        for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
            if y0 == y1 == 2.08 or z0 != z1 or z0 > .05:
                g.face([(lo, y0, z0), (hi, y0, z0), (hi, y1, z1), (lo, y1, z1)], DARK if .05 < y0 < 1.9 and y1 > .5 else WHITE, (0, (z0 - z1) + (.2 if y1 == y0 else 0), max(.01, y1 - y0)))
    b = a - .045
    g.box((-b, .004, .06), (b, .08, .84), DARK, (0, 1, 2, 3))               # sockel
    g.box((-b, .08, .06), (b, .30, .82), [DARK, STEEL, DARK, DARK, DARK, RED], (0, 2, 3, 5))
    g.box((-b, .08, .82), (b, .47, .885), RED, (0, 1, 2, 3, 4))
    g.box((-b, .47, .80), (b, .495, .893), STEEL, (2, 3))                   # stötlist och handtagslist
    g.box((-b, .20, .885), (b, .235, .897), DARK, (2, 3, 4))
    u = V["galler"]
    for i in range(4 if not lod else 1):                                    # frånluftsgaller i kanten och i botten
        w = 2 * b / (4 if not lod else 1); x0 = -b + i * w
        g.face([(x0, .30, .82), (x0 + w, .30, .82), (x0 + w, .47, .80), (x0, .47, .80)], GOODS, (0, .1, -1), [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
    r = V["rygg"]
    plan = ((.301, .79), (.72, .60), (1.09, .56), (1.46, .52))
    for i, (y, d) in enumerate(plan):
        y1 = plan[i + 1][0] - .02 if i < 3 else 1.86
        g.face([(-b, y, .06), (b, y, .06), (b, y1, .06), (-b, y1, .06)], GOODS, (0, 0, 1), [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])])
    g.box((-b, 1.86, .05), (b, 2.078, .66), WHITE, (2, 3))                  # tak med ljusramp
    g.box((-b, 1.88, .66), (b, 2.06, .69), RED, (2, 3, 4)); g.box((-b, 1.872, .655), (b, 1.88, .70), STEEL, (2, 3)); g.box((-b, 2.06, .655), (b, 2.068, .70), STEEL, (2, 3))
    g.bild((0, 1.97, .694), .56, .175, (0, 0, 1), REG["h:MEJERI"], SIGN)
    for x0 in (-1.12, .06):
        g.box((x0, 1.832, .56), (x0 + 1.06, 1.858, .60), GOODS, (1,), "vit")
        g.box((x0 - .02, 1.835, .55), (x0, 1.86, .61), STEEL, (1,)); g.box((x0 + 1.06, 1.835, .55), (x0 + 1.08, 1.86, .61), STEEL, (1,))
    sort = (["mjolk", "mellan", "latt", "fil"], ["yog1", "yog2", "juice", "gradde", "fil"], ["ost", "smor", "agg", "leverpastej"], ["falukorv", "skinka", "bacon", "kottbullar"])
    for i, (y, d) in enumerate(plan):
        if i:
            g.box((-b, y - .02, .06), (b, y, d - .006), SHELF, (2, 3))
            if not lod:
                for x in (-b + .001, -.42, .42, b - .005):
                    g.solid([(x, y - .07, .06), (x + .004, y - .07, .06), (x + .004, y - .032, d - .12), (x, y - .032, d - .12), (x, y - .02, .06), (x + .004, y - .02, .06), (x + .004, y - .02, d - .12), (x, y - .02, d - .12)], SHELF, (1, 4))
        varor = fyll(g, rnd, y + .001, (plan[i + 1][0] - .03 if i < 3 else 1.83) - y, -b + .02, b - .02, d - .02, 1, sort[i], lod, .36, .05)
        if i:
            list_(g, -b, b, y + .004, d - .005, 1, varor, .010, lod)
        if i and not lod:
            lapp(g, (-.7, .5, -.2)[i - 1], y - .03, d + .010, 1, "extrapris", .075, .107)
    return g


# frukternas lägen i fotot (ruta 480 x 540): rund (x, y, r), lång (x0, y0, x1, y1)
RUND = {"apple": [(250, 112, 50), (152, 187, 52), (327, 185, 50), (247, 250, 50), (415, 108, 50), (130, 318, 52), (327, 322, 52), (242, 380, 50), (67, 236, 50), (62, 400, 52), (415, 248, 50), (415, 382, 52), (162, 455, 52), (326, 445, 52), (132, 72, 50), (58, 128, 48), (248, 512, 48), (415, 502, 46)],
        "orange": [(230, 157, 50), (150, 223, 51), (325, 213, 52), (245, 395, 51), (150, 108, 47), (60, 283, 51), (330, 325, 51), (240, 277, 48), (420, 265, 51), (418, 385, 51), (152, 340, 51), (152, 450, 51), (335, 455, 53), (60, 395, 51), (60, 175, 50), (418, 157, 51), (325, 110, 50), (230, 50, 49)],
        "tomato": [(68, 65, 38), (196, 330, 40), (287, 133, 40), (280, 208, 40), (78, 295, 38), (52, 455, 40), (210, 95, 40), (190, 248, 40), (360, 90, 42), (430, 140, 42), (435, 225, 42), (278, 292, 40), (355, 260, 38), (425, 300, 42), (265, 380, 40), (355, 360, 42), (215, 440, 44), (332, 448, 46), (430, 435, 44), (128, 425, 42), (55, 375, 40), (138, 190, 38), (58, 145, 38), (120, 108, 40)],
        "potato": [(108, 172, 44), (232, 190, 38), (312, 182, 42), (135, 277, 44), (198, 417, 46), (303, 473, 46), (50, 108, 38), (250, 92, 40), (355, 105, 38), (430, 175, 38), (377, 255, 38), (222, 322, 46), (95, 342, 44), (372, 395, 46), (290, 360, 38), (108, 455, 44), (285, 265, 36), (50, 255, 36), (205, 42, 40), (290, 40, 36)],
        "lettuce": [(222, 178, 74), (107, 295, 78), (240, 395, 84), (105, 77, 74), (360, 85, 88), (385, 270, 78), (105, 480, 78), (372, 480, 72)]}
LANG = {"cucumber": [(88, 50, 430, 112), (65, 125, 430, 182), (50, 178, 412, 238), (55, 255, 415, 316), (80, 325, 438, 378), (60, 380, 418, 435), (90, 440, 440, 490), (60, 487, 420, 538)],
        "carrot": [(35, 85, 300, 132), (68, 125, 320, 185), (40, 165, 300, 215), (30, 222, 290, 282), (75, 250, 345, 305), (80, 300, 335, 345), (35, 340, 295, 392), (60, 388, 350, 460), (40, 440, 300, 500)]}

# bananernas mittlinjer i atlasrutan (496 x 433), fyra punkter var, underst först
BAN = [(28, 90, 60, 25, 130, 10, 225, 14), (130, 325, 200, 318, 280, 328, 365, 330), (15, 215, 40, 155, 110, 132, 215, 155), (345, 15, 345, 70, 315, 130, 275, 165), (395, 4, 470, 30, 478, 90, 440, 150),
       (95, 270, 35, 320, 40, 390, 80, 428), (115, 280, 130, 350, 170, 400, 210, 426), (390, 345, 412, 385, 400, 410, 370, 426), (45, 108, 95, 62, 180, 42, 290, 46), (60, 112, 150, 95, 230, 108, 295, 125),
       (30, 235, 80, 188, 160, 180, 250, 212), (45, 238, 110, 222, 190, 250, 268, 305), (365, 10, 385, 60, 370, 120, 330, 180), (395, 10, 430, 60, 415, 130, 390, 185), (105, 275, 75, 330, 90, 390, 130, 426),
       (235, 165, 300, 200, 380, 215, 470, 180), (270, 220, 330, 265, 410, 270, 478, 195), (130, 325, 200, 350, 290, 362, 375, 325), (160, 395, 230, 412, 320, 395, 380, 345)]


def frukt(sorter, lod):
    g = Geo(); a, d, yf, yb = .6, 1.0, .72, 1.0
    g.box((-a + .02, 0, .02), (a - .02, .09, d - .06), DARK, (0, 1))
    g.box((-a, .09, 0), (a, .70, d - .02), [DARK, WOOD, WOOD, WOOD, WOOD, GREEN], (0,))
    yy = lambda z: yb + (yf - yb) * z / d
    if not lod:                                                            # ribbor på fronten och på gavlarna
        for y in (.12, .27, .42, .57):
            g.box((-a, y, d - .02), (a, y + .115, d - .004), GREEN, (4,))
        for x in (-a, a - .05, -.025):
            g.box((x, .09, d - .004), (x + .05, .70, d), WOOD, (4,))
    for x in (-a, -.015, a - .03):
        g.solid([(x, .70, 0), (x + .03, .70, 0), (x + .03, .70, d), (x, .70, d), (x, yy(0) + .12, 0), (x + .03, yy(0) + .12, 0), (x + .03, yy(d) + .12, d), (x, yy(d) + .12, d)], WOOD)
    for z in (.003, .485, d - .033):
        for x0, x1 in ((-a + .03, -.015), (.015, a - .03)):
            g.box((x0, .70, z), (x1, yy(z) + .10, z + .03), WOOD, (2, 3))
    rnd = random.Random(len(sorter[0]) + 7)
    i = 0
    for z0, z1 in ((.033, .485), (.515, d - .033)):
        for x0, x1 in ((-a + .03, -.015), (.015, a - .03)):
            n = sorter[i]; i += 1
            u0, v0, u1, v1 = V[n]; X, Z = x1 - x0, z1 - z0
            sp = rnd.random() < .5                                          # spegelvänd, så att lådorna inte blir lika
            # fotots x (480) längs z, fotots y (540) längs x: frukterna behåller sin form
            kx, kz = X / 540, Z / 480

            def pos(px, py, h):
                x = x0 + py * kx if not sp else x1 - py * kx
                z = z0 + px * kz
                m = (1 - (2 * px / 480 - 1) ** 2) * (1 - (2 * py / 540 - 1) ** 2)      # lätt rågad
                return (x, yy(z) + .045 + .045 * m + h, z)

            def U(px, py):
                px, py = min(max((px / 480 - .03) / .94, 0), 1), min(max((py / 540 - .03) / .94, 0), 1)
                return (u0 + (u1 - u0) * px, v1 - (v1 - v0) * py)
            m = 6 if not lod else 2
            hb = {}
            for p in range(m + 1):
                for q in range(m + 1):
                    px, py = 480 * p / m, 540 * q / m
                    hb[p, q] = (pos(px, py, -.012 if lod else -.027), U(px, py) if lod else U(480 - px, 540 - py))      # under de formade: lagret inunder, vänt så att det inte ligger som en krage
            for p in range(m):
                for q in range(m):
                    c = [hb[p, q], hb[p + 1, q], hb[p + 1, q + 1], hb[p, q + 1]]
                    g.face([k[0] for k in c], GOODS, (0, 1, 0), [k[1] for k in c], [(0, 1, 0)] * 4)
            if lod:
                continue
            for px, py, r in RUND.get(n, ()):                              # halvklot precis över frukten i fotot
                R = r * (kx + kz) / 2; sk = 8 if n != "lettuce" else 9
                lyft = rnd.uniform(-.004, .008); pl = .85 if n != "potato" else .7
                ringar = ((.84, -.52), (1.0, 0), (.80, .60), (.42, .91))      # rundar in under midjan
                c0 = pos(px, py, lyft - .014)
                nv = {}
                for j, (rr, hh) in enumerate(ringar):
                    for k in range(sk):
                        t = 2 * pi * k / sk; dx, dy = rr * r * cos(t), rr * r * sin(t)
                        X_, Y_, Z_ = pos(px + dx, py + dy, lyft - .014)      # följer bäddens lutning
                        nv[j, k] = ((X_, Y_ + hh * R * pl, Z_), U(px + dx * .97 * (1.15 if j == 0 else 1), py + dy * .97 * (1.15 if j == 0 else 1)), (dy / r * (-1 if sp else 1), hh + .12, dx / r))
                top = ((c0[0], c0[1] + R * pl, c0[2]), U(px, py), (0, 1, 0))
                for k in range(sk):
                    l = (k + 1) % sk
                    for j in range(3):
                        q = [nv[j, k], nv[j, l], nv[j + 1, l], nv[j + 1, k]]
                        g.face([t[0] for t in q], GOODS, (q[0][2][0] + q[1][2][0], 1 if j else -.3, q[0][2][2] + q[1][2][2]), [t[1] for t in q], [norm(t[2]) for t in q])
                    q = [nv[3, k], nv[3, l], top]
                    g.face([t[0] for t in q], GOODS, (0, 1, 0), [t[1] for t in q], [norm(t[2]) for t in q])
            for q8 in BAN if n == "banana" else ():                         # bananer: böjda, avsmalnande, var och en för sig
                P4 = [(q8[i] * 480 / 496, q8[i + 1] * 540 / 433) for i in (0, 2, 4, 6)]
                lyft = rnd.uniform(-.002, .012); ringar = []
                C = []
                for t in range(8):
                    f = t / 7 * 3; i0 = min(2, int(f)); u = f - i0          # Catmull-Rom genom punkterna
                    a_, b_, c_, d_ = [P4[max(0, min(3, i0 + k))] for k in (-1, 0, 1, 2)]
                    C.append([.5 * (2 * b_[k] + (c_[k] - a_[k]) * u + (2 * a_[k] - 5 * b_[k] + 4 * c_[k] - d_[k]) * u * u + (3 * b_[k] - a_[k] - 3 * c_[k] + d_[k]) * u ** 3) for k in (0, 1)])
                for t, R in zip(range(8), (.007, .010, .0165, .019, .019, .0175, .012, .005)):
                    c0 = pos(*C[t], lyft - .008); p0, p1 = pos(*C[max(0, t - 1)], 0), pos(*C[min(7, t + 1)], 0)
                    tx, tz = p1[0] - p0[0], p1[2] - p0[2]; l = math.hypot(tx, tz); nx_, nz_ = tz / l, -tx / l
                    ring = []
                    for q in range(6):
                        an = pi * (-.08 + 1.16 * q / 5); ca, sa = cos(an) * R, sin(an) * R
                        X_, Z_ = c0[0] + nx_ * ca, c0[2] + nz_ * ca
                        py = (X_ - x0) / kx if not sp else (x1 - X_) / kx
                        ring.append(((X_, c0[1] + sa, Z_), U((Z_ - z0) / kz, py), (nx_ * cos(an), sin(an) + .05, nz_ * cos(an))))
                    ringar.append(ring)
                for r0, r1 in zip(ringar, ringar[1:]):
                    for q in range(5):
                        c = [r0[q], r0[q + 1], r1[q + 1], r1[q]]
                        g.face([t[0] for t in c], GOODS, [sum(t[2][k] for t in c) for k in range(3)], [t[1] for t in c], [norm(t[2]) for t in c])
            for ax, ay, bx, by in LANG.get(n, ()):                          # gurkor och morötter: halva cylindrar
                rr = (by - ay) / 2; cy = (ay + by) / 2; seg = 5; sp2 = 4
                stn = [(0, .35 if n == "cucumber" else .28), (.06, .9 if n == "cucumber" else .45), (.5, 1 if n == "cucumber" else .75), (.93, .92), (1, .4)]
                lyft = rnd.uniform(0, .010)
                g2 = []
                for t, k in stn:
                    px = ax + (bx - ax) * t; rad = []
                    for q in range(seg + 1):
                        an = pi * q / seg; dy = -cos(an) * rr * k
                        p0 = pos(px, cy + dy, lyft - .012)
                        rad.append(((p0[0], pos(px, cy, lyft - .012)[1] + sin(an) * rr * k * kx * .95, p0[2]), U(px, cy + dy * .96), norm((-cos(an) * (-1 if sp else 1), sin(an) + .05, 0))))
                    g2.append(rad)
                for r0, r1 in zip(g2, g2[1:]):
                    for q in range(seg):
                        c = [r0[q], r0[q + 1], r1[q + 1], r1[q]]
                        g.face([t[0] for t in c], GOODS, (c[0][2][0] + c[1][2][0], c[0][2][1] + c[1][2][1], 0), [t[1] for t in c], [t[2] for t in c])
    for k, x in ((0, -.31), (1, .31), (2, -.31), (3, .31)):                 # prisskyltar på pinne
        z = .497 if k < 2 else d - .012
        y = yy(z) + .10
        g.box((x - .004, y - .02, z - .003), (x + .004, y + .03, z + .003), GOODS, (0, 1), "gra") if not lod else None
        w, h = .15, .077
        yt = min(1.119 - h, y + .012)
        g.bild((x, yt + h / 2, z + .004), w, h, (0, 0, 1), V["pris:" + sorter[k]]); g.box((x - w / 2, yt, z + .001), (x + w / 2, yt + h, z + .0035), GOODS, (5,), "vit")
    return g


def norm(v):
    l = math.sqrt(sum(x * x for x in v)); return tuple(x / l for x in v)


def kassa(m, lod):
    """Kassadisk, längs z. Kundsidan mot m*x, kassörsidan mot -m*x. Bandet i norr (+z), kunden går söderut."""
    g = Geo()

    def bx(x0, x1, y0, y1, z0, z1, mat, skip=(), farg=None):
        a, b = sorted((m * x0, m * x1)); g.box((a, y0, z0), (b, y1, z1), mat, skip, farg)
    front = GREEN if m > 0 else RED
    bx(-.03, .37, 0, .09, -1.28, 1.28, DARK); bx(-.38, -.05, 0, .09, .37, 1.28, DARK); bx(-.38, -.05, 0, .09, -1.28, -.57, DARK)      # sockel
    bx(-.05, .395, .09, .82, -1.3, 1.3, front); bx(-.40, -.05, .09, .82, .35, 1.3, front); bx(-.40, -.05, .09, .82, -1.3, -.55, front)
    if not lod:
        for i in range(5):                                                 # skivor på kundsidan med skarvar, krocklist
            z0 = -1.295 + i * .519
            bx(.395, .402, .10, .57, z0, z0 + .511, front)
        bx(.395, .41, .60, .69, -1.3, 1.3, STEEL)
        bx(.395, .402, .71, .81, -1.295, 1.295, WHITE)
        bx(-.41, -.40, .12, .78, .38, .82, WHITE); bx(-.41, -.40, .12, .78, .84, 1.28, WHITE)            # luckor på kassörsidan
        for z in (.78, .88):
            bx(-.418, -.41, .60, .72, z - .006, z + .006, STEEL)
    bx(-.42, .42, .82, .86, .30, 1.32, STEEL); bx(-.34, .30, .861, .872, .34, 1.30, DARK)
    for x0, x1 in ((-.40, -.345), (.305, .36)):                            # bandets sidolister
        bx(x0, x1, .86, .884, .32, 1.31, STEEL)
    bx(-.08, .42, .82, .86, -.55, .30, STEEL); bx(-.42, .42, .82, .858, -1.32, -.55, STEEL)
    bx(-.36, .36, .858, .90, -1.315, -1.28, STEEL); bx(.38, .415, .86, .93, -1.27, 1.30, STEEL)
    bx(.0, .012, .858, .90, -1.28, -.56, STEEL)                            # delare i packfacket
    if not lod:
        bx(-.02, .30, .8605, .866, .21, .295, DARK); bx(.06, .22, .866, .8675, .225, .28, GOODS, (), "vatska_bla")      # streckkodsläsare
    # kassaapparat med lutad tangentdel, låda, skärm mot kassören, kundfönster och kvitto
    bx(-.03, .30, .862, .94, -.16, .20, DARK); bx(-.034, -.03, .875, .93, -.13, .17, STEEL)
    a, b = m * -.02, m * .20
    x0, x1 = min(a, b), max(a, b)
    lo, hi = (.955, 1.0) if m > 0 else (1.0, .955)
    g.solid([(x0, .94, -.14), (x1, .94, -.14), (x1, .94, .19), (x0, .94, .19), (x0, lo, -.14), (x1, hi, -.14), (x1, hi, .19), (x0, lo, .19)], DARK, (0,))
    u0, v0, u1, v1 = REG["tangent"][:4]
    ya, yb = .957, 1.002
    g.face([(a, ya, -.13), (b, yb, -.13), (b, yb, .18), (a, ya, .18)], SIGN, (0, 1, 0), [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    bx(.21, .28, .94, 1.02, -.02, .09, WHITE); bx(.243, .246, 1.02, 1.07, .0, .07, GOODS, (), "vit")
    bx(.12, .15, .98, 1.12, .0, .04, DARK); bx(.10, .14, 1.10, 1.36, -.16, .18, DARK)
    g.bild((m * .098, 1.23, .01), .30, .22, (-m, 0, 0), REG["skarm"], SIGN); g.bild((m * .143, 1.28, .01), .20, .08, (m, 0, 0), REG["skarm"], SIGN)
    # kortterminal på stativ
    bx(.24, .27, .86, .95, -.35, -.32, STEEL); bx(.20, .315, .95, .975, -.40, -.27, DARK)
    if not lod:
        bx(.21, .24, .9755, .978, -.385, -.285, GOODS, (), "vatska_gron"); bx(.25, .305, .9755, .977, -.385, -.285, GOODS, (), "gra")
        for i in range(3):                                                 # bärkassar i bunt
            bx(-.30 + .012 * i, -.05 + .012 * i, .859 + .006 * i, .864 + .006 * i, -.80 + .01 * i, -.62 + .01 * i, GOODS, (), "vit")
    bx(-.30, .28, .873, .915, .55, .58, GOODS, (), "rod")                   # varupinne
    rnd = random.Random(3)
    for z, n in ((.74, "mjolk"), (.74, "falukorv"), (.90, "brygg"), (.92, "graham"), (1.08, "cornflakes"), (1.10, "tomater"), (1.22, "banan")):
        if n == "banan":
            continue
        x = {"mjolk": -.2, "falukorv": .1, "brygg": -.18, "graham": .12, "cornflakes": -.1, "tomater": .16}[n]
        # kunden ser varorna från sidan; båda sidor ritas
        vara(g, n, x, .873, z, 1, 0 if not lod else 1, 0, None, rnd.uniform(-.4, .4)); vara(g, n, x, .873, z - VARA[n][3], -1, 0 if not lod else 1, 0, None, 0, False, False) if VARA[n][0] in ("box", "block", "kartong") else None
    return g


def cigg(lod):
    g = Geo()
    g.box((-.48, 0, .0), (.48, .07, .27), DARK, (0, 1)); g.box((-.5, .07, 0), (.5, .85, .285), RED, (0,)); g.box((-.52, .85, -.002), (.52, .88, .32), STEEL)
    for i in range(3 if not lod else 0):                                     # luckor
        x = -.492 + i * .33
        g.box((x, .085, .285), (x + .322, .835, .298), WHITE, (4,)); g.box((x + .285, .52, .298), (x + .297, .66, .308), STEEL, (4,))
    g.box((-.5, .88, 0), (.5, 2.0, .02), DARK, (0,))
    for s in (-1, 1):
        lo, hi = sorted((s * .5, s * .485)); g.box((lo, .88, .02), (hi, 2.0, .165), DARK, (0,))
    g.box((-.485, 1.90, .02), (.485, 2.0, .16), RED, (2, 3, 4)); g.box((-.485, 1.892, .02), (.485, 1.90, .165), STEEL, (2, 3, 4))
    if not lod:
        g.bild((0, 1.95, .1625), .30, .094, (0, 0, 1), REG["h:KIOSK & DRICKA"], SIGN)
    rnd = random.Random(9)
    rader = [["chokladkaka", "tuggummi"], ["snus1", "snus2"], ["snus2", "snus1", "cigg1"], ["cigg1", "cigg2"], ["cigg3", "cigg4"], ["cigg2", "cigg1", "cigg4"], ["cigg4", "cigg3"], ["cigg1", "cigg3"]]
    y = .885
    for i, r in enumerate(rader):
        g.box((-.485, y, .02), (.485, y + .006, .13), SHELF, (2, 3, 4))
        varor = fyll(g, rnd, y + .0065, .117, -.478, .478, .125, 1, r, lod, .09, .08)
        list_(g, -.485, .485, y + .010, .1315, 1, varor, 0, lod, .017)
        y += .1255
    g.bild((0, 1.42, -.0035), .70, .995, (0, 0, -1), REG["extrapris"], SIGN)
    return g


FRYS = ["fiskpinnar", "artor", "pytt", "pizza", "glass", "pommes", "blabar", "kottbullar_f"]


def frys(lod):
    """Varorna i spelets kyldisk CoolingBoxShop_01 (samma origo). Uppmätt i dess .xob: varuplanet x +-.87, y .64 vid z -.35, .62 vid 0, .60 vid .15-.35,
    glaset lutar från (y .585, z .41) till (y 1.2, z .28). Paketen lutar bakåt i rader, som en säljare lägger upp dem."""
    g, rnd = Geo(), random.Random(14)
    golv = lambda z: .642 if z < -.12 else .622 if z < .16 else .602
    x, kol = -.845, 0
    ordning = ["pizza", "fiskpinnar", "kottbullar_f", "artor", "pommes", "blabar", "pytt", "glass"]
    bredd = sum(VARA[n][1] + .012 for n in ordning); extra = (1.69 - bredd) / len(ordning)
    for n in ordning:
        form, w, h, d, _ = VARA[n]
        xc = x + (w + .012 + extra) / 2; x += w + .012 + extra
        z, r = .335, 0
        while True:
            luta = math.radians(rnd.uniform(52, 60) if n != "glass" else 38)
            if z - h * sin(luta) - d * cos(luta) < -.355:                  # bakre glaset
                break
            hog = h * cos(luta) + d * sin(luta)
            if rnd.random() > .10 or r == 0:                               # ett och annat paket är sålt
                t = Geo(); vara(t, n, 0, 0, 0, 1, lod, 0, None, 0)
                ca, sa = cos(luta), sin(luta); ry = rnd.gauss(0, .05); cy, sy = cos(ry), sin(ry)
                dx = rnd.uniform(-1, 1) * min(.008, extra / 2 + .004)
                z0 = z - .0; y0 = max(golv(z0), golv(z0 - h * sa)) + d * sa * (.5 if form == "pase" else 1) + .002
                def T(p):
                    X, Y, Z = p; Y, Z = Y * ca + Z * sa, -Y * sa + Z * ca
                    return (xc + dx + X * cy + Z * sy, y0 + Y, z0 - X * sy + Z * cy)
                def R(q):                                                  # normaler ligger redan i Blenders axlar (x, z, y)
                    X, Z, Y = q; Y, Z = Y * ca + Z * sa, -Y * sa + Z * ca
                    return (X * cy + Z * sy, -X * sy + Z * cy, Y)
                g.f += [([T(p) for p in f[0]], f[1], f[2], [R(q) for q in f[3]]) for f in t.f]
            z -= (.105 if n != "glass" else .15) + rnd.uniform(0, .008); r += 1
    x, grupper = -.845, []
    for n in ordning:
        w = VARA[n][1] + .012 + extra; grupper.append((n, x, x + w)); x += w
    for a, b in ((-.86, -.02), (.02, .86)):                                # prislist innanför glaset, lapp mitt för varje rad paket
        list_(g, a, b, .666, .386, 1, [(n, max(a, p), min(b, q)) for n, p, q in grupper if a < (p + q) / 2 < b], -.014, 1)
    return g


def gavel(namn):
    """Hyllgavel: skiva i radens bredd med ram och affisch, baksidan mot hyllraden."""
    def f(lod):
        g = Geo(); r = REG["r:" + namn]; w = .80; h = w * r[5] / r[4]
        g.box((-.46, .09, 0), (.46, 1.64, .02), WHITE); g.box((-.45, 0, .002), (.45, .09, .018), DARK, (0, 1))
        y0, y1 = .95 - h / 2, .95 + h / 2
        for a, b, c, d in ((-w / 2 - .02, w / 2 + .02, y0 - .02, y0), (-w / 2 - .02, w / 2 + .02, y1, y1 + .02), (-w / 2 - .02, -w / 2, y0, y1), (w / 2, w / 2 + .02, y0, y1)):
            g.box((a, c, .02), (b, d, .034), STEEL, (4,))                    # aluminiumram
        g.bild((0, .95, .024), w, h, (0, 0, 1), r, REK)
        for x in (-.46, .448):
            g.box((x, .09, .02), (x + .012, 1.64, .028), STEEL, (4,))
        return g
    return f


MOD = {
    "SO_Butik_Gondol_A": lambda l: hylla(True, [["cornflakes", "vetemjol", "ragmjol"], BAK, TORR, TORR + BAK], 1, l, "torr"),
    "SO_Butik_Gondol_B": lambda l: hylla(True, [KONS, KONS, KONS + ["ris"], KONS], 2, l, "kons"),
    "SO_Butik_Gondol_C": lambda l: hylla(True, [PAPP, ["tvatt", "sapa", "disk"], HUSH, HUSH], 3, l, "hush"),
    "SO_Butik_Gondol_D": lambda l: hylla(True, [LASK, LASK, OL, KAK], 4, l, "dryck"),
    "SO_Butik_Vagghylla_A": lambda l: hylla(False, [["vetemjol", "ragmjol", "cornflakes"], TORR, BAK, BAK, TORR], 5, l, "torr"),
    "SO_Butik_Vagghylla_B": lambda l: hylla(False, [["chips1", "chips2", "skorpor"], BROD, BROD, BROD, KAK], 6, l, "bröd"),
    "SO_Butik_Vagghylla_C": lambda l: hylla(False, [LASK, LASK, LASK, OL, KONS], 7, l, "dryck"),
    "SO_Butik_Mejerikyl": mejeri,
    "SO_Butik_Fruktdisk_A": lambda l: frukt(["apple", "banana", "orange", "tomato"], l),
    "SO_Butik_Fruktdisk_B": lambda l: frukt(["potato", "carrot", "lettuce", "cucumber"], l),
    "SO_Butik_Kassa_H": lambda l: kassa(1, l), "SO_Butik_Kassa_V": lambda l: kassa(-1, l),
    "SO_Butik_Kioskhylla": cigg, "SO_Butik_Frysvaror": frys,
} | {f"SO_Butik_Gavel_{n.capitalize()}": gavel(n) for n in ("kaffe", "sill", "falukorv", "glass", "knacke")}
# måtten som planen i gen_butik.py räknar med (2026-12-22): modellen får inte sticka ut utanför dem
MATT = {"Gondol": [-.64, 0, -.453, .64, 1.62, .453], "Vagghylla": [-.64, 0, 0, .64, 2.02, .503], "Mejerikyl": [-1.25, 0, 0, 1.25, 2.08, .9], "Fruktdisk": [-.6, 0, 0, .6, 1.12, 1.0],
        "Kassa": [-.42, 0, -1.32, .42, 1.36, 1.32], "Kioskhylla": [-.52, 0, -.004, .52, 2.0, .32], "Gavel": [-.46, 0, 0, .46, 1.64, .034], "Frysvaror": [-.87, .58, -.36, .87, .95, .40]}


def lada(namn):
    """Kolliderande lådor, oförändrade."""
    c = Geo(); L = MATT[namn.split("_")[2]]
    if "Gondol" in namn:
        c.box((-.64, 0, -.40), (.64, 1.62, .40), SHELF)
    elif "Vagg" in namn:
        c.box((-.64, 0, 0), (.64, 2.02, .46), SHELF)
    elif "Gavel" in namn:
        c.box((-.46, 0, 0), (.46, 1.64, .03), WHITE)
    elif "Kassa" in namn:
        s = 1 if namn.endswith("H") else -1
        for x0, x1, z0, z1 in ((-.05, .42, -1.32, 1.32), (-.42, -.05, .30, 1.32), (-.42, -.05, -1.32, -.55)):
            a, b = sorted((s * x0, s * x1)); c.box((a, 0, z0), (b, .87, z1), SHELF)
        a, b = sorted((-.02 * s, .30 * s)); c.box((a, .88, -.16), (b, 1.36, .20), SHELF)
    elif "Mejeri" in namn:
        c.box((L[0], 0, 0), (L[3], 2.08, .5), SHELF); c.box((L[0], 0, .5), (L[3], .52, .9), SHELF)
    elif "Frys" in namn:
        c.box((-.85, .61, -.33), (.85, .72, .34), WHITE)
    elif "Frukt" in namn:
        c.box((L[0], 0, 0), (L[3], .85, 1.0), WOOD)
    else:
        c.box((L[0], 0, 0), (L[3], .88, .30), WOOD); c.box((L[0], .88, 0), (L[3], 2.0, .16), WOOD)
    return c


def mesh(namn, geo, koll=False):
    me = bpy.data.meshes.new(namn); ob = bpy.data.objects.new(namn, me); bpy.context.scene.collection.objects.link(ob)
    vs, fs, mats, idx, uvs, nn = [], [], [], [], [], []
    for pts, mat, uv, nrm in geo.f:
        if koll:
            mat = GM.get(mat, METAL)
        if mat not in mats:
            mats.append(mat); me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
        fs.append(list(range(len(vs), len(vs) + len(pts)))); vs += [B(p) for p in pts]; idx.append(mats.index(mat)); uvs += uv; nn += nrm
    me.from_pydata(vs, [], fs)
    me.polygons.foreach_set("material_index", idx)
    l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", [c for q in uvs for c in q])
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    me.normals_split_custom_set([norm(n) for n in nn])
    me.update()
    return ob


def export(fil, obs):
    for o in bpy.context.scene.objects:
        o.select_set(o in obs)
    sys.path.append(os.path.join(HERE, "..", "riktning"))
    import riktning
    riktning.vrid_scen(os.path.join(OUT, fil))
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, fil), use_selection=True, object_types={"MESH", "EMPTY"}, use_custom_props=True, add_leaf_bones=False,
                             bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")


bpy.ops.wm.read_factory_settings(use_empty=True)
tri = lambda g: sum(len(f[0]) - 2 for f in g.f)
mj = os.path.join(HERE, "hyllor.json")
info = json.load(open(mj)) if os.path.exists(mj) else {}
fel = 0
for namn, fn in MOD.items():
    if BARA and namn not in BARA:
        continue
    gs = [fn(0), fn(1)] + ([fn(2)] if any(k in namn for k in ("Gondol", "Vagg", "Mejeri", "Kiosk")) else [])
    M = MATT[namn.split("_")[2]]
    lo = [min(p[k] for f in gs[0].f for p in f[0]) for k in range(3)]; hi = [max(p[k] for f in gs[0].f for p in f[0]) for k in range(3)]
    ut = [round(x, 3) for x in [M[k] - lo[k] for k in range(3)] + [hi[k] - M[k + 3] for k in range(3)]]
    if max(ut) > .0125:
        fel += 1
    print("DEL", namn, "tris", [tri(g) for g in gs], "utanför måtten" if max(ut) > .0125 else "ok", ut if max(ut) > .0125 else "")
    obs = [mesh(f"{namn}_LOD{i}", g) for i, g in enumerate(gs)]
    u = mesh("UTM_" + namn, lada(namn), True); u["usage"] = "BuildingFireView"
    if RENDER:                                                             # osviktad kopia till förhandsbilderna: exporten vrider kassorna
        k = obs[0].copy(); k.data = obs[0].data.copy(); k.name = "VISA_" + namn; bpy.context.scene.collection.objects.link(k); k.hide_render = True
    export(namn + ".fbx", obs + [u])
    info[namn] = M
    for o in obs + [u]:
        bpy.data.objects.remove(o)
json.dump(info, open(mj, "w"), indent=1)
print("KLART", "FEL " + str(fel) if fel else "OK")
if RENDER:
    sys.path.insert(0, HERE)
    import hyllor_bild
    hyllor_bild.run(RENDER)
