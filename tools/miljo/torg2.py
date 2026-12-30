r"""Torget i etapp 2: torgstånd med varor, torgklocka på stolpe, cykelställ med cyklar.

    blender.exe -b --factory-startup --python tools\miljo\torg2.py -- <fbx-mapp> <mats.json> <ut_torg2.json> [namn...]
Origo i marknivå, framsidan mot +Z. Ben och stolpar går djupt så att de täcker lutande mark."""
import bpy, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, sin, cos, pi, Vector, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
from torget import kula, svarv_vid, kantig, lada, rund_ring  # noqa: E402
from vaxter import knol  # noqa: E402
from stadspark import lodrat, kloss  # noqa: E402
from vara_tex import uv as vuv_torg  # noqa: E402
import by_tex  # noqa: E402
L12, L2 = (1, 2), (2,)
TR, TRL, ST = "TorgTra", "LadTra", "TorgZink"


def flytta(m, n0, c, lut=0., vrid=0.):
    """Ytorna från n0 lutas kring x (framkanten ned) och flyttas till c."""
    a, b = (cos(lut), sin(lut)), (cos(vrid), sin(vrid))

    def T(p, o=(0, 0, 0)):
        x, y, z = p
        y, z = y * a[0] - z * a[1], y * a[1] + z * a[0]
        x, z = x * b[0] + z * b[1], -x * b[1] + z * b[0]
        return x + o[0], y + o[1], z + o[2]
    for i in range(n0, len(m.f)):
        P, uv, n, mat, lods, sm = m.f[i]
        m.f[i] = ([T(p, c) for p in P], uv, T(n), mat, lods, [T(q) for q in sm] if sm else sm)


def delat(m, n0):
    """Delar fyrhörningar i trianglar längs samma diagonal på båda sidor av tunn väv. Annars delar motorn dem olika och insidan sticker ut genom utsidan."""
    ut = []
    for f in m.f[n0:]:
        P, uv, n, mat, lods, sm = f
        if len(P) != 4:
            ut.append(f)
            continue
        k = min(range(4), key=lambda i: P[i])
        for t in ((k, (k + 1) % 4, (k + 2) % 4), (k, (k + 2) % 4, (k + 3) % 4)):
            ut.append(([P[i] for i in t], [uv[i] for i in t], n, mat, lods, [sm[i] for i in t] if sm else sm))
    m.f[n0:] = ut


VARA = "TorgVara"
vuv = lambda r, u, v: (by_tex.uv if r in by_tex.REG else vuv_torg)(r, u, v)      # två egna texturer: torgets varor och byns
vmat = lambda r: "ByVara" if r in by_tex.REG else VARA


def nat(m, G, ruta, l, sg=0, mitt=None, T=None, slut=False, hog=(1, 1)):
    """Rutnät G[j][i] med mjuka normaler i den egna texturen. slut: sista spalten är samma som den första. sg = 0: normalen bort från mitt. T(j, i) ger (u, v), annars hela rutan."""
    J, I = len(G), len(G[0])
    V = [[Vector(p) for p in r] for r in G]
    T = T or (lambda j, i: (i / (I - 1), j / (J - 1)))
    N = []
    for j in range(J):
        rad = []
        for i in range(I):
            i0, i1 = ((i - 1) % (I - 1), (i % (I - 1)) + 1) if slut else (max(i - 1, 0), min(i + 1, I - 1))
            a, b = V[j][i1] - V[j][i0], V[min(j + 1, J - 1)][i] - V[max(j - 1, 0)][i]
            n = a.cross(b)
            if n.length < 1e-10:                                            # polen: följ kroppens mitt eller grannraden
                n = (V[j][i] - Vector(mitt)) if mitt is not None else (V[min(j + 1, J - 1)][i1] - V[min(j + 1, J - 1)][i0]).cross(V[min(j + 1, J - 1)][i] - V[max(j - 1, 0)][i])
                n = n * (sg or 1)
            elif sg == 0:
                n = n if n.dot(V[j][i] - Vector(mitt)) > 0 else -n
            else:
                n = n * sg
            rad.append(n.normalized() if n.length > 1e-12 else Vector((0, 1, 0)))
        N.append(rad)
    for j in range(J - 1):
        for i in range(I - 1):
            P, U, S = [], [], []
            u0 = T(j, i)
            for a, b in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)):
                if any((V[a][b] - x).length < 1e-6 for x in P):
                    continue
                t = T(a, b)
                if t[0] < u0[0] - .5:                                       # vävens ruta börjar om här
                    t = (1., t[1])
                P.append(V[a][b]), U.append(vuv(ruta, *t)), S.append(N[a][b])
            if len(P) < 3:
                continue
            f = (P[1] - P[0]).cross(P[2] - P[0])
            if len(P) == 4:
                f += (P[2] - P[0]).cross(P[3] - P[0])
            if f.length < 1e-11:
                continue
            f = f.normalized()
            if f.dot(sum(S, Vector((0, 0, 0)))) < 0:
                P, U, S, f = P[::-1], U[::-1], S[::-1], -f
            m.face([tuple(p) for p in P], U, tuple(f), vmat(ruta), (l,), [tuple(q) for q in S])


def kropp(m, c, prof, ruta, axel=(0, 1, 0), nu=(8, 5, 4), lods=L01, vrid=0., boj=None):
    """Rund vara: prof = [(radie, höjd)] från rot till skaft, längs axeln. boj(t) = sidledes förskjutning."""
    ax = Vector(axel).normalized()
    u = ax.cross(Vector((0, 0, 1)) if abs(ax.z) < .8 else Vector((1, 0, 0))).normalized()
    w, c = ax.cross(u), Vector(c)
    h0, h1 = prof[0][1], prof[-1][1]
    for l in lods:
        pr = prof if l == 0 else [prof[0]] + prof[1:-1][l - 1::1 + l] + [prof[-1]]
        n = nu[l]
        G, V_ = [], [0.]                                                    # v följer ytans längd, inte höjden: annars hamnar gropen vid skaftet utanför rutan
        for (r0, a0), (r1, a1) in zip(pr, pr[1:]):
            V_.append(V_[-1] + math.hypot(r1 - r0, a1 - a0))
        for r, h in pr:
            t = (h - h0) / (h1 - h0)
            q = c + ax * h + (u * boj(t) if boj else Vector((0, 0, 0)))
            G.append([q + u * (r * cos(vrid + 2 * pi * i / n)) + w * (r * sin(vrid + 2 * pi * i / n)) for i in range(n + 1)])
        nat(m, G, ruta, l, 0, c + ax * ((h0 + h1) / 2), lambda j, i, V_=V_, n=n: (i / n, V_[j] / V_[-1]), True)


def sned(rng, k):
    """Upprätt axel som lutar slumpvis."""
    a, b = rng.uniform(0, 2 * pi), k * rng.random() ** .6
    return sin(b) * cos(a), cos(b), sin(b) * sin(a)


def text(m, s, stl, c, mat, lods=L0, lut=0.):
    """Text som plan yta, rakt mot +Z, mitten i c."""
    bpy.ops.object.text_add()
    o = bpy.context.object
    o.data.body, o.data.size, o.data.align_x, o.data.align_y, o.data.resolution_u = s, stl, "CENTER", "CENTER", 1
    bpy.ops.object.convert(target="MESH")
    o, n0 = bpy.context.object, len(m.f)
    for p in o.data.polygons:
        P = [tuple(o.data.vertices[i].co) for i in p.vertices]
        if p.normal.z < 0:
            P = P[::-1]
        m.face([(-x, y, 0) for x, y, _ in P][::-1], [(x / TILE, y / TILE) for x, y, _ in P][::-1], (0, 0, 1), mat, lods)      # +x ligger till vänster framifrån i spelet
    bpy.data.objects.remove(o)
    flytta(m, n0, c, lut)


# ---------------------------------------------------------------- torgståndet
B, D, BORD = 2.60, 1.24, .80                                                # bredd, djup, bordets höjd
FRAM, BAK = .62, -.62


def tak(m, duk="DukG1"):
    """Randig väv över ett sadeltak: hänger lite mellan rören, med uddad kappa runt om."""
    rng = random.Random(5)
    XV, YN, ZN, YF, YB, ZF, ZB = B / 2 + .10, 2.62, -.02, 2.16, 2.16, .98, -.86
    fas = [rng.uniform(0, 6) for _ in range(6)]

    def P(x, s):
        """s: -1 bakre takfot, 0 nock, 1 främre takfot."""
        t = abs(s)
        z = ZN + t * ((ZF if s > 0 else ZB) - ZN)
        y = YN + t * ((YF if s > 0 else YB) - YN)
        u = x / XV
        ror_ = 1 - math.exp(-((abs(x) - (B / 2 - .02)) / .16) ** 2)         # väven ligger an mot gavelrören och hänger emellan
        y -= (.052 * sin(pi * t) * (1 - .25 * abs(sin(pi * u))) + .018 * sin(pi * min(1, abs(u))) * (1 - t * .3)) * ror_
        y += .006 * sin(x * 7 + fas[0]) * sin(z * 8 + fas[1]) + .003 * sin(x * 17 + fas[2] + 4 * z)
        return x, y, z
    N, n0 = 14, len(m.f)                                                    # ränder
    for l in ALL:                                                           # u tvärs våden, v = 1 vid nocken, kappan de sista 17 %
        nx, nz = ((3, 7), (2, 3), (1, 2))[l]
        for k in range(N):
            a, b = -XV + 2 * XV * k / N, -XV + 2 * XV * (k + 1) / N
            X = [a + (b - a) * i / nx for i in range(nx + 1)]
            for sg in (1, -1):
                ruta = duk if k % 2 == 0 else "DukV1"
                spegel = (k // 2 + (sg > 0)) % 2
                T = lambda va, vb, J, I, sp=spegel: (lambda j, i: (abs(sp - i / (I - 1)), va + (vb - va) * j / (J - 1)))
                Z = [sg * j / nz for j in range(nz + 1)]
                G = [[P(x, s) for x in X] for s in Z]
                nat(m, G, ruta, l, -sg, T=T(1., .172, nz + 1, nx + 1))
                nat(m, [[(x, y - .004, z) for x, y, z in r] for r in G], ruta, l, sg, T=T(1., .172, nz + 1, nx + 1))
                nu = (6, 3, 1)[l]                                           # kappan: rundad udde per rand
                XK = [a + (b - a) * i / nu for i in range(nu + 1)]
                G = [[(x, P(x, sg)[1] - h * (.150 + .050 * sin(pi * i / nu if nu > 1 else pi / 2)), P(x, sg)[2] + sg * (.004 + .020 * h * sin(x * 9 + fas[3]) + .006 * h * sin(x * 31 + fas[4]))) for i, x in enumerate(XK)] for h in (0, .5, 1)]
                nat(m, G, ruta, l, -sg, T=T(.172, 0., 3, nu + 1))
                nat(m, [[(x, y, z - sg * .004) for x, y, z in r] for r in G], ruta, l, sg, T=T(.172, 0., 3, nu + 1))
        for sx in (-1, 1):                                                  # gavelkappor, helt gröna
            for q in range(8):
                nu = (4, 2, 1)[l]
                S = [-1 + (q + i / nu) / 4 for i in range(nu + 1)]
                G = [[(sx * (XV + .003 + .012 * h * sin(s * 9)), P(sx * XV, s)[1] - h * (.150 + .050 * abs(sin(pi * s * 4))) - (h * .05 if nu == 1 else 0), P(sx * XV, s)[2]) for s in S] for h in (0, .5, 1)]
                T = lambda j, i, q=q, nu=nu: (abs(q % 2 - i / nu), .172 * (1 - j / 2))
                nat(m, G, duk, l, sx, T=T)
                nat(m, [[(x - sx * .004, y, z) for x, y, z in r] for r in G], duk, l, -sx, T=T)
    delat(m, n0)
    m.col.append(tak_kol(XV, YN, YF, ZN, ZF, 1))
    m.col.append(tak_kol(XV, YN, YB, ZN, ZB, -1))


def tak_kol(X, YN, YF, ZN, ZF, sg):
    P = [[(x, y, z) for z, y in ((ZN, YN - .05), (ZF, YF - .05), (ZF, YF), (ZN, YN))] for x in (-X, X)]
    return [P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], F.mid(P[0] + P[1]), mo.GM["wood"]


def stand_stomme(m):
    F.VARV = (12, 8, 5)
    rng = random.Random(9)
    X = B / 2 - .02
    for sx in (-1, 1):                                                      # rörstolpar med fotplatta
        for z, y in ((.86, 2.17), (-.74, 2.17)):
            svarv_vid(m, sx * X, z, [[(.019, -.55), (.019, y)]], ST)
            kloss(m, (sx * X, z), 0, .055, -.012, .008, .055, ST, L01)
            lada(m, sx * X - .025, sx * X + .025, -.55, y, z - .025, z + .025, "metal")
        ror(m, [(sx * X, 2.155, .90), (sx * X, 2.385, .43), (sx * X, 2.60, -.02)], lambda t: .015, ST, ALL, (8, 6, 4))
        ror(m, [(sx * X, 2.155, -.78), (sx * X, 2.385, -.40), (sx * X, 2.60, -.02)], lambda t: .015, ST, ALL, (8, 6, 4))
        ror(m, [(sx * X, 1.98, .86), (sx * X, 1.98, .06), (sx * X, 1.98, -.74)], lambda t: .012, ST, L01, (8, 6, 4))
    for z, y in ((.86, 2.145), (-.74, 2.145), (-.02, 2.575)):
        ror(m, [(-X, y, z), (0, y - .006, z), (X, y, z)], lambda t: .015, ST, ALL, (8, 6, 4))
    n0 = len(m.f)
    for sx in (-1, 0, 1):                                                   # bockar
        for sz in (-1, 1):
            m.beam((sx * 1.08, -.45, sz * (.50 + .12)), (sx * 1.08, BORD - .10, sz * .30), .045, .070, TR, ALL, None)
        m.beam((sx * 1.08, .30, -.47), (sx * 1.08, .30, .47), .022, .070, TR, L01, None)
        m.box(sx * 1.08 - .03, sx * 1.08 + .03, BORD - .115, BORD - .028, -.56, .56, TR, col=None)
    lodrat(m, n0, (TR,))
    for i in range(8):                                                      # bordsskivan: brädor
        z0 = BAK + i * D / 8
        m.box(-B / 2 + .06 + rng.uniform(-.012, .012), B / 2 - .06 + rng.uniform(-.012, .012), BORD - .028, BORD + rng.uniform(-.0015, .0015), z0 + .003, z0 + D / 8 - .003, TR, L01, None)
    m.box(-B / 2 + .06, B / 2 - .06, BORD - .028, BORD - .002, BAK, FRAM, TR, L2, None)
    lada(m, -B / 2 + .06, B / 2 - .06, BORD - .10, BORD, BAK, FRAM, "wood")
    for sx in (-1, 0, 1):
        lada(m, sx * 1.08 - .035, sx * 1.08 + .035, -.45, BORD - .10, -.52, .52, "wood")


LB, LD, LH = .285, .185, .135                                               # lådans halva bredd, halva djup, höjd


def ladan(m, c, lut, vara, rng):
    """En spjällåda med varor. c = mitt på bottens undersida."""
    n0 = len(m.f)
    for sz in (-1, 1):
        for k in range(2):
            y = .008 + k * .066
            m.box(-LB, LB, y, y + .056, sz * LD - .005, sz * LD + .005, TRL, L01, None)
    for sx in (-1, 1):
        m.box(sx * LB - .005, sx * LB + .005, .004, LH - .004, -LD + .006, LD - .006, TRL, L01, None)
        for sz in (-1, 1):
            m.box(sx * (LB - .018) - .011, sx * (LB - .018) + .011, 0, LH + .012, sz * (LD - .018) - .011, sz * (LD - .018) + .011, TRL, L01, None)
    for sz in (-1, 1):
        m.box(-LB, LB, .004, LH, sz * LD - .005, sz * LD + .005, TRL, L2, None)
    for sx in (-1, 1):
        m.box(sx * LB - .005, sx * LB + .005, .004, LH, -LD + .006, LD - .006, TRL, L2, None)
    m.box(-LB + .006, LB - .006, .002, .010, -LD + .006, LD - .006, TRL, L01, None)
    topp = .098
    nat(m, [[(-LB + .007, topp - .012, -LD + .007), (LB - .007, topp - .012, -LD + .007)], [(-LB + .007, topp - .012, LD - .007), (LB - .007, topp - .012, LD - .007)]], vara["botten"], 0, -1)      # fyllning, syns mellan varorna
    for l in L12:
        nat(m, [[(-LB + .007, topp - .012, -LD + .007), (LB - .007, topp - .012, -LD + .007)], [(-LB + .007, topp - .012, LD - .007), (LB - .007, topp - .012, LD - .007)]], vara["botten"], l, -1)
    vara["f"](m, rng, topp)
    flytta(m, n0, c, lut)


FORM = {"apple": [(.001, -.72), (.40, -.80), (.80, -.52), (1., .0), (.90, .48), (.55, .78), (.22, .74), (.001, .60)], "tomat": [(.001, -.74), (.55, -.70), (.92, -.36), (1., .02), (.86, .46), (.48, .70), (.001, .62)],
        "lok": [(.10, -.90), (.30, -.84), (.72, -.62), (1., -.06), (.90, .36), (.50, .70), (.20, .92), (.13, 1.12), (.17, 1.36)], "paron": [(.001, -.95), (.45, -.92), (.90, -.55), (1., -.10), (.80, .40), (.52, .85), (.36, 1.20), (.001, 1.38)]}


def frukter(form, rutor, R, nx, nz, lut=.5, ovre=.65):
    def f(m, rng, y):
        for lager in range(2):
            for j in range(nz - lager):
                for i in range(nx - lager):
                    if lager and rng.random() > ovre:
                        continue
                    x = -LB + .012 + (2 * LB - .024) * (i + .5 + .5 * lager + rng.uniform(-.12, .12)) / nx
                    z = -LD + .012 + (2 * LD - .024) * (j + .5 + .5 * lager + rng.uniform(-.12, .12)) / nz
                    r = R * rng.uniform(.84, 1.10)
                    c = (x, y + r * .35 + lager * R * 1.22, z)
                    ax = sned(rng, lut + (1.5 if form in ("lok", "paron") and rng.random() < .45 else 0))
                    pl = rng.uniform(.90, 1.06)
                    kropp(m, c, [(a * r, b * r * pl) for a, b in FORM[form]], rng.choice(rutor), ax, (8, 5, 4) if lager else (7, 5, 4), vrid=rng.uniform(0, 6))
                    A = Vector(ax)
                    topp = Vector(c) + A * (r * pl * FORM[form][-1][1])
                    if form in ("apple", "paron") and rng.random() < .8:   # skaft
                        kropp(m, topp, [(.0013, -.004), (.0012, .010), (.0018, .017)], "Stra", (A + Vector((rng.uniform(-.4, .4), 0, rng.uniform(-.4, .4)))), (4, 3, 3), L0)
                    if form == "tomat" and rng.random() < .6:              # grönt foder: fem smala flikar som ligger mot tomaten
                        u = A.cross(Vector((0, 0, 1)) if abs(A.z) < .8 else Vector((1, 0, 0))).normalized()
                        w = A.cross(u)
                        for k in range(5):
                            a = 2 * pi * k / 5 + rng.uniform(-.2, .2)
                            d, t = u * cos(a) + w * sin(a), w * cos(a) - u * sin(a)
                            L = [topp + A * .0015 + d * (r * q) + A * (r * h) for q, h in ((0, .02), (.30, .10), (.58, .10 + rng.uniform(-.02, .12)))]
                            nat(m, [[L[0] - t * .0015, L[0] + t * .0015], [L[1] - t * .0034, L[1] + t * .0034], [L[2] - t * .0004, L[2] + t * .0004]], "Gron", 0, 0, tuple(Vector(c)))
                        kropp(m, topp, [(.0016, 0), (.0013, .007), (.0018, .011)], "Gron", A, (4, 3, 3), L0)
        for i in range(5):                                                  # på håll: några större klumpar
            kropp(m, (-LB + 2 * LB * (i + .5) / 5, y + .004, 0), [(.001, -.02), (LB / 5, 0), (LB / 6, R * .9), (.001, R * 1.35)], rutor[i % len(rutor)], (0, 1, 0), (6, 6, 6), L2, .4)
            for z in (-.10, .10):
                kropp(m, (-LB + 2 * LB * (i + .5) / 5, y + .004, z), [(.001, -.02), (LB / 5, 0), (LB / 6, R * .8), (.001, R * 1.25)], rutor[(i + (z > 0)) % len(rutor)], (0, 1, 0), (5, 5, 5), L2, .1)
    return f


def potatisar(m, rng, y):
    for lager in range(2):
        for j in range(5 - lager):
            for i in range(7 - lager):
                if lager and rng.random() > .65:
                    continue
                x = -LB + .012 + (2 * LB - .024) * (i + .5 + .5 * lager + rng.uniform(-.14, .14)) / 7
                z = -LD + .012 + (2 * LD - .024) * (j + .5 + .5 * lager + rng.uniform(-.14, .14)) / 5
                r, k, bj = .030 * rng.uniform(.78, 1.12), rng.uniform(1.15, 1.6), rng.uniform(-.005, .005)
                a = rng.uniform(0, 2 * pi)
                kropp(m, (x, y + r * .35 + lager * .036, z), [(q * r * rng.uniform(.95, 1.05), h * r * k) for q, h in ((.001, -1.), (.52, -.88), (.88, -.50), (1., .0), (.93, .42), (.60, .84), (.001, 1.))], "Potatis", (cos(a), rng.uniform(-.25, .25), sin(a)), vrid=rng.uniform(0, 6), boj=lambda t, b=bj: b * sin(pi * t))
    for i in range(5):
        for z in (-.11, 0, .11):
            kropp(m, (-LB + 2 * LB * (i + .5) / 5, y + .002, z), [(.001, -.02), (LB / 5, 0), (LB / 6, .026), (.001, .040)], "Potatis", (0, 1, 0), (5, 5, 5), L2, .1 + i)


def morotter(m, rng, y):
    """Olika långa och tjocka, lagda i två lager med blasten bakåt men inte i givakt."""
    for lager in range(2):
        for i in range(13 - 2 * lager):
            x = -LB + .035 + (2 * LB - .07) * (i + .5 + lager) / 13 + rng.uniform(-.010, .010)
            L, r = rng.uniform(.15, .265), .0165 * rng.uniform(.68, 1.22)
            a, bj, lut = rng.gauss(0, .17), rng.uniform(-.010, .010), rng.uniform(-.02, .05)
            zt = -.125 + rng.uniform(-.022, .022)
            ax = Vector((-sin(a), lut, -cos(a)))                            # mot blasten
            spets = Vector((min(LB - .03, max(-LB + .03, x)), y + r * .5 + lager * .024, zt)) - ax.normalized() * L
            pr = [(.0006, 0), (r * .16, L * .05), (r * .40, L * .25), (r * .72, L * .55), (r * .95, L * .82), (r, L * .94), (r * .75, L * .99), (r * .25, L)]
            kropp(m, spets, pr, "Morot", ax, (8, 5, 3), vrid=rng.uniform(0, 6), boj=lambda t, b=bj: b * sin(pi * t))
            e = spets + ax.normalized() * L
            for _ in range(6):                                              # blasten är avbruten en bit upp
                b, h, k = rng.uniform(-.9, .9), rng.uniform(.004, .045), rng.uniform(.035, .075)
                kropp(m, e, [(.0024, -.002), (.0020, k * .5), (.0010, k)], "Gron", (b * .8 - sin(a), h * 12, -1.), (4, 3, 3), L01, boj=lambda t, q=b: -.012 * q * t * t)
    for i in range(9):
        kropp(m, (-LB + 2 * LB * (i + .5) / 9, y + .016, .11), [(.004, 0), (.024, .15), (.027, .23), (.004, .235)], "Morot", (0, 0, -1), (4, 4, 4), L2, pi / 4)
    kropp(m, (-LB + .02, y + .018, -.15), [(.02, 0), (.024, .1), (.024, 2 * LB - .10), (.02, 2 * LB - .04)], "Gron", (1, 0, 0), (4, 4, 4), L2, pi / 4)


def gurkor(m, rng, y):
    for lager in range(2):
        for i in range(10 - lager):
            x = -LB + .035 + (2 * LB - .07) * (i + .5 + .5 * lager) / 10 + rng.uniform(-.005, .005)
            L, r, bj, a = rng.uniform(.27, .33), .0225 * rng.uniform(.88, 1.08), rng.uniform(-.010, .010), rng.uniform(-.05, .05)
            s = rng.choice((-1, 1))
            pr = [(r * q, L * h) for q, h in ((.05, 0), (.55, .012), (.90, .06), (1., .25), (1., .65), (.90, .90), (.55, .98), (.12, 1.))]
            kropp(m, (x + s * a * L / 2, y + r * .4 + lager * .036, -s * L / 2), pr, "Gurka", (-a, 0, s), (8, 5, 3), vrid=rng.uniform(0, 6), boj=lambda t, b=bj: b * sin(pi * t))
    for i in range(7):
        kropp(m, (-LB + 2 * LB * (i + .5) / 7, y + .012, -.16), [(.01, 0), (.040, .04), (.040, .28), (.01, .32)], "Gurka", (0, 0, 1), (4, 4, 4), L2, pi / 4)


def kalhuvud(m, rng, y):
    """Vitkål: lite plattade huvuden av stora blad som ligger omlott över hjässan, och ett par yttre blad som spretar."""
    for x, z in ((-.19, -.080), (.002, -.092), (.192, -.078), (-.186, .092), (.006, .086), (.188, .092)):
        r = .094 * rng.uniform(.92, 1.06)
        c = Vector((x, y + .050, z))
        A = Vector(sned(rng, .35))
        u = A.cross(Vector((0, 0, 1))).normalized()
        w = A.cross(u)
        kropp(m, c, [(q * r, h * r * .84) for q, h in ((.001, -.96), (.66, -.72), (.94, -.25), (.97, .15), (.80, .56), (.45, .86), (.001, .97))], "Kal", A, (9, 7, 6), ALL)
        a0 = rng.uniform(0, 6)
        for k in range(6):
            ut = k >= 4                                                     # de två yttersta bladen
            a, vid, over = a0 + k * 2.4, (1.05 if ut else 1.15) * rng.uniform(.92, 1.08), (rng.uniform(.95, 1.2) if ut else -rng.uniform(.10, .55))
            f0 = rng.uniform(0, 6)
            for l in L01:
                nj, ni = ((9, 8), (4, 4))[l]

                def bl(t, s, inn=0.):                                       # t 0 vid roten, 1 i bladets överkant; bladet får gå förbi hjässan
                    v = pi * .86 + (over - pi * .86) * t
                    kan = (1 - (2 * max(0, t - .5)) ** 3 * .72) ** .5 * (.45 + .55 * min(1, t * 2.4) ** .6)
                    b = s * vid * kan
                    d = A * cos(v) * .86 + (u * cos(a) + w * sin(a)) * sin(v)
                    sid = w * cos(a) - u * sin(a)
                    p = d * cos(b * .82) + sid * sin(b * .82)
                    lyft = 1.015 + .010 * k + (.16 * max(0, t - .45) ** 1.5 * 2 if ut else .035 * max(0, t - .6)) + (.10 if ut else .025) * max(0, abs(s) - .55) + .016 * sin(s * 11 + f0) * t ** 2 * (2 if ut else 1) - .020 * math.exp(-(s / .07) ** 2) * (1 - t)
                    return c + p * (r * (lyft - inn))
                S = [q / ni * 2 - 1 for q in range(ni + 1)]
                G = [[bl(j / nj, s) for s in S] for j in range(nj + 1)]
                T = lambda j, i, nj=nj, ni=ni: (i / ni, j / nj)
                n1 = len(m.f)
                nat(m, G, "Blad", l, 0, c, T)
                if l == 0:                                                  # baksidan syns bara där kanten lyfter
                    h = nj // 2
                    H = [[bl(j / nj, s, .012) for s in S] for j in range(h, nj + 1)]
                    nat(m, H, "Blad", l, 0, c + (Vector(H[-1][ni // 2]) - c) * 3, lambda j, i, h=h, nj=nj, ni=ni: (i / ni, (j + h) / nj))
                delat(m, n1)


VAROR = {"apple": dict(botten="Stra", f=frukter("apple", ("Apple",), .037, 7, 5)), "potatis": dict(botten="Stra", f=potatisar), "tomat": dict(botten="Stra", f=frukter("tomat", ("Tomat1", "Tomat1", "Tomat2"), .033, 7, 5)),
         "paron": dict(botten="Stra", f=frukter("paron", ("Paron",), .032, 7, 5)), "lok": dict(botten="Stra", f=frukter("lok", ("Lok1", "Lok1", "Lok2"), .034, 7, 5, .7)),
         "morot": dict(botten="Stra", f=morotter), "gurka": dict(botten="Stra", f=gurkor), "kal": dict(botten="Stra", f=kalhuvud)}


def vag(m, vx, vz):
    """Gammal butiksvåg: solfjäderformat tavelhus med skala åt båda håll, låg rundad kropp och skål."""
    y0 = BORD + .002
    H = lambda y: max(1e-4, min(.052 + .75 * max(0, y - .20) ** 1.12 * (y > .20) + .03 * max(0, .14 - y) / .06, .185 - .10 * max(0, y - .50) ** 1.5 * 8, math.sqrt(max(1e-8, .345 ** 2 - (y - .205) ** 2))))
    for l in ALL:
        # tavelhuset: framsida, rundad kant, baksida
        Y = ([.085, .12, .16, .20, .24, .29, .34, .39, .43, .46, .485, .505, .522, .535, .543, .548], [.085, .15, .20, .29, .39, .45, .50, .53, .548], [.085, .20, .40, .50, .548])[l]
        for sg in (1, -1):
            for (d0, i0), (d1, i1) in (((.046, .012), (.046, .012)), ((.046, .012), (.040, .003)), ((.040, .003), (0, 0))):
                if (d0, i0) == (d1, i1):
                    nx = (4, 2, 2)[l]
                    G = [[(vx + (H(y) - min(i0, H(y) * .5)) * (q / nx * 2 - 1), y0 + y - (.012 if y > .54 else 0), vz + .055 + sg * d0) for q in range(nx + 1)] for y in Y]
                    nat(m, G, "Tavla", l, sg, T=lambda j, i, G=G, sg=sg: (.5 - sg * (G[j][i][0] - vx) / .40, (G[j][i][1] - y0 - .08) / .48))
                else:
                    for sx in (1, -1):
                        G = [[(vx + sx * (H(y) - min(i_, H(y) * .5)), y0 + y - (.012 * i_ / .012 if y > .54 else 0), vz + .055 + sg * d) for y in Y] for d, i_ in ((d0, i0), (d1, i1))]
                        nat(m, G, "Lack", l, 0, (vx, y0 + .3, vz + .055), T=lambda j, i, Y=Y: (.2 + .3 * j, (Y[i] - .08) / .5))
            y = Y[-1]                                                       # hjässan: utan den syns ett hål upptill
            G = [[(vx + sx * (H(y) - min(i_, H(y) * .5)), y0 + y - i_, vz + .055 + sg * d) for sx in (-1, 1)] for d, i_ in ((.046, .012), (.040, .003), (0, 0))]
            nat(m, G, "Lack", l, 0, (vx, y0 + .3, vz + .055), T=lambda j, i: (.2 + .3 * j, .9 + .05 * i))
        # kroppen: mjukt rundad låda, varv för varv
        n = (32, 16, 8)[l]
        ring = lambda y, k: [(vx + (.165 - k) * math.copysign(abs(cos(a)) ** .38, cos(a)), y0 + y, vz + (.130 - k) * math.copysign(abs(sin(a)) ** .38, sin(a))) for a in (2 * pi * i / n for i in range(n + 1))]
        pr = ((.0, .012), (.012, .012), (.014, .0), (.070, .004), (.088, .012), (.097, .030), (.099, .13))
        pr = pr if l == 0 else pr[2:] if l == 1 else (pr[2], pr[4], pr[6])
        nat(m, [ring(y, k) for y, k in pr], "Lack", l, 0, (vx, y0 + .03, vz), T=lambda j, i, n=n, pr=pr: (abs((i * 4 / n) % 2 - 1), pr[j][0] * 5), slut=True)
    z = vz - .055
    svarv_vid(m, vx, z, [[(.024, y0 + .095), (.020, y0 + .128)], kurva([(1e-5, y0 + .128), (.085, y0 + .130), (.112, y0 + .137), (.122, y0 + .150)], 3)], "CykelKrom", ALL)
    svarv_vid(m, vx, z, [kurva([(.122, y0 + .150), (.110, y0 + .1395), (.085, y0 + .1325), (1e-5, y0 + .131)], 3)], "CykelKrom", ALL)
    lada(m, vx - .165, vx + .165, y0, y0 + .15, vz - .13, vz + .13, "metal"), lada(m, vx - .15, vx + .15, y0 + .15, y0 + .54, vz + .01, vz + .10, "metal")


def pris(m, x, y, z, rubrik, kr):
    """Svart prisskylt på en pinne, lutad lite bakåt."""
    n0 = len(m.f)
    m.box(-.075, .075, 0, .10, -.004, .004, "GriffelSvart", ALL, None)
    for a, b, c, d in ((-.081, .081, .099, .107), (-.081, .081, -.007, .001), (-.081, -.074, 0, .10), (.074, .081, 0, .10)):
        m.box(a, b, c, d, -.006, .006, TRL, L01, None)
    m.box(-.005, .005, -.10, .0, -.003, .003, TRL, L01, None)
    text(m, rubrik, .027, (0, .074, .0047), "KritVit")
    text(m, kr, .050, (0, .032, .0047), "KritVit")
    flytta(m, n0, (x, y, z), -.18)


def torgstand():
    m = M("Torgstand_Tomt")
    stand_stomme(m), tak(m)
    m.build()
    P = {"potatis": ("Potatis", "15:-"), "morot": ("Morötter", "20:-"), "lok": ("Gul lök", "18:-"), "kal": ("Vitkål", "25:-"), "apple": ("Äpplen", "30:-"), "tomat": ("Tomater", "35:-"), "gurka": ("Gurka", "15:-"), "paron": ("Päron", "32:-")}
    for namn, duk, fro, FRAM_, BAK_ in (("Torgstand", "DukG1", 31, "potatis morot lok kal", "apple tomat gurka paron"), ("Torgstand_Rod", "DukR1", 47, "apple paron tomat apple", "gurka kal lok morot"),
                                        ("Torgstand_Bla", "DukB1", 58, "lok potatis potatis morot", "kal kal gurka tomat")):      # tre handlare: egen väv och egna varor
        fullt_stand(namn, duk, fro, [[(v, *P[v]) for v in X.split()] for X in (FRAM_, BAK_)])


def fullt_stand(namn, duk, fro, RAD):
    m = M(namn)
    stand_stomme(m), tak(m, duk)
    rng = random.Random(fro)
    for rad, (zc, yc, lut) in enumerate(((.375, BORD + .004, .16), (-.045, BORD + .13, .20))):
        for i in range(4):
            x = 1.5 * .595 - i * .595 + rng.uniform(-.008, .008)
            v, rub, kr = RAD[rad][i]
            ladan(m, (x, yc + LD * sin(lut), zc), lut, VAROR[v], rng)
            pris(m, x + .10, yc + LD * sin(lut) * 2 + LH + .055, zc - LD + .004, rub, kr)
    for x in (-1.15, -.38, .38, 1.15):                                      # upphöjning under bakre raden
        m.box(x - .02, x + .02, BORD, BORD + .125, -.23, .13, TR, L01, None)
    m.box(-1.19, 1.19, BORD + .105, BORD + .128, -.235, -.165, TR, ALL, None)
    m.box(-1.19, 1.19, BORD + .105, BORD + .128, .065, .135, TR, ALL, None)
    lada(m, -1.18, 1.18, BORD, BORD + .20, .17, .57, "wood")
    lada(m, -1.18, 1.18, BORD, BORD + .34, -.25, .15, "wood")
    # vågen på bordets baksida
    F.VARV = (24, 14, 8)
    vag(m, -.78, -.42)
    # hopvikta papperskassar och en trave tomlådor bakom ståndet
    for k in range(6):
        m.box(.42 + .003 * (k % 2), .70 + .004 * (k % 3), BORD + .004 * k, BORD + .004 * k + .0032, -.56 + .004 * (k % 2), -.32, "Papper", L01, None)
    for k in range(3):
        n0 = len(m.f)
        for sz in (-1, 1):
            for q in range(2):
                m.box(-LB, LB, .008 + q * .066, .064 + q * .066, sz * LD - .005, sz * LD + .005, TRL, L01, None)
        for sx in (-1, 1):
            m.box(sx * LB - .005, sx * LB + .005, .004, LH - .004, -LD + .006, LD - .006, TRL, L01, None)
            for sz in (-1, 1):
                m.box(sx * (LB - .018) - .011, sx * (LB - .018) + .011, 0, LH, sz * (LD - .018) - .011, sz * (LD - .018) + .011, TRL, L01, None)
        m.box(-LB + .006, LB - .006, .002, .010, -LD + .006, LD - .006, TRL, L01, None)
        m.box(-LB, LB, 0, LH, -LD, LD, TRL, L2, None)
        flytta(m, n0, (.72, .004 + k * (LH + .003), -.98), 0, (.05, -.09, .12)[k])
    lada(m, .42, 1.02, -.10, .42, -1.18, -.78, "wood")
    m.build()


# ---------------------------------------------------------------- torgklockan
TK = .068                                                                   # halva urhusets djup; visarna ligger strax framför tavlan


class Visare(M):
    """Visarna på en tavla, med egna ben som vanillas anims/proc/Clock_hands.pap vrider efter spelets tid (samma sätt som moraklockan). Origo mitt i klockhuset; pekar mot tolv."""
    types = {"MESH", "EMPTY", "ARMATURE"}
    PLAN = (("HourHand", TK + .012), ("MinuteHand", TK + .018))

    def mesh(s, name, faces, mats):
        N = "Torgklocka_Visare"
        if N not in bpy.data.objects:
            a = bpy.data.objects.new(N, bpy.data.armatures.new(N))
            bpy.context.scene.collection.objects.link(a)
            bpy.context.view_layer.objects.active = a
            bpy.ops.object.mode_set(mode="EDIT")
            for n, z in (("Stomme", 0), *s.PLAN):
                b = a.data.edit_bones.new(n)
                b.head, b.tail = (0, z, 0), (0, z, .1)
                b.align_roll((0, 1, 0))
            bpy.ops.object.mode_set(mode="OBJECT")
        o = super().mesh(name, faces, mats)
        if "_LOD" in name:
            o.parent = bpy.data.objects[N]
            o.modifiers.new("Armature", "ARMATURE").object = o.parent
            kvar = set(range(len(o.data.vertices)))
            stomme = o.vertex_groups.new(name="Stomme")                      # samma ordning som benen
            for n, z in s.PLAN:
                v = [q.index for q in o.data.vertices if abs(q.co.y - z) < .0026]
                assert v, (name, n)
                o.vertex_groups.new(name=n).add(v, 1, "REPLACE")
                kvar -= set(v)
            stomme.add(list(kvar), 1, "REPLACE")
        return o


def visare():
    m = Visare("Torgklocka_Visare")
    for r0, r1, b0, b1, z in ((-.06, .235, .017, .011, TK + .010), (-.075, .345, .012, .006, TK + .016)):
        Q = [(-b0, r0), (b0, r0), (b1, r1), (-b1, r1)]
        A = [[(x, y, z + d) for x, y in Q] for d in (0, .004)]
        m.solid([A[0], A[1]] + [[A[0][i], A[0][(i + 1) % 4], A[1][(i + 1) % 4], A[1][i]] for i in range(4)], "KlockVisare", ALL, None)
    q = [(.022 * sin(2 * pi * i / 12), .022 * cos(2 * pi * i / 12), TK + .021) for i in range(12)]
    m.face(q[::-1], [(p[0], p[1]) for p in q][::-1], (0, 0, 1), "KlockVisare", L01)
    m.box(-.02, .02, -.02, .02, TK - .045, TK - .005, {"*": None}, col="metal")         # utan kropp säger spelet "Provided entity is not valid for procedural animation" och visarna står still
    m.build()


def klocka():
    F.VARV = (32, 20, 10)
    m = M("Torgklocka")
    J, K, V = "TorgJarn", "TorgJarnKant", "KlockVit"
    kantig(m, 0, 0, [(.27, -.95), (.27, .05), (.255, .07), (.22, .075)], 8, J, vrid=pi / 8)
    kantig(m, 0, 0, [(.205, .075), (.200, .12), (.170, .15), (.160, .62), (.185, .65), (.185, .69), (.150, .72)], 8, J, vrid=pi / 8)
    for k in range(8):                                                      # infällda speglar på sockelns sidor
        a = pi / 4 * k
        n0 = len(m.f)
        for x0, x1, y0, y1 in ((-.042, -.034, .20, .57), (.034, .042, .20, .57), (-.042, .042, .20, .208), (-.042, .042, .562, .57)):
            m.box(x0, x1, y0, y1, .148, .158, K, L0, None)
        flytta(m, n0, (0, 0, 0), 0, a)
    svarv(m, [rund_ring(.118, .715, .045, .026)], K)
    ra = lambda a, r, y, t: (r * (1 - .10 * abs(sin(6 * a)) ** 2 * min(1, max(0, (y - .82) / .04)) * min(1, max(0, (2.62 - y) / .04))), y)
    svarv(m, [[(.100 - .030 * i / 8, .755 + 1.92 * i / 8) for i in range(9)]], J, ra)
    svarv(m, [rund_ring(.084, 1.62, .034, .012)], K, lods=L01)
    svarv(m, [rund_ring(.068, 2.665, .034, .026)], K)
    svarv(m, [kurva([(.066, 2.70), (.080, 2.76), (.070, 2.84), (.050, 2.90), (.048, 2.97), (.085, 3.02), (.110, 3.045)], 3)], J)
    cylkol(m, .26, .24, -.95, .08, 8, "metal"), cylkol(m, .20, .17, .08, .72, 8, "metal"), cylkol(m, .10, .075, .72, 3.03, 8, "metal")
    YC, R, T = 3.47, .43, TK
    for sg in (-1, 1):                                                      # två tavlor
        for l in ALL:
            n = (48, 28, 14)[l]
            ring = lambda r, z: [(r * sin(2 * pi * i / n), YC + r * cos(2 * pi * i / n), sg * z) for i in range(n)]
            for (r0, z0), (r1, z1) in (((R + .020, 0), (R + .020, T)), ((R + .020, T), (R + .012, T + .022)), ((R + .012, T + .022), (R - .020, T + .022)), ((R - .020, T + .022), (R - .026, T))):
                yta(m, [ring(r0, z0), ring(r1, z1)], J if r1 > R + .015 else K, l, sg)
            P = ring(R - .02, T + .001)
            P = P if sg > 0 else P[::-1]
            m.face(P, [(p[0] / TILE, p[1] / TILE) for p in P], (0, 0, sg), V, (l,))
        n0 = len(m.f)
        for k in range(60):
            tim = k % 5 == 0
            a = -2 * pi * k / 60
            b, r0, r1 = (.013 if k % 15 else .019, .295, .388) if tim else (.0035, .368, .388)
            U, W = Vector((cos(a), -sin(a), 0)), Vector((sin(a), cos(a), 0))
            Q = [W * r0 - U * b, W * r0 + U * b, W * r1 + U * b, W * r1 - U * b]
            m.face([(q.x, YC + q.y, T + .003) for q in Q][::-1], [(q.x, q.y) for q in Q][::-1], (0, 0, 1), J, ALL if tim else L01)
        if sg < 0:
            flytta(m, n0, (0, 0, 0), 0, pi)
    m.solid([[(x, y, z) for x, y in [(R * sin(2 * pi * i / 12), YC + R * cos(2 * pi * i / 12)) for i in range(12)]] for z in (-T, T)]
            + [[(R * sin(2 * pi * a / 12), YC + R * cos(2 * pi * a / 12), z) for a, z in ((i, -T), (i + 1, -T), (i + 1, T), (i, T))] for i in range(12)], {"*": None}, col="metal")
    m.box(-.11, .11, 3.035, 3.065, -.075, .075, J, col=None)
    svarv(m, [kurva([(.075, YC + R + .012), (.070, YC + R + .045), (.035, YC + R + .075), (.030, YC + R + .10), (.046, YC + R + .125), (.046, YC + R + .15), (.020, YC + R + .19), (.008, YC + R + .27), (1e-5, YC + R + .30)], 3)], J)
    for sx in (-1, 1):                                                      # snirklar under klockhuset
        for cx, cy, r0, s0, varv, sg in ((.165, 2.965, .070, 1.0, 1.35, -1),):
            W = [(sx * (cx + r0 * (1 - .75 * t) * cos(pi * s0 + sg * 2 * pi * varv * t)), cy + r0 * (1 - .75 * t) * sin(pi * s0 + sg * 2 * pi * varv * t), 0) for t in (k / 24 for k in range(25))]
            ror(m, W, lambda t: .010 - .003 * t, J, L01, (8, 5, 4))
        ror(m, [(sx * .055, 2.80, 0), (sx * .13, 2.86, 0), (sx * .235, 2.96, 0), (sx * .285, 3.10, 0)], lambda t: .012, J, ALL, (8, 5, 4))
    m.build()


# ---------------------------------------------------------------- cykelstället
NC, DELN = 6, .42


def stallet(m):
    F.VARV = (10, 7, 4)
    XH = NC * DELN / 2 + .02
    for z, y in ((.40, .07), (-.12, .07), (-.12, .47)):                     # längsgående rör
        ror(m, [(-XH, y, z), (0, y, z), (XH, y, z)], lambda t: .021, ST, ALL, (10, 7, 4))
        lada(m, -XH, XH, y - .021, y + .021, z - .021, z + .021, "metal")
    for sx in (-1, 1):
        for z, h in ((.40, .07), (-.12, .47)):
            svarv_vid(m, sx * XH, z, [[(.021, -.50), (.021, h)], [(.021, h), (.017, h + .012), (1e-5, h + .016)]], ST)
            svarv_vid(m, sx * XH, z, [[(.060, .002), (.060, .012), (.02, .014)]], ST, L01)
        ror(m, [(sx * XH, .07, .40), (sx * XH, .07, .14), (sx * XH, .07, -.12)], lambda t: .017, ST, L01, (8, 6, 4))
        lada(m, sx * XH - .022, sx * XH + .022, -.50, .47, -.14, -.10, "metal")
    for i in range(NC):
        x = -XH + .02 + DELN * (i + .5)
        for s in (-1, 1):                                                   # två byglar som håller hjulet
            ror(m, kurva([(x + s * .032, .07, .40), (x + s * .032, .22, .36), (x + s * .034, .40, .20), (x + s * .036, .50, .02), (x + s * .036, .47, -.12)], 3), lambda t: .0065, ST, ALL, (6, 5, 3))


def cykel(m, x0, lack, rng, dam=True, korg=False, z0=.80, lut=0.):
    """En vardagscykel med framhjulet i stället (mot -Z). f = framåt, y = upp, s = åt sidan."""
    n0 = len(m.f)
    RH, FA = .335, 1.07
    Q = lambda f, y, s=0.: (s, y, -f)
    KR, GU = "CykelKrom", "CykelGummi"
    ny = (28, 18, 10)
    for fa in (0, FA):
        for l in ALL:
            n, k = ny[l], (7, 5, 3)[l]
            for r, rr, mat in ((RH, .0175, GU), (RH - .024, .0105, KR)):
                G = [[Q(fa + sin(2 * pi * j / n) * (r + rr * cos(2 * pi * i / k)), RH + .0175 + cos(2 * pi * j / n) * (r + rr * cos(2 * pi * i / k)), rr * 1.05 * sin(2 * pi * i / k)) for i in range(k)] for j in range(n + 1)]
                if l < 2 or mat == GU:
                    yta(m, G, mat, l, -1)
        for i in range(28):                                                 # ekrar
            a, s = 2 * pi * i / 28, .026 * (-1) ** i
            b = a + .55 * (-1) ** (i // 2)
            A, B_ = Q(fa + .020 * sin(b), RH + .0175 + .020 * cos(b), s), Q(fa + .305 * sin(a), RH + .0175 + .305 * cos(a), 0)
            ror(m, [A, B_], lambda t: .0014, KR, L0, (3, 3, 3))
        ror(m, [Q(fa, RH + .0175, -.055), Q(fa, RH + .0175, .055)], lambda t: .015, KR, L01, (8, 5, 3))
    NAV = RH + .0175
    ST_, SA, SH, H0, H1 = (.46, .285), (.315, .72), (.275, .86), (.845, .68), (.800, .865)
    BT = lambda p, q, r, mat=lack, lods=ALL, s0=0., s1=0.: ror(m, [Q(*p, s0), Q((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (s0 + s1) / 2), Q(*q, s1)], lambda t: r, mat, lods, (9, 6, 4))
    BT(ST_, SA, .0150), BT(SA, SH, .0125, KR), BT(H0, H1, .0185)
    if dam:                                                                 # låg ram: två rör i mjuk båge
        ror(m, kurva([Q(*ST_), Q(.60, .36), Q(.75, .53), Q(*H0)], 4), lambda t: .0165, lack, ALL, (9, 6, 4))
        ror(m, kurva([Q(.39, .50), Q(.56, .50), Q(.72, .64), Q(.815, .80)], 4), lambda t: .0135, lack, ALL, (9, 6, 4))
    else:
        BT(ST_, H0, .0165), BT((.322, .705), (.812, .80), .0145)
    for s in (-1, 1):
        BT(ST_, (0, NAV), .009, s0=s * .030, s1=s * .058), BT((.325, .69), (0, NAV), .007, s0=s * .018, s1=s * .058)
        ror(m, kurva([Q(.862, .655, s * .030), Q(.905, .52, s * .042), Q(FA, NAV, s * .050)], 3), lambda t: .011 - .003 * t, lack, ALL, (8, 5, 4))
        ror(m, [Q(0, NAV, s * .062), Q(-.10, .60, s * .066), Q(-.14, .742, s * .066)], lambda t: .0045, KR, L01, (5, 4, 3))
    ror(m, [Q(.862, .655, -.034), Q(.862, .655, .034)], lambda t: .013, lack, L01, (7, 5, 4))
    # styret
    BT(H1, (.782, .985), .0110, KR)
    ror(m, kurva([Q(.60, .985, -.285), Q(.70, 1.000, -.265), Q(.80, 1.000, -.12), Q(.785, .985, 0), Q(.80, 1.000, .12), Q(.70, 1.000, .265), Q(.60, .985, .285)], 4), lambda t: .0110, KR, ALL, (8, 5, 4))
    for s in (-1, 1):
        P_ = [Vector(Q(.583, .982, s * .287)).lerp(Vector(Q(.70, 1.000, s * .265)), t) for t in (0, .008, .03, .07, .15, .5, .88, .96, 1.)]      # gummihandtag med rundad ände
        R_ = (.0004, .0085, .0140, .0172, .0160, .0156, .0160, .0168, .0128)
        ror(m, P_, lambda t, R_=R_: R_[round(t * 8)], GU, ALL, (9, 6, 4))
    kula(m, *Q(.72, 1.020, -.225), .022, KR, L0, .8)
    m.lathe([(.010, -.985), (.040, -.985), (.043, -.975), (.040, -.935), (.026, -.905), (.008, -.895)], KR, (14, 9, 6), "z", (0, .800, 0), L01, caps=False)      # lyktan
    for l in L01:                                                           # kupat glas med räfflor framför reflektorn, i en blank ring
        n = (18, 9)[l]
        G = [[(r * sin(2 * pi * i / n), .800 + r * cos(2 * pi * i / n), z) for i in range(n + 1)] for r, z in ((.0385, -.9855), (.036, -.9915), (.026, -.9975), (.013, -1.0005), (.0004, -1.0015))]
        nat(m, G, "Lins", l, 0, (0, .800, -.90), lambda j, i, G=G: (.5 + G[j][i][0] / .080, .5 + (G[j][i][1] - .800) / .080), True)
    svarv0 = [(.0375, -.984), (.0375, -.990), (.0405, -.992), (.0432, -.990), (.0435, -.984)]
    m.lathe(svarv0, KR, (18, 9, 6), "z", (0, .800, 0), L01, caps=False)
    m.box(-.008, .008, .785, .80, -.905, -.815, KR, L01, None)
    # sadeln
    for l in ALL:
        na = (12, 8, 6)[l]                                                  # bred och rundad bak, smal nos: ändarna går ihop i en rundning
        TT = ((0, .012, .045, .11, .20, .32, .46, .60, .75, .88, .955, .988, 1.), (0, .03, .11, .32, .60, .88, .975, 1.), (0, .10, .50, .90, 1.))[l]
        G = []
        for t in TT:
            rund = math.sqrt(max(0, 1 - max(0, 1 - t / .13) ** 2)) * math.sqrt(max(0, 1 - max(0, (t - .94) / .06) ** 2))
            w = (.019 + .079 * (1 / (1 + math.exp((t - .42) * 13)))) * max(rund, .004)
            h = .034 * max(rund, .004) ** .6
            G.append([Q(.13 + .285 * t, .905 + .014 * (1 - t) ** 2 - .006 * sin(pi * t) + h * sin(2 * pi * i / na) * (1 if sin(2 * pi * i / na) > 0 else .8), w * cos(2 * pi * i / na)) for i in range(na)])
        yta(m, G, "SadelBrun", l, 1)
    ror(m, [Q(.17, .885, .035), Q(.26, .868, .020), Q(.36, .895, .010)], lambda t: .004, KR, L0, (5, 4, 3)), ror(m, [Q(.17, .885, -.035), Q(.26, .868, -.020), Q(.36, .895, -.010)], lambda t: .004, KR, L0, (5, 4, 3))
    # skärmar
    for fa, a0, a1 in ((0, -115, 70), (FA, -62, 38)):
        for l in ALL:
            n = (16, 9, 5)[l]
            for sg, r in ((1, .372), (-1, .3695)):
                G = [[Q(fa + sin(a) * (r - .010 * abs(s) ** 2), NAV + cos(a) * (r - .010 * abs(s) ** 2), s * .027) for s in ((-1, -.5, 0, .5, 1) if l == 0 else (-1, 0, 1))] for a in (math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1))]
                yta(m, G, lack, l, -sg, False)
    # pakethållare
    for s in (-1, 1):
        ror(m, [Q(.24, .748, s * .055), Q(.02, .748, s * .066), Q(-.18, .748, s * .066)], lambda t: .0055, KR, ALL, (5, 4, 3))
    for f in (-.18, -.09, .0, .09, .18):
        ror(m, [Q(f, .748, -.066), Q(f, .748, .066)], lambda t: .0045, KR, L01, (5, 4, 3))
    m.box(-.022, .022, .672, .712, .205, .216, "ApplRod", L01, None)         # reflex
    # vevparti och kedjeskydd
    for l in L01:
        n = (14, 8)[l]
        for sg, s in ((1, -.052), (-1, -.034)):
            P = [Q(.46 + .098 * sin(a), .285 + .098 * cos(a), s) for a in (pi * i / n for i in range(n + 1))] + [Q(.02 + .040 * sin(a), NAV + .040 * cos(a), s) for a in (pi + pi * i / 4 for i in range(5))]
            P = P if sg > 0 else P[::-1]
            m.face(P, [(p[2] / TILE, p[1] / TILE) for p in P], (-sg, 0, 0), lack, (l,))
    v = rng.uniform(0, 6)
    for s in (-1, 1):
        e = (.46 + s * .165 * sin(v), .285 + s * .165 * cos(v))
        BT((.46, .285), e, .0085, KR, L01, s * .066, s * .078)
        m.box(*sorted((s * .085, s * .165)), e[1] - .011, e[1] + .011, -e[0] - .040, -e[0] + .040, GU, L01, None)
    ror(m, [Q(.40, .27, .045), Q(.30, .15, .10), Q(.235, .02, .150)], lambda t: .008, KR, L01, (6, 4, 3))      # stöd
    if korg:                                                                # flätad korg på styret
        b0, b1, d0, d1, y0, y1 = .125, .165, .085, .115, .745, .985
        zc = -.965
        for l in ALL:
            n, rader = (32, 16, 8)[l], (4, 2, 1)[l]
            form = lambda t, i, ut=0.: (lambda a, e=.55: ((b0 + (b1 - b0) * t + .006 * sin(pi * t) - ut) * math.copysign(abs(cos(a)) ** e, cos(a)), y0 + (y1 - y0) * t, zc + (d0 + (d1 - d0) * t + .006 * sin(pi * t) - ut) * math.copysign(abs(sin(a)) ** e, sin(a))))(2 * pi * i / n)
            T = lambda j, i, n=n, rader=rader: ((i * 4 / n) % 1, j / rader)
            n1 = len(m.f)
            nat(m, [[form(j / rader, i) for i in range(n + 1)] for j in range(rader + 1)], "Flat", l, 0, (0, y0 + .12, zc), T, True)
            G = [[form(j / rader, i, .007) for i in range(n + 1)] for j in range(rader + 1)]
            n2 = len(m.f)
            nat(m, G, "Flat", l, 0, (0, y0 + .12, zc), T, True)
            for q in range(n2, len(m.f)):                                   # insidan: vänd inåt
                P, uv_, n_, mat, lods, sm_ = m.f[q]
                m.f[q] = (P[::-1], uv_[::-1], tuple(-a for a in n_), mat, lods, [tuple(-a for a in v) for v in sm_][::-1])
            for y, sg in ((y0 + .010, 1), (y0, -1)):
                bo = [form(0, i, .003) for i in range(n + 1)]
                nat(m, [[(x * q, y, zc + (z - zc) * q) for x, _, z in bo] for q in (1., .0)], "Flat", l, 0, (0, y - sg, zc), T=lambda j, i, bo=bo: (.5 + bo[i][0] * (1 - j) / .26, .5 + (bo[i][2] - zc) * (1 - j) / .26))
            delat(m, n1)
        for l in L01:                                                       # flätad kant: två vidjor om varandra
            n, k = ((64, 6), (20, 4))[l]
            kant = lambda a, r: ((b1 + r) * math.copysign(abs(cos(a)) ** .55, cos(a)), (d1 + r) * math.copysign(abs(sin(a)) ** .55, sin(a)))
            G = [[(kant(a, .008 * (1 + .16 * sin(16 * a + b)) * cos(b))[0], y1 + .008 * (1 + .16 * sin(16 * a + b)) * sin(b), zc + kant(a, .008 * (1 + .16 * sin(16 * a + b)) * cos(b))[1]) for a in (2 * pi * i / n for i in range(n + 1))] for b in (2 * pi * q / k for q in range(k + 1))]
            nat(m, G, "Flat", l, 1, T=lambda j, i, k=k: (.02 + .10 * (i % 2), .035 + .025 * abs(2 * j / k - 1)))
    for i in range(n0, len(m.f)):                                           # luta lite åt sidan mot byglarna och ställ på plats
        P, uv, n, mat, lods, sm = m.f[i]
        c_, s_ = cos(lut), sin(lut)
        T = lambda p, o=(0, 0, 0): (p[0] * c_ - p[1] * s_ + o[0], p[0] * s_ + p[1] * c_ + o[1], p[2] + o[2])
        o = (x0, -.004, z0)
        m.f[i] = ([T(p, o) for p in P], uv, T(n), mat, lods, [T(q) for q in sm] if sm else sm)
    lada(m, x0 - .04, x0 + .04, .0, .75, z0 - FA - .34, z0 + .34, "metal")
    lada(m, x0 - .10, x0 + .10, .75, .93, z0 - .42, z0 + .20, "metal")
    lada(m, x0 - .28, x0 + .28, .93, 1.02, z0 - .84, z0 - .58, "metal")


def cykelstall():
    m = M("Cykelstall_Tomt")
    stallet(m)
    m.build()
    m = M("Cykelstall")
    stallet(m)
    rng = random.Random(12)
    X = lambda i: -(NC * DELN / 2) + DELN * (i + .5)
    cykel(m, X(5), "CykelGron", rng, True, True, 1.17, .030)
    cykel(m, X(3), "CykelBla", rng, False, False, 1.18, -.035)
    cykel(m, X(0), "CykelRod", rng, True, False, 1.16, .025)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("stand", torgstand), ("klocka", klocka), ("visare", visare), ("cykel", cykelstall)):
        if not VAL or n in VAL:
            f()
    mo.spara()
