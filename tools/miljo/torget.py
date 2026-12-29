r"""Torget i etapp 1: granitfontän, gatlykta, parksoffa, blomurna och pollare med kedja.

    blender.exe -b --factory-startup --python tools\miljo\torget.py -- <fbx-mapp> <mats.json> <ut_torget.json>
Origo i marknivå, framsidan mot +Z. Lykta, urna och fontän står lodrätt: grunden går så djupt att 15 graders lutning täcks."""
import json, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
import blom_tex  # noqa: E402
LAGE = {}


def rund_ring(r, y, h, b):
    return kurva([(r, y), (r + b * .8, y + h * .15), (r + b, y + h * .5), (r + b * .8, y + h * .85), (r, y + h)], 2)


def kula(m, x, y, z, r, mat, lods=ALL, platt=1.):
    svarv_vid(m, x, z, [[(max(1e-6, r * sin(pi * i / 10)), y - r * platt * cos(pi * i / 10)) for i in range(11)]], mat, lods)


def svarv_vid(m, x, z, delar, mat, lods=ALL, form=None):
    n0 = len(m.f)
    svarv(m, delar, mat, form or (lambda a, r, y, t: (r, y)), lods=lods)
    for i in range(n0, len(m.f)):
        P, *resten = m.f[i]
        m.f[i] = ([(p[0] + x, p[1], p[2] + z) for p in P], *resten)


def kantig(m, x, z, prof, n, mat, lods=ALL, vrid=0., inat=False):
    """Kantig svarvad kropp: n plana sidor, plana normaler."""
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = 2 * pi * i / n + vrid, 2 * pi * (i + 1) / n + vrid
            P = [(x + r * sin(v), y, z + r * cos(v)) for r, y, v in ((r0, y0, a), (r0, y0, b), (r1, y1, b), (r1, y1, a))]
            q = Vector(P[1]) - Vector(P[0]) if r0 > 1e-5 else Vector(P[2]) - Vector(P[3])
            N = (Vector(P[3]) - Vector(P[0])).cross(q).normalized() * -1
            c = Vector((sin((a + b) / 2), 0, cos((a + b) / 2)))
            if (N.dot(c) < 0) != inat:
                N = -N
            if abs(N.dot(c)) <= 1e-4:
                N = Vector((0, 1 if r1 < r0 else -1, 0))
            U = [(q.length * k / TILE, h / TILE) for k, h in ((0, y0 + r0), (1, y0 + r0), (1, y1 + r1), (0, y1 + r1))]
            if r0 < 1e-5:
                P, U = P[1:], U[1:]
            elif r1 < 1e-5:
                P, U = P[:3], U[:3]
            m.face(P, U, tuple(N), mat, lods)


def lada(m, x0, x1, y0, y1, z0, z1, gm):
    """Bara kollision."""
    m.box(x0, x1, y0, y1, z0, z1, {"*": None}, col=gm)


# ---------------------------------------------------------------- granitfontänen
def granit():
    F.VARV = (96, 56, 28)
    m = M("Fontan_Granit")
    svarv(m, [[(1.34, -1.05), (1.34, .035)]], "TorgStenVat")                                     # skuggfog: stenen ser ut att sväva en handsbredd
    vag = lambda a, r, y, t: (r * (1 + .0035 * sin(3 * a + 1) + .0025 * sin(7 * a) + .0012 * sin(23 * a + 60 * y)), y)
    svarv(m, [kurva([(1.33, .035), (1.40, .045), (1.445, .085), (1.462, .16), (1.466, .28), (1.462, .40), (1.448, .475), (1.415, .53), (1.37, .552)], 3)], "FontSten", vag)
    svarv(m, [[(1.37, .552), (1.34, .553)]], "TorgStenSlat", lambda a, r, y, t: (r + (vag(a, r, y, t)[0] - r) * (r - 1.34) / .03, y))
    svarv(m, [[(1.34, .553), (1.27, .553), (1.165, .550)], kurva([(1.165, .550), (1.156, .547), (1.152, .538)], 2), [(1.152, .538), (1.150, .43)]], "TorgStenSlat")
    svarv(m, [[(1.150, .432), (1.105, .432)], [(1.105, .43), (1.103, .520)], kurva([(1.103, .520), (1.099, .531), (1.088, .536)], 2),
              [(1.088 * (1 - i / 9) + .055 * i / 9, .536 + .020 * (1 - (1 - i / 9) ** 2)) for i in range(10)]], "TorgStenVat")
    svarv(m, [[(.055, .556), (.050, .549), (.048, .45)], [(.048, .45), (1e-6, .45)]], "TorgStenVat", lods=L01)
    svarv(m, [rund_ring(.048, .543, .014, .010)], "TorgKedja", lods=L0)
    cylkol(m, 1.34, 1.34, -1.05, .04, 16, "concrete")
    cylkol(m, 1.45, 1.45, .04, .55, 16, "concrete")
    m.build()
    # vattnet: en tunn hinna över den välvda stenen, en liten bubblande knopp i mitten och en spegel nere i springan
    m = M("Fontan_Granit_Vatten")
    m.usage = ()
    R = [1.1045, 1.098, 1.085, 1.0, .88, .74, .60, .47, .36, .27, .20, .15, .11, .08, .05, .025, 1e-6]

    def form(a, r, y, t):
        s = min(1., r / 1.088)
        h = .536 + .020 * (1 - s * s) + .0040 + .040 * math.exp(-(r / .060) ** 2) + .014 * math.exp(-(r / .15) ** 2)
        h += .0016 * sin(r * 74 + 1.7 * sin(2 * a) + .8 * sin(5 * a + 9 * r)) * min(1, r / .2) * max(0, 1 - s) ** .5 * (1 + .4 * sin(5 * a)) + .006 * math.exp(-(r / .09) ** 2) * sin(3 * a + 1)
        return r, h - (0 if r < 1.09 else .012 * (r - 1.09) / .0145 + .004)
    svarv(m, [[(1.1055, .435), (1.1055, .50), (1.1045, .522)]], "FontStrale", lambda a, r, y, t: (r + .0015 * sin(31 * a) + .001 * sin(53 * a + 90 * y), y), lods=L01)
    svarv(m, [[(r, 0) for r in R]], "FontFilm", form)
    svarv(m, [[(1.150, .452), (1.106, .452)]], "FontVatten", lods=L01)
    m.build()


# ---------------------------------------------------------------- gatlyktan
def lykta(namn, armar):
    """armar = vinklar (grader från +Z) för varje lanterna."""
    F.VARV = (32, 20, 10)
    m = M(namn)
    J, K = "TorgJarn", "TorgJarnKant"
    kantig(m, 0, 0, [(.225, -.95), (.225, .045), (.215, .06), (.19, .062)], 8, J, vrid=pi / 8)
    svarv(m, [kurva([(.19, .062), (.186, .09), (.165, .115), (.158, .15)], 3)], K)
    ra = lambda n, y0, y1, d: (lambda a, r, y, t: (r * (1 - d * abs(sin(n * a / 2)) ** 2 * min(1, max(0, (y - y0) / .03)) * min(1, max(0, (y1 - y) / .03))), y))
    svarv(m, [kurva([(.158, .15), (.150, .30), (.143, .48), (.138, .60)], 3)], J, ra(10, .17, .585, .085))
    svarv(m, [rund_ring(.134, .597, .042, .030)], K)
    svarv(m, [kurva([(.134, .639), (.108, .675), (.082, .74), (.074, .80)], 3)], J)
    svarv(m, [rund_ring(.070, .798, .026, .017)], K)
    svarv(m, [[(.068 - .018 * i / 8, .824 + 2.02 * i / 8) for i in range(9)]], J, ra(9, .85, 2.82, .13))
    svarv(m, [rund_ring(.049, 2.842, .030, .022)], K)
    svarv(m, [kurva([(.047, 2.872), (.058, 2.92), (.052, 2.98), (.038, 3.02), (.036, 3.30), (.040, 3.36)], 3)], J)
    svarv(m, [rund_ring(.036, 3.355, .024, .016)], K)
    svarv(m, [kurva([(.030, 3.378), (.046, 3.41), (.048, 3.44), (.034, 3.475), (.016, 3.50), (.013, 3.53), (.017, 3.55), (.010, 3.575), (.002, 3.60)], 3)], J)
    cylkol(m, .215, .19, -.95, .07, 8, "metal")
    cylkol(m, .16, .14, .07, .66, 8, "metal")
    cylkol(m, .075, .05, .66, 3.5, 8, "metal")
    UT, TOPP = .56, 3.36
    for i, v in enumerate(armar):
        a = math.radians(v)
        q = lambda r, y: (r * sin(a), y, r * cos(a))
        S = kurva([(.034, 2.96), (.13, 3.00), (.215, 3.12), (.25, 3.27), (.33, 3.385), (.455, 3.42), (.545, 3.385), (UT, 3.33)], 5)       # svanhals
        ror(m, [q(*p) for p in S], lambda t: .019 - .006 * t, J, kant=(10, 7, 4))
        for cx, cy, r0, s0, varv, sg in ((.150, 3.160, .077, -.17, 1.35, 1), (.392, 3.344, .066, .5, 1.30, -1)):               # snirklar
            V = [(cx + r0 * (1 - .78 * t) * cos(pi * s0 + sg * 2 * pi * varv * t), cy + r0 * (1 - .78 * t) * sin(pi * s0 + sg * 2 * pi * varv * t)) for t in (k / 26 for k in range(27))]
            ror(m, [q(*p) for p in V], lambda t: .009 - .002 * t, J, L01, (8, 5, 4))
            kula(m, *q(cx + r0 * .22 * cos(pi * s0 + sg * 2 * pi * varv), cy + r0 * .22 * sin(pi * s0 + sg * 2 * pi * varv)), .015, K, L0)
        x, _, z = q(UT, 0)
        y = TOPP - .035                                                                                        # lanternan hänger i svanhalsens spets
        svarv_vid(m, x, z, [kurva([(1e-6, y - .078), (.024, y - .070), (.030, y - .05), (.022, y - .025), (.012, y - .008), (.013, y + .01)], 3)], K)
        svarv_vid(m, x, z, [kurva([(.205, y - .245), (.200, y - .222), (.168, y - .185), (.115, y - .155), (.066, y - .128), (.045, y - .100), (.030, y - .072)], 4)], J, form=lambda b, r, h, t: (r * (1 + .035 * max(0, (r - .07) / .13) * abs(cos(3 * b))), h))
        kantig(m, x, z, [(.160, y - .244), (.206, y - .245)], 24, J, L01)
        svarv_vid(m, x, z, [rund_ring(.203, y - .256, .016, .009)], K, L01)
        kantig(m, x, z, [(.160, y - .262), (.172, y - .262), (.172, y - .244)], 6, J, vrid=pi / 6)
        T, N, YT, YN = .163, .098, y - .262, y - .565
        for k in range(6):
            b = 2 * pi * k / 6 + pi / 6
            ror(m, [(x + r * sin(b), h, z + r * cos(b)) for r, h in ((N + .003, YN - .004), ((N + T) / 2 + .003, (YN + YT) / 2), (T + .003, YT + .004))], lambda t: .0075, K, kant=(6, 4, 3))
        kantig(m, x, z, [(.055, YN - .030), (N + .006, YN - .016), (N + .012, YN - .004), (N + .010, YN + .010), (N - .006, YN + .010)], 6, J, vrid=pi / 6)
        svarv_vid(m, x, z, [kurva([(1e-6, YN - .115), (.012, YN - .108), (.016, YN - .092), (.010, YN - .076), (.022, YN - .056), (.046, YN - .036), (.058, YN - .028)], 3)], K)
        LAGE.setdefault(namn, []).append([round(x, 4), round((YT + YN) / 2, 4), round(z, 4)])
        P = [(x + r * sin(2 * pi * k / 6), h, z + r * cos(2 * pi * k / 6)) for r, h in ((.03, y - .02), (.20, YT + .003)) for k in range(6)]
        fs = [P[:6], P[6:]] + [[P[k], P[(k + 1) % 6], P[6 + (k + 1) % 6], P[6 + k]] for k in range(6)]
        m.col.append((fs, mid(P), GM["metal"]))
        lada(m, *sorted((.02 * cos(a) if abs(sin(a)) < .5 else 0, x)) if abs(sin(a)) > .5 else (-.02, .02), 3.10, 3.40, *((-.02, .02) if abs(sin(a)) > .5 else (0, z)), "metal")
    m.build()


def glas():
    """Lanternans opalglas, eget föremål med mitten i origo: går sönder och släcks för sig."""
    m = M("Gatlykta_Glas")
    T, N, H = .163, .098, .1515
    kantig(m, 0, 0, [(N, -H), (T, H)], 6, "TorgGlas", vrid=pi / 6)
    P = [[(r * sin(2 * pi * k / 6 + pi / 6), h, r * cos(2 * pi * k / 6 + pi / 6)) for k in range(6)] for r, h in ((N, -H), (T, H))]
    m.col.append(([P[0], P[1]] + [[P[0][k], P[0][(k + 1) % 6], P[1][(k + 1) % 6], P[1][k]] for k in range(6)], mid(P[0] + P[1]), GM["glass"]))
    m.build()


# ---------------------------------------------------------------- parksoffan
def ribba(m, y, z, b, t, lut, L, mat, lods=ALL):
    """Rundad ribba längs x. lut = vinkel från vågrätt (grader), + reser framkanten."""
    a = math.radians(lut)
    for l in lods:
        P = mo.rund(b, t, .0085, k=(3, 1, 1)[l]) if l < 2 else [(b / 2, t / 2), (-b / 2, t / 2), (-b / 2, -t / 2), (b / 2, -t / 2)]
        m.prism([(z + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u, v in P], -L / 2, L / 2, mat, (l,), None)


def soffa():
    m = M("Parksoffa")
    J, K, T = "TorgJarn", "TorgJarnKant", "SoffaTra"
    sits = kurva([(.245, .432), (.20, .447), (.12, .441), (.02, .424), (-.08, .412), (-.155, .418)], 6)       # (z, y)
    rygg = kurva([(-.198, .492), (-.214, .55), (-.238, .63), (-.268, .74), (-.305, .85)], 6)

    def langs(k, s):
        d = [0]
        for p, q in zip(k, k[1:]):
            d.append(d[-1] + math.dist(p, q))
        s *= d[-1]
        for i in range(len(k) - 1):
            if s <= d[i + 1] + 1e-9:
                t = (s - d[i]) / (d[i + 1] - d[i])
                p = [k[i][j] + (k[i + 1][j] - k[i][j]) * t for j in (0, 1)]
                return p, math.degrees(math.atan2(k[i + 1][1] - k[i][1], k[i + 1][0] - k[i][0]))
    for k, n, b in ((sits, 7, .052), (rygg, 6, .056)):
        for i in range(n):
            p, v = langs(k, (i + .02) / (n - 1) if i == 0 else min(1, i / (n - 1)))
            r = math.radians(v)
            nz, ny = -sin(r), cos(r)
            if k is sits:
                nz, ny = -nz, -ny
            ut = .013 if ny > 0 or k is rygg else -.013
            if k is rygg:
                nz, ny = abs(nz), abs(ny) * (1 if nz * ny > 0 else -1)
            else:
                nz, ny = (nz, ny) if ny > 0 else (-nz, -ny)
            ribba(m, p[1] + ny * abs(ut), p[0] + nz * abs(ut), b, .026, v, 1.80, T)
    for x in (-.70, .70):
        r1 = lambda t: .0165
        ut = lambda S: [(x, y, z) for z, y in S]
        ror(m, ut(kurva([(.285, -.16), (.285, .0), (.262, .10), (.215, .20), (.205, .30), (.238, .39), (.245, .415)], 4)), r1, J, kant=(10, 6, 4))
        ror(m, ut(kurva([(-.335, -.16), (-.335, .0), (-.305, .10), (-.235, .21), (-.180, .31), (-.160, .40)], 4)), r1, J, kant=(10, 6, 4))
        ror(m, ut([(z, y - .012) for z, y in sits[::2] + [sits[-1]]]), lambda t: .014, J, kant=(8, 6, 4))
        ror(m, ut([(-.16, .40)] + [(z - .010, y) for z, y in rygg[::2] + [rygg[-1]]]), lambda t: .0165 - .004 * t, J, kant=(8, 6, 4))
        ror(m, ut(kurva([(.238, .40), (.282, .47), (.295, .56), (.262, .635), (.18, .660), (.06, .652), (-.08, .645), (-.232, .648)], 4)), lambda t: .015, J, kant=(10, 6, 4))
        for cz, cy, r0, s0, varv, sg in ((.228, .565, .062, .35, 1.3, 1), (.02, .185, .115, .5, 1.4, -1), (.075, .581, .070, .5, 1.3, 1)):              # snirklar i gaveln
            V = [(cz + r0 * (1 - .75 * t) * cos(pi * s0 + sg * 2 * pi * varv * t), cy + r0 * (1 - .75 * t) * sin(pi * s0 + sg * 2 * pi * varv * t)) for t in (k / 26 for k in range(27))]
            ror(m, ut(V), lambda t: .0095 - .002 * t, J, L01, (8, 5, 4))
        ror(m, ut(kurva([(.212, .24), (.13, .285), (.02, .302), (-.09, .285), (-.200, .27)], 4)), lambda t: .011, J, kant=(8, 5, 4))
        for z in (.285, -.335):
            svarv_vid(m, x, z, [kurva([(.040, -.01), (.041, .006), (.034, .016), (.018, .022)], 2)], K, L01)
        for z, y in ((.243, .461), (-.150, .447)):
            kula(m, x, y, z, .009, K, L0, .6)
        lada(m, x - .02, x + .02, -.16, .66, -.33, .28, "metal")
    ror(m, [(-.70, .285, .02), (-.35, .292, .02), (.35, .292, .02), (.70, .285, .02)], lambda t: .009, J, kant=(8, 5, 4))
    lada(m, -.90, .90, .395, .455, -.19, .27, "wood")
    a, b = (-.185, .455), (-.31, .875)
    P = [[(x, y, z) for z, y in ((a[0] - .02, a[1]), (a[0] + .03, a[1]), (b[0] + .03, b[1]), (b[0] - .02, b[1]))] for x in (-.90, .90)]
    m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], mid(P[0] + P[1]), GM["wood"]))
    m.build()


# ---------------------------------------------------------------- blomurnan
def urna():
    F.VARV = (60, 36, 12)
    m = M("Blomurna")
    J, K, S = "FontJarn", "FontJarnKant", "FontSten"
    kantig(m, 0, 0, [(.330, -.40), (.330, .115), (.313, .135)], 4, S, vrid=pi / 4)
    kantig(m, 0, 0, [(.313, .135), (1e-6, .135)], 4, S, vrid=pi / 4)
    svarv(m, [kurva([(.178, .133), (.180, .152), (.160, .170), (.120, .185), (.078, .225), (.060, .275), (.064, .305)], 4)], J)
    svarv(m, [rund_ring(.058, .303, .028, .020)], K)
    raff = lambda a, r, y, t: (r * (1 + .055 * abs(cos(6 * a)) ** .7 * min(1, max(0, (y - .345) / .03)) * min(1, max(0, (.49 - y) / .05))), y)
    svarv(m, [kurva([(.062, .331), (.105, .345), (.170, .375), (.222, .425), (.236, .475), (.226, .520)], 5)], J, raff)
    svarv(m, [rund_ring(.222, .517, .022, .014)], K)
    svarv(m, [kurva([(.222, .539), (.214, .60), (.222, .67), (.250, .735), (.290, .775)], 4)], J)
    svarv(m, [kurva([(.290, .775), (.330, .785), (.350, .800), (.352, .818), (.334, .828), (.312, .822)], 3)], K, lambda a, r, y, t: (r + .004 * abs(cos(6 * a)) * max(0, min(1, (r - .30) / .03)), y))
    svarv(m, [kurva([(.312, .822), (.300, .806), (.287, .788), (.276, .779)], 3)], J)
    svarv(m, [[(.283, .782), (.17, .806), (.08, .818), (1e-6, .822)]], "TorgJord", lambda a, r, y, t: (r, y + .008 * sin(5 * a + 20 * r) * min(1, r / .1)))
    for sg in (-1, 1):                                                                                          # öron
        S_ = kurva([(.222, .455), (.275, .47), (.330, .53), (.345, .61), (.315, .67), (.270, .665), (.262, .625), (.285, .608)], 5)
        ror(m, [(sg * r, y, 0) for r, y in S_], lambda t: .0165 - .006 * t, J, kant=(10, 6, 4))
        kula(m, sg * .285, .608, 0, .019, K, L01)
    for k in range(12):                                                                                        # bladband runt halsen
        a = 2 * pi * k / 12
        kula(m, .219 * sin(a), .628, .219 * cos(a), .020, K, L0, 1.5)
    lada(m, -.233, .233, -.40, .135, -.233, .233, "concrete")
    cylkol(m, .17, .06, .135, .33, 8, "metal")
    cylkol(m, .10, .235, .33, .46, 10, "metal")
    cylkol(m, .235, .23, .46, .66, 10, "metal")
    cylkol(m, .24, .345, .66, .825, 10, "metal")
    m.build()


# ---------------------------------------------------------------- pollare
def pollare(namn, kedja):
    F.VARV = (32, 20, 10)
    m = M(namn)
    J, K = "TorgJarn", "TorgJarnKant"
    svarv(m, [[(.120, -.45), (.120, .030)], kurva([(.120, .030), (.116, .046), (.098, .056), (.090, .070)], 3)], J)
    svarv(m, [rund_ring(.086, .068, .026, .014)], K)
    svarv(m, [kurva([(.086, .094), (.078, .13), (.072, .30), (.067, .52), (.066, .60)], 3)], J, lambda a, r, y, t: (r * (1 - .09 * abs(sin(4 * a)) ** 2 * min(1, max(0, (y - .12) / .03)) * min(1, max(0, (.59 - y) / .03))), y))
    svarv(m, [rund_ring(.064, .598, .030, .018)], K)
    svarv(m, [kurva([(.064, .628), (.070, .66), (.070, .70), (.060, .725)], 3)], J)
    svarv(m, [rund_ring(.056, .722, .022, .014)], K)
    svarv(m, [kurva([(.050, .744), (.066, .765), (.078, .805), (.074, .850), (.050, .885), (.020, .900), (1e-6, .902)], 4)], J)
    cylkol(m, .115, .10, -.45, .06, 8, "metal")
    cylkol(m, .085, .068, .06, .62, 8, "metal")
    cylkol(m, .078, .075, .62, .90, 8, "metal")
    for sg in (-1, 1):                                                                                          # öglor åt båda håll
        V = [(sg * (.084 + .022 * cos(2 * pi * t / 12)), .682 + .022 * sin(2 * pi * t / 12), 0) for t in range(13)]
        ror(m, V, lambda t: .0062, K, L01, (8, 5, 4))
    if kedja:
        A, B, ned = .108, 2.0 - .108, .23
        y = lambda x: .664 - ned * (1 - ((2 * x - A - B) / (B - A)) ** 2)
        P, d = [], [0.]
        for i in range(401):
            x = A + (B - A) * i / 400
            P.append(Vector((x, y(x), 0)))
            if i:
                d.append(d[-1] + (P[-1] - P[-2]).length)
        n = 41
        for k in range(n):
            s = d[-1] * (k + .5) / n
            i = min(range(401), key=lambda j: abs(d[j] - s))
            t = (P[min(400, i + 1)] - P[max(0, i - 1)]).normalized()
            u = Vector((0, 0, 1)) if k % 2 else t.cross(Vector((0, 0, 1))).normalized()
            L, W = .0225, .0135
            for l, seg, kant in ((0, 14, 6), (1, 8, 4)):
                V = [P[i] + t * (cos(2 * pi * q / seg) * L + (.010 if cos(2 * pi * q / seg) > 0 else -.010)) + u * (sin(2 * pi * q / seg) * W) for q in range(seg + 1)]
                ror(m, [tuple(p) for p in V], lambda q: .0052, "TorgKedja", (l,), (kant, kant, 3))
        ror(m, [tuple(P[i]) for i in range(0, 401, 25)], lambda q: .009, "TorgKedja", (2,), (4, 4, 3))
        for i in range(0, 400, 100):                                                                            # kedjan stoppar en gående
            a, b = P[i], P[min(400, i + 100)]
            h = Vector((0, .02, 0))
            z = Vector((0, 0, .012))
            q = [[tuple(p + s1 * h + s2 * z) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)]
            m.col.append(([q[0], q[1]] + [[q[0][j], q[0][(j + 1) % 4], q[1][(j + 1) % 4], q[1][j]] for j in range(4)], mid(q[0] + q[1]), GM["metal"]))
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("granit", granit), ("lykta1", lambda: lykta("Gatlykta_01", (0,))), ("lykta2", lambda: lykta("Gatlykta_02", (90, 270))), ("glas", glas), ("soffa", soffa), ("urna", urna),
                 ("pollare", lambda: pollare("Pollare", False)), ("kedja", lambda: pollare("Pollare_Kedja", True))):
        if not VAL or n in VAL:
            f()
    Path(mo.INFO).with_name("torget_lage.json").write_text(json.dumps(LAGE), encoding="utf-8")
    mo.spara()
