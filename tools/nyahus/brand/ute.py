r"""Brandstationens utsida: tornets plåt, skyltar, portblad och tillbyggd vagnhall. Husets koordinater: x, y = husets z, z = höjd."""
from form import *  # noqa: F401,F403
import form
import bmesh, random
import numpy as np
from pathlib import Path
R_, S_, K_ = "platrod", "platsvart", "farg:"
TORN = (-2.60, 2.20, 2.79, 7.59, 9.65)                                              # x0 x1 z0 z1 topp, uppmätt
FT = [(-.65, .27, 4.23, 5.66), (-.65, .27, 7.23, 8.67)]                             # tornets fönster i fronten
AX0, AX1, AZ0, AZ1, AH = -13.75, -8.13, -7.20, 4.30, 4.95                          # tillbyggets yttermått och höjd
PORT = (-13.10, -8.80, 0.05, 4.10)                                                  # öppning, samma mått som spelets portkarm behöver


def plat(s0, s1, bot, topp, hal=(), mat=R_, B=.18):
    """Trapetsplåt i planet y = 0, utåt +y. bot = höjd eller lista [(till s, höjd)]. hal = [(a, b, z0, z1)]."""
    bt = bot if isinstance(bot, list) else [(s1, bot)]
    S = sorted({s0, s1, *(v for h in hal for v in h[:2]), *(b[0] for b in bt)})
    zb = lambda s: next(h for t, h in bt if s <= t + 1e-6)

    def fria(a, b):
        t = [(zb((a + b) / 2), topp)]
        for h in sorted((h for h in hal if h[0] < (a + b) / 2 < h[1]), key=lambda h: h[2]):
            t[-1:] = [(t[-1][0], h[2]), (h[3], topp)]
        return [q for q in t if q[1] > q[0] + .01]
    X = T[-1]
    for a, b in zip(S, S[1:]):
        for p, q in fria(a, b):
            P = [Vector((a, .020, p)), Vector((b, .020, p)), Vector((b, .020, q)), Vector((a, .020, q))]
            form.MOD.f.append(([E(X @ v) for v in P], [(v.x, v.z) for v in P], E(X.to_3x3() @ Vector((0, 1, 0))), mat, (form.LOD,), None))
    if form.LOD < 2:
        n = round((s1 - s0) / B)
        for i in range(n):
            s = s0 + (i + .5) * (s1 - s0) / n
            for p, q in fria(s - .001, s + .001):
                w = .05
                for (x0, y0), (x1, y1) in (((s - w, .020), (s - w + .02, .045)), ((s - w + .02, .045), (s + w - .02, .045)), ((s + w - .02, .045), (s + w, .020))):
                    N = Vector((y0 - y1, x1 - x0, 0)).normalized(); P = [(x0, y0, p), (x1, y1, p), (x1, y1, q), (x0, y0, q)]
                    ruta(P, [(v[0], v[2]) for v in P], mat, N)


def omfattning(a, b, z0, z1, mat=S_, w=.09, ut=.075, bleck=True):
    for x0, x1 in ((a - w, a), (b, b + w)): lada(x0, x1, -.10, ut, z0, z1, mat, .003, adr=2)
    lada(a - w - .001, b + w + .001, -.10, ut + .004, z1, z1 + w, mat, .003, adr=0)
    if bleck:
        with at(0, 0, z0 - .02, rx=-6): lada(a - w - .02, b + w + .02, -.12, ut + .05, 0, .02, mat, .002)


def vagglampa(x, y, z):
    with at(x, y, z):
        lada(-.05, .05, 0, .03, -.07, .07, S_, .004); ror([(0, .02, .03), (0, .16, .07), (0, .25, .03)], .014, S_, 10, .05); svarv([(.028, .03), (.05, .02), (.125, -.06), (.120, -.063), (.04, .005)], S_, 20, 60, x=0, y=.25, tat=False); klump(0, .25, -.035, .04, .04, .045, K_ + "creme")


def fasad():
    x0, x1, y0, y1, H = TORN
    with at(0, y1, 0, rz=0):
        with at(0, 0, 0, rz=0):
            plat(x0 - .02, x1 + .02, 3.72, H + .01, FT)
        for h in FT: omfattning(*h)
        lada(x0 - .066, x1 + .066, -.02, .066, 3.657, 3.733, S_, .004, adr=0)                # droppbleck mot teglet
    for sx, x in ((1, x1), (-1, x0)):
        with at(x, 0, 0, rz=-90 if sx > 0 else 90):
            s = (lambda v: -v) if sx > 0 else (lambda v: v)
            a, b = sorted((s(y0), s(y1))); m = s(4.66)
            plat(a, b, [(m, 3.72), (b, 4.62)] if sx > 0 else [(m, 4.62), (b, 3.72)], H + .01)
            q = sorted((s(4.66), s(y1))); lada(q[0] + (.021 if sx > 0 else 0), q[1] - (0 if sx > 0 else .021), -.02, .0655, 3.66, 3.73, S_, .004, adr=0)
    with at(0, y0, 0, rz=180): plat(-x1, -x0, 4.90, H + .01)
    for x, sx in ((x0, -1), (x1, 1)):                                                   # hörnbeslag
        for y, sy, b in ((y0, -1, 4.62), (y1, 1, 3.66)):
            a = sorted((x - sx * .07, x + sx * .053)); c = sorted((y + sy * .049, y + sy * .062)); lada(*a, *c, b, H, S_, .001, adr=2)
            a = sorted((x + sx * .046, x + sx * .0579)); c = sorted((y - sy * .07, y + sy * .0579)); lada(*a, *c, b, H, S_, .001, adr=2)
    for a in ((x0 - .09, x1 + .09, y1 - .10, y1 + .09), (x0 - .09, x1 + .09, y0 - .09, y0 + .10), (x0 - .0895, x0 + .10, y0 + .1, y1 - .1), (x1 - .10, x1 + .0895, y0 + .1, y1 - .1)): lada(*a, H - .06, H + .035, S_, .006)
    B_ = "betong"                                                                          # sockel: täcker spelets lappade nederkant
    for q in ((x0 - .03, -1.72, y1 - .02, y1 + .03), (1.32, x1 + .03, y1 - .02, y1 + .03), (x0 - .03, x0 + .02, 4.60, y1 - .02), (x1 - .02, x1 + .03, 4.60, y1 - .02), (x1 + .03, 7.53, 4.58, 4.67), (7.47, 7.53, -7.59, 4.58), (-7.93, -1.0, -7.59, -7.53), (.60, 7.47, -7.59, -7.53), (-7.93, -7.62, 4.58, 4.67), (-2.68, x0 - .03, 4.58, 4.67)): lada(*q, -4.40, .34, B_, .006, adr=0 if q[1] - q[0] > q[3] - q[2] else 1)
    lada(-7.41, -2.90, 4.30, 4.72, -4.40, .044, "betong", .008, adr=0)                          # tröskel i gamla porten
    # skylt och märke på teglet över torndörrarna
    with at(0, y1, 0):
        lada(-1.42, 2.02, .03, .065, 2.93, 3.41, S_, .004); bild("skylt", .30, .0675, 3.17, 3.38, .4732)
        for x in (-1.2, .3, 1.8): lada(x - .03, x + .03, .0, .03, 2.96, 3.38, "stal", .001)
        platta_rund("marke", -1.95, .035, 3.17, .43)
        for x in (-1.95, 2.05): vagglampa(x, .0, 3.52) if x > 0 else None
        lada(1.52, 1.94, .003, .017, 1.35, 1.65, "stal", .003); bild("utryck", 1.73, .0195, 1.5, .41, .2795)
    with at(0, 4.64, 0):                                                                 # portens omfattning
        for a, b in ((-7.62, -7.41), (-2.87, -2.68)): lada(a, b, .0, .035, .06, 4.08, S_, .004, adr=2)
        lada(-7.62, -2.68, .0, .036, 4.08, 4.20, S_, .004, adr=0); platta_nr(1, -5.14, 4.085, .17)
        for h in ((3.24, 4.18, 1.23, 2.68), (5.22, 6.16, 1.23, 2.68)): omfattning(*h, w=.07, ut=.035)
    with at(7.50, 0, 0, rz=-90):
        for a, b, c, d in ((-6.42, -4.90, 1.91, 2.69), (-3.02, -2.10, 1.23, 2.69), (-1.54, -.60, 1.23, 2.69), (2.38, 3.30, 1.23, 2.69)): omfattning(-b, -a, c, d, w=.07, ut=.035)
    with at(0, -7.56, 0, rz=180):
        for a, b, c, d in ((-7.29, -5.32, 2.63, 3.41), (-4.80, -2.83, 2.63, 3.41)): omfattning(-b, -a, c, d, w=.07, ut=.035)
        lada(-1.15, 1.55, .0, 1.05, 2.86, 2.93, S_, .01); [ror([(x, .01, 2.35), (x, .95, 2.86)], .018, S_, 8) for x in (-1.0, 1.4)]; vagglampa(1.25, 0, 2.45)
        lada(-1.52, -1.22, .0, .012, 1.45, 1.75, "stal", .002); bild("marke_ruta", -1.37, .0145, 1.6, .28, .28)
    svarv([(.24, -.70), (.24, -.02), (.20, .03), (0, .035)], "betong", 20, 50, 6.6, 9.2)                                 # flaggstångens fundament
    # rak takfot på baksidan utanför den gamla vågiga: takfotsbräda, undersida och hängränna
    lada(-7.92, 7.60, -7.90, -7.50, 4.075, 4.10, S_, .003, adr=0); lada(-7.93, 7.62, -7.935, -7.895, 4.07, 4.43, S_, .004, adr=0); ror([(-8.02, -7.965, 4.44), (7.74, -7.965, 4.44)], .078, S_, 14); [lada(x - .012, x + .012, -8.052, -7.93, 4.37, 4.385, S_, .001) for x in [-7.4 + k * 1.05 for k in range(15)]]
    if form.LOD == 0:                                                                    # svag jordstänk på teglet ovanför sockeln
        for q, a, b in ((180, -7.40, 7.85), (-90, -4.5, 7.5)):
            with at(0, -7.56, 0, rz=180) if q == 180 else at(7.50, 0, 0, rz=-90):
                s = a
    if form.LOD == 0:
        for k in ((x0 - .05, x1 + .05, y1, y1 + .05, 3.66, 4.23), (x0 - .05, x1 + .05, y1, y1 + .05, 5.66, 7.23), (x0 - .05, x1 + .05, y1, y1 + .05, 8.67, H), (x0 - .05, -.65, y1, y1 + .05, 4.23, 8.67), (.27, x1 + .05, y1, y1 + .05, 4.23, 8.67),
                  (x0 - .05, x0, y0, y1, 4.62, H), (x1, x1 + .05, y0, y1, 4.62, H), (x0 - .05, x1 + .05, y0 - .05, y0, 4.9, H), (-1.55, 1.15, -8.61, -7.56, 2.86, 2.93)): kol(*k, "metal")


def platta_rund(namn, x, y, z, r, n=40):
    """Rund skylt med bild, framsidan mot +y."""
    with at(x, y, z, rx=-90): svarv([(r - .004, 0), (r, .004), (r, .022), (r - .004, .026)], S_, n)
    a, b, c, d = form.R[namn]; n = form.nn(n, 12); P = [(x + r * .985 * cos(2 * pi * i / n), y + .0275, z + r * .985 * sin(2 * pi * i / n)) for i in range(n)]
    uv = lambda p: ((a + c) / 2 - (p[0] - x) / r / 2 * (c - a) * .995, (b + d) / 2 + (p[2] - z) / r / 2 * (d - b) * .995)
    for i in range(1, n - 1): Q = [P[0], P[i], P[i + 1]]; ruta(Q, [uv(p) for p in Q], "grafik", (0, 1, 0))


def port(sida):
    """Slagportsblad 2,15 x 3,9 m, röd plåt på ram, glasade fält upptill. Gångjärnet i x = 0, utsidan mot +y ('h') eller -y ('v')."""
    W, H = 2.150, 3.900
    with at(0, 0, 0, rz=0):
        s = 1 if sida == "h" else -1
        y0, y1 = sorted((s * -.032, s * .032))
        st = [0, .11, .75, .79, 1.40, 1.44, 2.04, W]; Z = [.01, .16, 1.20, 1.28, 2.24, 2.32, 2.98, 3.03, 3.72, H - .003]
        for a, b in ((st[0], st[1]), (st[6], st[7])): lada(a, b, y0, y1, Z[0], Z[9], R_, .004, adr=2)
        for a, b in ((Z[0], Z[1]), (Z[2], Z[3]), (Z[4], Z[5]), (Z[6], Z[7]), (Z[8], Z[9])): lada(st[1] - .003, st[6] + .003, y0 + .003, y1 - .003, a, b, R_, .004, adr=0)
        for a, b in ((st[2], st[3]), (st[4], st[5])): lada(a, b, y0 + .011, y1 - .011, Z[1] - .004, Z[8] + .004, R_, .003, adr=2)
        for i, j in ((1, 2), (3, 4)):                                                       # isolerade plåtfält med pressade fyllningar
            for a, b in ((1, 2), (3, 4), (5, 6)):
                u0, u1, v0, v1 = st[a], st[b], Z[i], Z[j]; lada(u0 - .01, u1 + .01, -.014, .014, v0 - .01, v1 + .01, R_, 0)
                lada(u0 + .07, u1 - .07, -.021, .021, v0 + .08, v1 - .08, R_, .007)
        for i, j in ((5, 6), (7, 8)):
            for a, b in ((1, 2), (3, 4), (5, 6)):
                u0, u1, v0, v1 = st[a], st[b], Z[i], Z[j]
                P = [(u0, 0, v0), (u1, 0, v0), (u1, 0, v1), (u0, 0, v1)]
                for t in (1, -1): ruta([(p[0], t * .004, p[2]) for p in P], [(0, 0), (1, 0), (1, 1), (0, 1)], "glas", (0, t, 0))
                if form.LOD < 2:
                    for q in ((u0, u0 + .018, v0, v1, .018), (u1 - .018, u1, v0, v1, .018), (u0 + .012, u1 - .012, v0, v0 + .018, .014), (u0 + .012, u1 - .012, v1 - .018, v1, .014)): lada(q[0], q[1], -q[4], q[4], q[2], q[3], S_, .002)
        if form.LOD < 2:
            for z in (.45, 1.9, 3.4): lada(-.02, .30, *sorted((s * .032, s * .040)), z - .04, z + .04, S_, .003); cyl(-.012, s * .03, z - .07, z + .07, .016, S_, 12)
            for t in (1, -1): ror([(W - .055, t * .030, 1.0), (W - .055, t * .085, 1.0), (W - .055, t * .085, 1.32), (W - .055, t * .030, 1.32)], .011, "stal", 10, .025)
            lada(W - .10, W - .01, -.04, .04, 1.45, 1.57, "stal", .004); lada(.004, W - .004, y0 - .004, y1 + .004, 0, .05, "gummi", .002)
            lada(.13, .33, *sorted((s * .033, s * .036)), .22, .30, K_ + "gul", 0) if sida == "x" else None
    kol(0, W, -.035, .035, 0, H, "metal")


def tillbygge():
    """Andra vagnhallen: gult tegel på betongsockel, svart plåttak. Portkarm och blad är egna delar (spelets dörrar med våra blad)."""
    x0, x1, y0, y1, H = AX0, AX1, AZ0, AZ1, AH
    t, b, (a0, a1, _, ph) = .30, -4.40, PORT
    tegel = lambda *q, f=.004: lada(*q, "tegel", f, adr=0)
    tegel(x0, x0 + t, y0, y1, .35, H), tegel(x1 - .20, x1, y0 + .001, y1 - .001, .35, H)
    fo = [(-12.3, -10.9), (-10.5, -9.1)]                                                     # bakre fönster
    tegel(x0 + t, fo[0][0], y0 + .002, y0 + t, .35, H), tegel(fo[0][1], fo[1][0], y0 + .002, y0 + t, .35, H), tegel(fo[1][1], x1 - .2, y0 + .002, y0 + t, .35, H)
    for a, c in fo: tegel(a, c, y0 + .002, y0 + t, .35, 2.60), tegel(a, c, y0 + .002, y0 + t, 3.40, H)
    tegel(x0 + t, a0, y1 - t, y1 - .002, .35, H), tegel(a1, x1 - .2, y1 - t, y1 - .002, .35, H), tegel(a0, a1, y1 - t, y1 - .002, ph + .02, H)
    for q in ((x0 - .02, x0 + t, y0 - .02, y1 + .02), (x1 - .2, x1 + .012, y0 - .02, y1 + .02), (x0 + t, x1 - .2, y0 - .021, y0 + t), (x0 + t, a0, y1 - t, y1 + .021), (a1, x1 - .2, y1 - t, y1 + .021)): lada(*q, b, .35, "betong", .006, adr=0)
    lada(a0 - .01, a1 + .01, y1 - t, y1 + .019, b, .035, "betong", .004, adr=0); lada(x0 + .1, x1 - .1, y0 + .1, y1 - .12, -.35, .048, "betong", .0, adr=1)
    BR, i, V0, V1 = 1.38, .012, (lambda p: (p[0] / 2, p[2] / 2)), (lambda p: (p[1] / 2, p[2] / 2))        # invändig puts, samma mönster över alla skarvar
    for q in ((x0 + t - .01, x0 + t + i, y0 + t - .01, y1 - t + .01), (x1 - .2 - i, x1 - .19, y0 + t - .01, y1 - t + .01)): s = .005 if q[0] < -13 else 0; lada(*q, .05, 4.625, "tputs", 0, adr=1, uv=V1); lada(q[0] - .005 + s, q[1] + s, q[2], q[3], .05, BR, "tband", 0, adr=1, uv=V1)
    for a, c, z0, z1 in ((x0 + t + .004, fo[0][0], .05, 4.625), (fo[0][1], fo[1][0], .05, 4.625), (fo[1][1], x1 - .204, .05, 4.625), (*fo[0], .05, 2.6), (*fo[1], .05, 2.6), (*fo[0], 3.4, 4.625), (*fo[1], 3.4, 4.625)): lada(a, c, y0 + t, y0 + t + i, z0, z1, "tputs", 0, adr=0, uv=V0)
    lada(x0 + t + .004, x1 - .204, y0 + t, y0 + t + i + .005, .05, BR, "tband", 0, adr=0, uv=V0)
    for a, c, z0 in ((x0 + t + .004, a0, .05), (a1, x1 - .204, .05), (a0, a1, ph + .02)): lada(a, c, y1 - t - i, y1 - t, z0, 4.625, "tputs", 0, adr=0, uv=V0); z0 < BR and lada(a, c, y1 - t - i - .005, y1 - t, z0, BR, "tband", 0, adr=0, uv=V0)
    for a, c in fo:
        with at(0, y0 + .01, 0, rz=180):
            omfattning(-c + .012, -a - .012, 2.605, 3.395, w=.07, ut=.035); lada(-c, -a, -.20, -.15, 2.60, 2.65, "malat_ljus", .002), lada(-c, -a, -.20, -.15, 3.35, 3.40, "malat_ljus", .002)
            for k in range(4): x = -c + k * (c - a - .05) / 3; lada(x, x + .05, -.199, -.151, 2.65, 3.35, "malat_ljus", .002, adr=2)
            for s in (1, -1): P = [(-c, -.175 + s * .003, 2.62), (-a, -.175 + s * .003, 2.62), (-a, -.175 + s * .003, 3.38), (-c, -.175 + s * .003, 3.38)]; ruta(P, [(0, 0), (1, 0), (1, 1), (0, 1)], "glas", (0, s, 0))
    # tak: svagt lutande plåt bakom en krönplåt, takstolar inne
    lada(x0 + .2, x1 - .1, y0 + .2, y1 - .2, 4.62, 4.70, "tputs", 0); lada(x0 + .1, x1 - .05, y0 + .1, y1 - .1, 4.72, 4.86, S_, .004)
    for n in range(12 if form.LOD < 2 else 0): x = x0 + .4 + n * (x1 - x0 - .7) / 11; lada(x - .012, x + .012, y0 + .15, y1 - .15, 4.86, 4.885, S_, .001)
    for q in ((x0 - .045, x0 + .33, y0 - .045, y1 + .045), (x1 - .23, x1 + .015, y0 - .045, y1 + .045), (x0 + .33, x1 - .23, y1 - .33, y1 + .0449), (x0 + .33, x1 - .23, y0 - .0449, y0 + .33)): lada(*q, H, H + .05, S_, .005)
    for q in ((x0 - .038, x0 - .004, y0 - .038, y1 + .038), (x0 - .004, x1 + .01, y1 + .004, y1 + .038), (x0 - .004, x1 + .01, y0 - .038, y0 - .004)): lada(*q, H - .42, H, R_, .003, adr=0)           # rött plåtband
    for k in range(4): y = y0 + 1.6 + k * 2.75; lada(x0 + t - .03, x1 - .17, y - .09, y + .09, 4.36, 4.62, "malat_gra", .006, adr=0)
    # fogen mot det gamla huset
    for y, s in ((y1 - .16, 1), (y0 + .06, -1)): lada(x1 - .001, -7.89, y, y + .06, .0, 4.12, S_, .002, adr=2)
    lada(x1 - .001, -7.89, y0 + .07, y1 - .11, 4.02, 4.10, S_, .002)
    with at(0, y1, 0):
        for a, c in ((a0 - .20, a0 + .005), (a1 - .005, a1 + .20)): lada(a, c, -.05, .035, .06, ph + .02, S_, .004, adr=2)
        lada(a0 - .20, a1 + .20, -.05, .036, ph + .02, ph + .14, S_, .004, adr=0)
        platta_nr(2, (a0 + a1) / 2, 4.085, .17); vagglampa(a0 + .55, .0, 4.46)
    for x in (x0 + .16,):                                                                       # stuprör
        ror([(x, y1 + .07, 4.6), (x, y1 + .07, .32), (x, y1 + .17, .22)], .04, S_, 12, .05); lada(x - .1, x + .1, y1 + .04, y1 + .14, 4.56, 4.74, S_, .01)
    platta_ramp((a0 + a1) / 2, y1 + .02)
    if form.LOD == 0:
        for q in ((x0, x0 + t + i, y0, y1, b, H), (x1 - .2 - i, x1, y0, y1, b, H), (x0 + t, a0, y1 - t - i, y1, b, H), (a1, x1 - .2, y1 - t - i, y1, b, H), (a0, a1, y1 - t - i, y1, ph + .02, H), (x0 + t, fo[0][0], y0, y0 + t + i, b, H), (fo[0][1], fo[1][0], y0, y0 + t + i, b, H), (fo[1][1], x1 - .2, y0, y0 + t + i, b, H)): kol(*q, "concrete")
        for a, c in fo: kol(a, c, y0, y0 + t + i, b, 2.6, "concrete"), kol(a, c, y0, y0 + t + i, 3.4, H, "concrete")
        kol(x0, x1, y0, y1, -.5, .048, "concrete"), kol(x0, x1, y0, y1, 4.62, 4.9, "metal")


def platta_nr(n, x, z, w=.32):
    lada(x - w / 2 - .01, x + w / 2 + .01, .002, .046, z - w / 2 - .01, z + w / 2 + .01, "stal", .003); bild(f"nr{n}", x, .0485, z, w, w)


def platta_ramp(xm, y, w=4.7, L=1.0, d=.45):
    """Kort betongramp framför porten, från golvet ner till marken."""
    kon = [(0, -d), (L, -d), (L, -.05), (0, .035)]
    with at(xm, y, 0): profil(kon, -w / 2, w / 2, "btrapp", .02, adr=0)
    if form.LOD == 0:
        q = [E(T[-1] @ Vector((xm + s * w / 2, y + a, b))) for s in (-1, 1) for a, b in kon]
        form.MOD.col.append(([[q[i] for i in f] for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))], [sum(p[i] for p in q) / 8 for i in range(3)], GM["concrete"]))


def gavel():
    """Rött på spelets gavlar: samma trianglar som i huset, 12 mm utanför. I Blender målas de direkt i hela.py."""
    d = np.load(next((Path(__file__).resolve().parents[3] / ".tmp/nyahus/mesh").glob("FireStation_E_01_bba521.npz"))); mm = [m[0] for m in __import__("json").loads(str(d["mats"]))]
    V = d["P"][d["F"][d["M"] == next(i for i, m in enumerate(mm) if "external_details" in m)]]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; c = V.mean(1)
    for s, x in ((1, 7.53), (-1, -7.925)):
        for tri in V[(n[:, 0] * s > .98) & (abs(c[:, 0] - x) < .03) & (c[:, 1] > 4.1) & (c[:, 1] < 6.8)]:
            form.MOD.fardiga.append(([(float(p[0]) + s * .012, float(p[1]), float(p[2])) for p in tri], [(float(p[2]), float(p[1])) for p in tri], (s, 0, 0), MN(R_), (form.LOD,), [(s, 0, 0)] * 3))


def ruin_till():
    """Tillbyggnaden efter rivning: grund, golv och trasiga murstumpar i samma gula tegel. Spelets ruin täcker bara det gamla huset."""
    x0, x1, y0, y1, r = AX0, AX1, AZ0, AZ1, random.Random(19)
    def mur(L, h, t):
        P, y = [], 0.
        while y < L: P.append((y, h(y / L) + r.uniform(-.16, .16))); y += r.uniform(.16, .52)
        P.append((L, h(1)))
        P = [q for a, b in zip(P, P[1:]) for q in (a, (b[0] - .012, a[1]))] + [P[-1]]                                     # trappsteg som i brutet tegel
        profil([(0, .30), (L, .30)] + P[::-1], 0, t, "tegel", .0, adr=0); lada(-.01, t + .01, -.006, L + .006, -4.4, .32, "betong", .006, adr=0)
    with at(x0, y0, 0): mur(y1 - y0, lambda u: 2.5 - 2.0 * u, .30)
    with at(x0 + .30, y0 + .30, 0, rz=-90): mur(x1 - x0 - .3, lambda u: 2.3 - 1.2 * abs(u - .3) * 2, .30)
    with at(x0 + .30, y1, 0, rz=-90): mur(.36, lambda u: .8, .30)
    with at(-8.8, y1, 0, rz=-90): mur(.5, lambda u: 1.5, .30)
    lada(x0 + .1, x1 - .1, y0 + .1, y1 - .1, -.35, .048, "betong", 0, adr=0); platta_ramp((PORT[0] + PORT[1]) / 2, y1 + .02)
    if form.LOD == 0: kol(x0, x1, y0, y1, -.5, .048, "concrete"), kol(x0, x0 + .3, y0, y0 + 6, -.5, 1.4, "concrete"), kol(x0, x1, y0, y0 + .3, -.5, 1.2, "concrete")


UTE = {"Gavel": (gavel,), "Ruin_Till": (ruin_till,), "Fasad": (fasad,), "Tillbygge": (tillbygge,), "Port_H": (port, "h"), "Port_V": (port, "v")}
