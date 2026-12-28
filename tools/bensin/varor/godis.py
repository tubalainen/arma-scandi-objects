r"""Lösgodis i 3D: varje bit är klippt ur fotot av sin sort (atlasens l_*) och får egen kupad form.

BITAR: konturer i bildpunkter i en ruta om 400 x 400 (x åt höger, y nedåt). ("o", x, y, halv längd, halv bredd, grader) = oval,
("r", ...) = rundad rektangel, ("ring", x, y, yttre, inre), annars en lista med punkter. LANGD = bitens längd i meter, TJOCK = del av bredden.
"""
import math, random
from former import C, S, V, U
BITAR = {
    "hallon": [("o", 85, 88, 90, 36, -40), ("o", 234, 80, 88, 35, -18), ("o", 171, 187, 92, 37, 45), ("o", 295, 255, 88, 36, -53), ("o", 255, 158, 38, 38, 0), ("o", 85, 214, 38, 38, 0)],
    "fisk": [[(90, 200), (130, 160), (180, 147), (245, 165), (290, 170), (332, 152), (330, 182), (340, 204), (290, 195), (230, 228), (165, 238), (110, 225)],
             [(381, 248), (345, 233), (300, 243), (240, 292), (200, 318), (158, 330), (178, 350), (180, 376), (210, 346), (290, 338), (345, 303)]],
    "banan": [[(80, 112), (112, 99), (190, 112), (250, 152), (288, 212), (292, 254), (270, 265), (232, 232), (182, 178), (120, 143), (82, 134)],
              [(122, 380), (138, 352), (200, 318), (300, 300), (343, 310), (345, 333), (300, 357), (220, 390), (132, 396)],
              [(307, 74), (330, 69), (348, 110), (349, 180), (373, 270), (370, 296), (347, 287), (303, 220), (291, 150)]],
    "groda": [[(190, 101), (224, 113), (238, 147), (272, 152), (280, 185), (260, 215), (287, 250), (277, 287), (235, 282), (190, 295), (153, 282), (148, 240), (162, 210), (141, 175), (152, 148), (167, 113)],
              [(60, 24), (110, 16), (148, 33), (171, 75), (162, 118), (133, 142), (108, 200), (72, 196), (62, 158), (20, 147), (22, 117), (48, 90), (39, 52)]],
    "bil": [("r", 113, 98, 72, 39, -38), ("r", 298, 113, 73, 41, -73), ("r", 191, 191, 77, 37, 18), ("r", 236, 304, 77, 37, -15), ("r", 347, 230, 77, 40, 97)],
    "toffee": [("r", 204, 202, 66, 41, 35), ("r", 138, 275, 63, 42, 32), ("r", 283, 140, 60, 41, 35), ("r", 312, 345, 60, 38, -25)],
    "svamp": [[(58, 188), (58, 150), (92, 113), (133, 108), (142, 130), (130, 152), (166, 167), (162, 193), (138, 212), (115, 212), (100, 240), (74, 237)],
              [(168, 222), (173, 182), (210, 158), (263, 168), (289, 205), (282, 227), (249, 230), (252, 267), (217, 269), (207, 233)],
              [(231, 130), (252, 102), (264, 73), (308, 68), (318, 102), (345, 122), (337, 148), (290, 169), (237, 152)], ("o", 163, 305, 58, 52, 90)],
    "persika": [("ring", 208, 195, 84, 25), ("ring", 103, 95, 78, 25), ("ring", 115, 312, 76, 26)],
    "cola": [[(77, 68), (143, 65), (147, 140), (128, 180), (127, 228), (100, 232), (94, 180), (74, 143)], [(317, 139), (375, 143), (362, 235), (330, 295), (298, 296), (293, 284), (312, 235), (308, 180)],
             [(141, 333), (190, 331), (225, 319), (299, 321), (297, 362), (225, 362), (190, 347), (142, 348)]],
    "knapp": [("o", x, y, 29, 29, 0) for x, y in ((110, 38), (88, 102), (153, 93), (220, 93), (174, 150), (242, 153), (198, 197), (256, 222), (96, 228), (135, 273), (188, 253), (240, 285), (347, 93), (326, 157))],
    "skalle": [("o", 198, 187, 72, 49, 90), ("o", 87, 200, 60, 57, 90), ("o", 305, 210, 65, 50, 120), ("o", 172, 330, 58, 52, 0)],
    "mint": [("r", 92, 165, 49, 42, -20), ("r", 255, 120, 55, 44, 30), ("r", 198, 225, 52, 42, 28), ("r", 325, 230, 52, 42, 45), ("r", 145, 265, 45, 42, 20)],
}
LANGD = {"hallon": .046, "fisk": .058, "banan": .062, "groda": .050, "bil": .046, "toffee": .040, "svamp": .044, "persika": .044, "cola": .052, "knapp": .024, "skalle": .042, "mint": .030}
TJOCK = {"hallon": .46, "fisk": .36, "banan": .55, "groda": .42, "bil": .42, "toffee": .62, "svamp": .60, "persika": .36, "cola": .40, "knapp": .42, "skalle": .50, "mint": .52}

TATHET = {"banan": .52, "fisk": .56, "cola": .58, "hallon": .66, "knapp": .86, "mint": .80}      # avstånd mellan bitar, del av längden (avlånga tätare)


def kontur(b, n):
    if isinstance(b, list):
        return b
    k, x, y, a, h, g = b
    g = math.radians(g)
    P = []
    for q in range(n):
        e = 2 * math.pi * (q + .5) / n
        c, s = C(e), S(e)
        if k == "r":                                                          # superellips
            c, s = (math.copysign(abs(v) ** .45, v) for v in (c, s))
        P.append((x + a * c * C(g) - h * s * S(g), y + a * c * S(g) + h * s * C(g)))
    return P


def bit(m, sort, o, nor, R, l, vrid=None):
    """En godisbit i LOD l: mitten av undersidan vid o, ovansidan mot nor."""
    b = BITAR[sort][R.randrange(len(BITAR[sort]))]
    vrid = R.uniform(0, 6.3) if vrid is None else vrid
    ref = (1, 0, 0) if abs(nor[0]) < .8 else (0, 0, 1)
    kryss = lambda a, c: (a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0])
    enh = lambda a: tuple(v / math.sqrt(sum(w * w for w in a)) for v in a)
    N = enh(nor)
    t0 = enh(kryss(N, kryss(ref, N)))
    b0 = kryss(N, t0)
    X = tuple(C(vrid) * p + S(vrid) * q for p, q in zip(t0, b0))
    Y = kryss(N, X)                                                           # X, Y, N högerhänt
    i = V["l_" + sort]
    pts, uv, fac = [], [], []

    def punkt(px, py, h, tx, ty):
        """px, py i meter från mitten (py uppåt i bilden), h längs normalen, tx, ty i bildpunkter."""
        pts.append(tuple(o[k] + X[k] * px + Y[k] * py + N[k] * h for k in range(3)))
        uv.append(U(i, tx / 400, 1 - ty / 400))
        return len(pts) - 1
    if b[0] == "ring":
        _, cx, cy, ra, ri = b
        sk = LANGD[sort] / (2 * ra)
        n, H = (9, 6)[l], TJOCK[sort] * LANGD[sort]
        prof = ((1, .30), (.80, .95), (.48, .95), (ri / ra, .30)) if l == 0 else ((1, .25), (.62, 1.0), (ri / ra, .25))
        for q in range(n):
            e = 2 * math.pi * q / n
            for r, h in prof:
                punkt(sk * ra * r * C(e), sk * ra * r * S(e), H * h, cx + ra * min(r, .96) * C(e), cy - ra * min(r, .96) * S(e))
        w = len(prof)
        fac = [(q * w + k, (q + 1) % n * w + k, (q + 1) % n * w + k + 1, q * w + k + 1) for q in range(n) for k in range(w - 1)]
    else:
        K = kontur(b, (10, 6)[l])
        if l and len(K) > 8:
            K = K[::2]
        cx, cy = sum(p[0] for p in K) / len(K), sum(p[1] for p in K) / len(K)
        if sum(K[k - 1][0] * K[k][1] - K[k][0] * K[k - 1][1] for k in range(len(K))) > 0:
            K = K[::-1]                                                       # moturs sett i bilden med y uppåt
        L = max(math.dist(p, q) for p in K for q in K)
        sk = LANGD[sort] / L
        br = 2 * min(math.dist(p, (cx, cy)) for p in K) * sk
        H = TJOCK[sort] * max(br, .3 * LANGD[sort])
        prof = ((1.0, .22), (.80, .84)) if l == 0 else ((1.0, .25),)
        n = len(K)
        for r, h in prof:
            for x, y in K:
                f = min(r, .95)
                punkt((x - cx) * sk * r, (cy - y) * sk * r, H * h, cx + (x - cx) * f, cy + (y - cy) * f)
        c = punkt(0, 0, H, cx, cy)
        for k in range(len(prof) - 1):
            fac += [(k * n + q, k * n + (q + 1) % n, (k + 1) * n + (q + 1) % n, (k + 1) * n + q) for q in range(n)]
        k = len(prof) - 1
        fac += [(k * n + q, k * n + (q + 1) % n, c) for q in range(n)]
    m.add("Varor", pts, fac, uv, l)


def lada(m, x0, x1, y0, y1, z0, z1, sort, bula=.03, fram=0.):
    """Högen i en låda: fotot som botten i högen, bitar tätt ovanpå. y0 = höjd vid framkanten z1, y1 vid bakkanten z0. fram = höjd på synlig framsida."""
    i = V["l_" + sort]
    R = m.R
    Yy = lambda u, v: y0 + (y1 - y0) * v + bula * S(math.pi * u) * S(math.pi * v)
    for l, (a, b) in enumerate(((6, 6), (4, 4), (1, 1))):
        P, T = [], []
        for j in range(b + 1):
            for k in range(a + 1):
                u, v = k / a, j / b
                P.append((x0 + (x1 - x0) * u, Yy(u, v) - (.012 if l < 2 else 0), z1 + (z0 - z1) * v))
                T.append(U(i, .04 + .92 * (1 - abs(1 - 2 * u)) if l < 2 else u, .04 + .92 * (1 - abs(1 - 2 * v)) if l < 2 else v))
        c = a + 1
        m.add("Varor", P, [(j * c + k, j * c + k + 1, (j + 1) * c + k + 1, (j + 1) * c + k) for j in range(b) for k in range(a)], T, l)
        if fram:
            m.add("Varor", [(x0, y0 - fram, z1 - .012), (x1, y0 - fram, z1 - .012), (x1, y0 - .006, z1 - .012), (x0, y0 - .006, z1 - .012)], [(0, 1, 2, 3)], [U(i, 0, 0), U(i, 1, 0), U(i, 1, .5), U(i, 0, .5)], l)
    d = LANGD[sort] * TATHET.get(sort, .74)
    nx, nz = max(3, round((x1 - x0) / d)), max(4, round((z1 - z0) / d))
    lut = math.atan2(y1 - y0, z1 - z0)
    for j in range(nz):
        for k in range(nx + j % 2):
            u = min(.95, max(.05, (k + .5 - .5 * (j % 2)) / nx + R.uniform(-.25, .25) / nx))
            v = min(.96, max(.04, (j + .5 + R.uniform(-.25, .25)) / nz))
            o = (x0 + (x1 - x0) * u, Yy(u, v) - .010 + R.uniform(0, .008), z1 + (z0 - z1) * v)
            t = (R.uniform(-.45, .45), R.uniform(-.45, .45))
            nor = (t[0], C(lut), S(lut) + t[1])
            vr, fro = R.uniform(0, 6.3), R.random()
            for l in (0, 1):
                bit(m, sort, o, nor, random.Random(fro), l, vr)
    if fram:
        for r in range(max(1, int(fram / d))):
            for k in range(nx):
                o = (x0 + (x1 - x0) * (k + .5 + R.uniform(-.15, .15)) / nx, y0 - .012 - (r + .5) * d + R.uniform(-.004, .004), z1 - .014)
                nor, vr, fro = (R.uniform(-.25, .25), R.uniform(-.25, .25), 1), R.uniform(0, 6.3), R.random()
                for l in (0, 1):
                    bit(m, sort, o, nor, random.Random(fro), l, vr)


def burk(m, x, y, z, r, h, sort):
    """Bitar mot glaset i en rund burk, och en kupad hög överst."""
    R = m.R
    d = LANGD[sort] * .80
    n, rader = max(6, int(2 * math.pi * r / d)), max(2, int(h / d))
    for a in range(rader):
        for q in range(n):
            e = 2 * math.pi * (q + .5 * (a % 2)) / n + R.uniform(-.1, .1)
            nor = (S(e) + R.uniform(-.2, .2), R.uniform(-.25, .25), C(e) + R.uniform(-.2, .2))
            bit(m, sort, (x + (r - .015) * S(e), y + (a + .5) * h / rader, z + (r - .015) * C(e)), nor, R, 0)
    for k in range(9):
        e, q = 2 * math.pi * k / 7, r * .62 if k < 7 else r * .15
        bit(m, sort, (x + q * S(e), y + h - .004 + (.010 if k >= 7 else 0), z + q * C(e)), (R.uniform(-.4, .4), 1, R.uniform(-.4, .4)), R, 0)
