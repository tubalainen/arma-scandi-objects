r"""Stadsparken i etapp 2: musikpaviljong, damm med näckrosor, välvd träbro, klippt häck med bågport.

    blender.exe -b --factory-startup --python tools\miljo\stadspark.py -- <fbx-mapp> <mats.json> <ut_stadspark.json> [namn...]
Origo i marknivå, framsidan mot +Z. Murar och stolpar går djupt så att de täcker lutande mark."""
import math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
from torget import kula, svarv_vid, kantig, lada, rund_ring  # noqa: E402
from vaxter import knol  # noqa: E402
from vaxtbas import V, r, kort, bland, L1, L2, L12  # noqa: E402
import blom4_tex  # noqa: E402
G8 = pi / 8


# ---------------------------------------------------------------- kluven sten, delas med kyrkogard.py
def kluven(m, c, R, rng, mat, lods=ALL, varv=((13, 8), (8, 5), (6, 4)), vrid=0., flat=(0, 1, 0), hog=9, lut=.16, tapp=.93):
    """Kluven gråsten: en låda med skeva sidor och avslagna hörn. R = halva måtten, flat = sidan som ligger mest i plan (muren utsida)."""
    PL = []
    for ax in range(3):
        for sg in (-1, 1):
            n = Vector([sg if i == ax else rng.uniform(-lut, lut) for i in range(3)]).normalized()
            PL.append((n, rng.uniform(tapp, 1.05)))
    for _ in range(7):                                                      # avslagna hörn och kanter
        n = Vector([rng.choice((-1, 1)) * rng.uniform(.35, 1) for _ in range(3)])
        n[rng.randrange(3)] *= rng.choice((.1, .5, 1))
        n.normalize()
        PL.append((n, rng.uniform(.80, 1.02) * sum(abs(x) for x in n) * .74))
    f = [(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(), rng.uniform(3, 7), rng.uniform(0, 6)) for _ in range(5)]
    cc, ss, c = cos(vrid), sin(vrid), Vector(c)
    tl = rng.uniform(-.07, .07)

    def P(u, v):
        d = Vector((sin(v) * sin(u), cos(v), sin(v) * cos(u)))
        r = sum(max(0, d.dot(n) / h) ** hog for n, h in PL) ** (-1 / hog)
        r *= 1 + .035 * sum(math.sin(d.dot(a) * b_ + e) for a, b_, e in f) / 2
        q = Vector((d.x * r * R[0], d.y * r * R[1], d.z * r * R[2]))
        q = Vector((q.x * cos(tl) - q.y * sin(tl), q.x * sin(tl) + q.y * cos(tl), q.z))
        return c + Vector((q.x * cc + q.z * ss, q.y, -q.x * ss + q.z * cc))
    for l in lods:
        nu, nv = varv[l]
        fu = .5 if nu % 2 else 0
        G = [[P(2 * pi * (i + fu) / nu, max(1e-3, min(pi - 1e-3, pi * j / nv))) for i in range(nu)] for j in range(nv + 1)]
        u0, v0 = rng.uniform(0, 3), rng.uniform(0, 3)
        def mjuk(j, i):                                                     # ytans riktning i hörnet: runda övergångar i stället för platta trianglar
            if j in (0, nv):
                t = sum(((G[1 if j == 0 else nv - 1][e] - G[j][e]) for e in range(nu)), Vector((0, 0, 0)))
                return (-t).normalized()
            t = (G[j][(i + 1) % nu] - G[j][i - 1]).cross(G[j + 1][i] - G[j - 1][i])
            return (t if t.dot(G[j][i] - c) > 0 else -t).normalized()
        SN = [[mjuk(j, i) for i in range(nu)] for j in range(nv + 1)]
        for j_ in range(nv):
            for i_ in range(nu):
                k = (i_ + 1) % nu
                Q = [(G[a][b], SN[a][b]) for a, b in ((j_, i_), (j_, k), (j_ + 1, k), (j_ + 1, i_))]
                if j_ == 0:
                    Q = Q[1:]
                elif j_ == nv - 1:
                    Q = Q[:3]
                for TN in ([Q] if len(Q) == 3 else [[Q[0], Q[1], Q[2]], [Q[0], Q[2], Q[3]]]):
                    T = [q for q, _ in TN]
                    g = (T[1] - T[0]).cross(T[2] - T[0])
                    if g.length < 1e-9:
                        continue
                    g = g if g.dot(sum(T, Vector((0, 0, 0))) / 3 - c) > 0 else -g
                    g.normalize()
                    S = []
                    for _, sn in TN:                                        # brytkanter anas, men mjuka som på en gammal sten
                        S.append(tuple((g * .22 + sn * .78).normalized()))
                    ax = max(range(3), key=lambda e: abs(g[e]))
                    U = [((q.z, q.y), (q.x, q.z), (q.x, q.y))[ax] for q in T]
                    m.face([tuple(q) for q in T], [((a + u0) / TILE, (b_ + v0) / TILE) for a, b_ in U], tuple(g), mat, (l,), S)


def kloss(m, c, yaw, bx, y0, y1, bz, mat, lods=ALL, col=None):
    """Låda med halva bredden bx och halva djupet bz, vriden yaw kring y."""
    U, W = Vector((cos(yaw), 0, -sin(yaw))), Vector((sin(yaw), 0, cos(yaw)))
    c = Vector((c[0], 0, c[1]))
    P = [[tuple(c + U * a + W * b + Vector((0, y, 0))) for a, b in ((-bx, -bz), (bx, -bz), (bx, bz), (-bx, bz))] for y in (y0, y1)]
    m.solid([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], mat, lods, col)


def skiva(m, pts, y0, y1, mat, lods=ALL, col=None):
    """Platta med formen pts (x, z)."""
    A, B = [[(x, y, z) for x, z in pts] for y in (y0, y1)]
    n = len(pts)
    m.solid([A, B] + [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n)], mat, lods, col)


def lodrat(m, n0, mats):
    """Vänder träets ådring så att den följer stående virke."""
    for i in range(n0, len(m.f)):
        P, uv, n, mat, *resten = m.f[i]
        if mat in mats and abs(n[1]) < .5:
            m.f[i] = (P, [(v, u) for u, v in uv], n, mat, *resten)


def langs(m, n0, axel, rng, mats=None):
    """Ådringen längs virket: hela brädan får en enda sammanhängande bit av texturen, och varje bräda en egen bit. axel = virkets riktning."""
    a, o1, o2 = Vector(axel).normalized(), rng.random(), rng.random()
    for i in range(n0, len(m.f)):
        P, uv, n, mat, *resten = m.f[i]
        n_ = Vector(n)
        if (mats and mat not in mats) or abs(n_.dot(a)) > .8:
            continue
        w = n_.cross(a).normalized()
        m.f[i] = (P, [(Vector(p).dot(a) / TILE + o1, Vector(p).dot(w) / TILE + o2) for p in P], n, mat, *resten)


# ---------------------------------------------------------------- musikpaviljongen
GOLV, RP, TAKFOT, TOPP = .76, 3.28, 3.62, 5.55


def paviljong():
    F.VARV = (16, 10, 6)
    m = M("Musikpaviljong")
    VIT, GRON, STEN, TAK, TRA = "PavVit", "PavGron", "PavSten", "PavTak", "PavGolv"
    kantig(m, 0, 0, [(3.50, -1.25), (3.50, .50), (3.47, .52)], 8, STEN, vrid=G8)
    for y in (.02, .27):                                                    # stenskift: smala skuggfogar
        kantig(m, 0, 0, [(3.503, y), (3.512, y + .012), (3.512, y + .226), (3.503, y + .238)], 8, STEN, L01, vrid=G8)
    kantig(m, 0, 0, [(3.47, .52), (3.58, .54), (3.60, .57), (3.60, .70), (3.575, .725), (3.44, .725)], 8, GRON, vrid=G8)
    K = [(3.52 * sin(G8 + k * pi / 4), 3.52 * cos(G8 + k * pi / 4)) for k in range(8)]
    vid = lambda z: 3.52 * cos(G8) if abs(z) <= 3.52 * sin(G8) else 3.52 * cos(G8) - (abs(z) - 3.52 * sin(G8))
    n, b = 40, 2 * 3.52 * cos(G8) / 40                                      # golvbrädor längs x
    rng = random.Random(4)
    for i in range(n):
        z0, z1 = -3.52 * cos(G8) + i * b + .005, -3.52 * cos(G8) + (i + 1) * b - .005
        a, c = vid(z0), vid(z1)
        y = GOLV + rng.uniform(-.002, .002)
        P = [(-a, z0), (a, z0), (c, z1), (-c, z1)]
        u = rng.uniform(0, 3)
        m.face([(x, y, z) for x, z in P], [((x + u) / TILE, (z + 7.3 * i) / TILE) for x, z in P], (0, 1, 0), TRA, L01)
    skiva(m, K, .70, GOLV - .012, GRON, L01)
    skiva(m, K, .70, GOLV, TRA, L2)
    cylkol8(m, 3.55, -1.25, GOLV, "wood")
    # trappan
    for i in range(4):
        z0, y1 = 3.20 + .02, .57 - i * .19
        z = 3.32 + .32 * (i + 1)
        m.box(-1.05, 1.05, -1.25, y1, z0, z, STEN, col="concrete")
        m.box(-1.07, 1.07, y1 - .05, y1 + .002, z - .30, z + .02, STEN, lods=L01, col=None)
    for sx in (-1, 1):                                                      # vangstycken
        m.box(sx * 1.17 - .11, sx * 1.17 + .11, -1.25, .30, 3.22, 4.72, STEN, col="concrete")
        m.box(sx * 1.17 - .11, sx * 1.17 + .11, .30, .70, 3.22, 3.95, STEN, col="concrete")
    H = [(RP * sin(G8 + k * pi / 4), RP * cos(G8 + k * pi / 4), G8 + k * pi / 4) for k in range(8)]
    n0 = len(m.f)
    for x, z, a in H:                                                       # stolparna: fyrkantig fot, svarvad mitt
        kloss(m, (x, z), a, .105, GOLV, GOLV + .10, .105, VIT)
        kloss(m, (x, z), a, .085, GOLV + .10, GOLV + 1.10, .085, VIT)
        kloss(m, (x, z), a, .098, GOLV + 1.10, GOLV + 1.15, .098, VIT, L01)
        svarv_vid(m, x, z, [kurva([(.070, 1.91), (.082, 1.935), (.066, 1.965), (.058, 2.02), (.066, 2.25), (.060, 2.65), (.050, 2.92), (.064, 2.95), (.064, 2.975), (.050, 3.0)], 2)], VIT)
        svarv_vid(m, x, z, [rund_ring(.056, 2.00, .030, .020)], GRON, L0)
        kloss(m, (x, z), a, .085, 3.0, TAKFOT - .02, .085, VIT)
        kloss(m, (x, z), a, .10, 2.98, 3.02, .10, VIT, L01)
        lada(m, x - .09, x + .09, GOLV, TAKFOT, z - .09, z + .09, "wood")
    lodrat(m, n0, (VIT,))
    for k in range(8):                                                      # mellan stolparna
        (xa, za, _), (xb, zb, _) = H[k - 1], H[k]
        A, B = Vector((xa, 0, za)), Vector((xb, 0, zb))
        d = (B - A).normalized()
        L = (B - A).length
        q = lambda s, y: tuple(A + d * s + Vector((0, y, 0)))
        ut = Vector((-d.z, 0, d.x))
        ut = ut if ut.dot(A + B) > 0 else -ut
        yaw = math.atan2(-d.z, d.x)
        kl = lambda s, bx, y0, y1, bz, mat, lods=ALL, col=None: kloss(m, ((A + d * s).x, (A + d * s).z), yaw, bx, y0, y1, bz, mat, lods, col)
        kl(L / 2, L / 2 - .08, 3.36, TAKFOT - .02, .055, VIT)              # bärlinan
        kl(L / 2, L / 2 - .08, 3.335, 3.36, .066, GRON, L01)
        for s0, sg in ((.085, 1), (L - .085, -1)):                          # konsoler med snirkel
            ror(m, [q(s0 + sg * x, y) for x, y in kurva([(0, 2.90), (.03, 3.06), (.13, 3.22), (.30, 3.31), (.44, 3.335)], 3)], lambda t: .017, VIT, kant=(6, 5, 4))
            S = [(.105 + .050 * (1 - .72 * t) * cos(pi * .2 + 2.5 * pi * t), 3.275 + .050 * (1 - .72 * t) * sin(pi * .2 + 2.5 * pi * t) - .06) for t in (i / 18 for i in range(19))]
            ror(m, [q(s0 + sg * x, y) for x, y in S], lambda t: .010, VIT, L0, (6, 4, 3))
        ant = 21                                                            # snickarglädje: lövsågade brädor under takfoten
        for i in range(ant):
            s = (i + .5) * L / ant
            c = A + d * s + ut * .115
            w, h = L / ant / 2 - .004, (.15, .19)[i % 2]
            P = [(-w, 0), (-w, -h + .045), (-w * .55, -h + .012), (0, -h), (w * .55, -h + .012), (w, -h + .045), (w, 0)]
            for sg in (1, -1):
                m.face([tuple(c + d * u + ut * .009 * sg + Vector((0, TAKFOT - .01 + v, 0))) for u, v in P], [((u + i) / TILE, v / TILE) for u, v in P], tuple(ut * sg), GRON if i % 2 else VIT, L01)
            for (u0, v0), (u1, v1) in zip(P, P[1:]):
                nv = (d * (v0 - v1) + Vector((0, u1 - u0, 0)))
                nv = nv if nv.y < 0 or abs(nv.y) < 1e-6 and nv.dot(d) * u0 > 0 else -nv
                m.face([tuple(c + d * u + ut * o + Vector((0, TAKFOT - .01 + v, 0))) for u, v, o in ((u0, v0, .009), (u1, v1, .009), (u1, v1, -.009), (u0, v0, -.009))], [(0, 0), (.02, 0), (.02, .01), (0, .01)], tuple(nv.normalized()), GRON if i % 2 else VIT, L0)
        m.face([q(0, TAKFOT - .01)[:1] + (TAKFOT - .12,) + q(0, 0)[2:], q(L, 0)[:1] + (TAKFOT - .12,) + q(L, 0)[2:], q(L, TAKFOT), q(0, TAKFOT)], [(0, 0), (L / TILE, 0), (L / TILE, .06), (0, .06)], tuple(ut), GRON, L2)
        if k == 0:
            continue                                                        # öppningen mot trappan (+Z)
        kl(L / 2, L / 2 - .085, GOLV + .93, GOLV + .985, .038, GRON)       # räcket
        kl(L / 2, L / 2 - .085, GOLV + .985, GOLV + 1.0, .050, GRON, L01)
        kl(L / 2, L / 2 - .085, GOLV + .10, GOLV + .15, .028, VIT)
        ant, n0 = 17, len(m.f)
        for i in range(ant):
            s = .085 + (i + .5) * (L - .17) / ant
            c = A + d * s
            y0 = GOLV + .15
            kantig(m, c.x, c.z, [(.019, y0), (.019, y0 + .10), (.013, y0 + .13), (.026, y0 + .30), (.024, y0 + .40), (.013, y0 + .62), (.019, y0 + .66), (.019, y0 + .78)], 6, VIT, L0)
            kantig(m, c.x, c.z, [(.021, y0), (.021, y0 + .78)], 4, VIT, L1, vrid=yaw)
            if i % 2:
                kantig(m, c.x, c.z, [(.030, y0), (.030, y0 + .78)], 3, VIT, L2, vrid=yaw)
        lodrat(m, n0, (VIT,))
        kl(L / 2, L / 2 - .085, GOLV, GOLV + 1.0, .04, {"*": None}, ALL, "wood")
    # taket: svagt svängt plåttak med falsar
    T = kurva([(4.02, TAKFOT - .02), (3.30, 3.90), (2.40, 4.22), (1.50, 4.62), (.75, 5.08), (.34, TOPP)], 3)
    kantig(m, 0, 0, T, 8, TAK, L01, vrid=G8)
    kantig(m, 0, 0, T[::4] + [T[-1]], 8, TAK, L2, vrid=G8)
    kantig(m, 0, 0, [(4.03, TAKFOT - .12), (4.045, TAKFOT - .11), (4.045, TAKFOT - .015), (4.02, TAKFOT)], 8, GRON, vrid=G8)
    for k in range(8):                                                      # innertaket: bräder, svagt lutande
        a, b_ = G8 + k * pi / 4, G8 + (k + 1) * pi / 4
        P = [(R * sin(v), y, R * cos(v)) for R, y, v in ((4.03, TAKFOT - .12, a), (4.03, TAKFOT - .12, b_), (3.2, TAKFOT - .02, b_), (3.2, TAKFOT - .02, a))]
        m.face(P, [(p[0] / TILE, p[2] / TILE) for p in P], (0, -1, 0), VIT, ALL)
        P = [(R * sin(v), y, R * cos(v)) for R, y, v in ((3.2, TAKFOT - .02, a), (3.2, TAKFOT - .02, b_), (.02, 4.30, b_), (.02, 4.30, a))]
        m.face(P, [((p[0] * cos((a + b_) / 2) - p[2] * sin((a + b_) / 2)) / TILE, math.hypot(p[0], p[2]) / TILE) for p in P], (-sin((a + b_) / 2) * .2, -1, -cos((a + b_) / 2) * .2), VIT, ALL)
        ror(m, [((R + .004) * sin(a), y + .012, (R + .004) * cos(a)) for R, y in T], lambda t: .026, TAK, kant=(6, 4, 3))      # nocken
        c = (a + b_) / 2
        e, u = Vector((sin(c), 0, cos(c))), Vector((cos(c), 0, -sin(c)))
        for j in range(-4, 5):                                              # stående falsar, slutar vid nocken
            o = j * .345
            S = [(R, y) for R, y in T if R * sin(G8) > abs(o) + .02]
            if len(S) > 1:
                ror(m, [tuple(e * (R * cos(G8)) + u * o + Vector((0, y + .008, 0))) for R, y in S], lambda t: .011, TAK, L01, (4, 3, 3))
    kantig(m, 0, 0, [(.36, TOPP - .02), (.40, TOPP), (.40, TOPP + .05), (.30, TOPP + .09)], 8, GRON, vrid=G8)
    svarv(m, [kurva([(.30, TOPP + .08), (.20, TOPP + .17), (.09, TOPP + .26), (.07, TOPP + .36), (.15, TOPP + .46), (.17, TOPP + .56), (.10, TOPP + .68), (.035, TOPP + .78), (.022, TOPP + 1.0), (.004, TOPP + 1.32)], 3)], TAK)
    cylkol8(m, 4.0, TAKFOT - .10, TAKFOT + .25, "metal", 3.35)
    cylkol8(m, 3.35, TAKFOT + .25, 4.62, "metal", 1.55)
    cylkol8(m, 1.55, 4.62, TOPP + .5, "metal", .2)
    m.build()


def cylkol8(m, r0, y0, y1, gm, r1=None):
    P = [[(q * sin(G8 + k * pi / 4), y, q * cos(G8 + k * pi / 4)) for k in range(8)] for q, y in ((r0, y0), (r1 or r0, y1))]
    m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 8], P[1][(i + 1) % 8], P[1][i]] for i in range(8)], mid(P[0] + P[1]), GM[gm]))


# ---------------------------------------------------------------- dammen
VATTEN, KANT = .33, .43
form = lambda a: 1 + .13 * cos(2 * a + .5) + .07 * sin(3 * a + 1.1) + .025 * sin(5 * a)
strand = lambda a, d=0.: ((2.55 * form(a) + d) * sin(a), (1.72 * form(a) + d) * cos(a))


def damm():
    m, rng = M("Damm"), random.Random(11)
    VARV = (72, 48, 28)
    P = lambda a, d, y: (strand(a, d)[0], y, strand(a, d)[1])
    for l in ALL:
        n = VARV[l]
        ring = lambda R, sg, mat: yta(m, [[P(2 * pi * i / n, d + .02 * sin(9 * 2 * pi * i / n + 7 * y), y) for i in range(n)] for d, y in R], mat, l, sg)
        ring([(.52, -1.30), (.36, -.30), (.30, .10), (.26, .30)], -1, "DammStenMork")
        ring([(.02, .36), (-.06, .27), (-.20, .22), (-.60, .20)], -1, "DammBotten")
        kr = [strand(2 * pi * i / n, -.60) for i in range(n)]
        yta(m, [[(x * k, .20 - .01 * (1 - k), z * k) for x, z in kr] for k in (1, .6, .25, 1e-4)], "DammBotten", l, -1)      # mitten skalas inåt: med avdrag korsar ringarna varandra och det blir hål
        #    # ytan måste vara vänd uppåt: annars syns den inte och håller inte undan gräset
        yta(m, [[(x, .31, z) for x, _, z in (P(2 * pi * i / n, d, 0) for i in range(n))] for d in (.27, .0)], "DammStenMork", l, -1)
    # stenarna runt kanten: två skift, inget är lika
    M_ = 720
    for y, d, bas, platt0 in ((.365, .16, .235, .085), (.20, .27, .22, .10), (.03, .34, .24, .115), (-.16, .38, .25, .12)):
        B_ = [strand(2 * pi * i / M_, d) for i in range(M_ + 1)]
        S_ = [0.]
        for p, q in zip(B_, B_[1:]):
            S_.append(S_[-1] + math.dist(p, q))
        n = round(S_[-1] / (bas * 1.62))                                    # jämnt efter längden: sten mot sten
        o = rng.random()
        for i in range(n):
            t = ((i + o + rng.uniform(-.08, .08)) % n) / n * S_[-1]
            j = min(M_ - 1, next(k for k in range(M_) if S_[k + 1] >= t))
            (x, z), (x1, z1) = B_[j], B_[j + 1]
            kluven(m, (x, y + rng.uniform(-.012, .012), z), (bas * rng.uniform(.98, 1.22), platt0 * rng.uniform(.98, 1.25), .185 * rng.uniform(.9, 1.1)), rng, rng.choice(("DammSten", "DammSten", "DammStenMork", "MurRod", "MurLjus")), ALL if y > 0 else L01, varv=((11, 7), (8, 5), (5, 3)), vrid=math.atan2(-(z1 - z), x1 - x) + rng.uniform(-.08, .08))
    for x, z, s in ((1.75, -.75, .26), (-1.55, .72, .20), (1.32, -1.05, .17)):      # några stenar i vattnet
        knol(m, (x, .18, z), (s * 1.2, s, s), rng, "DammStenVat", ALL, varv=((11, 7), (8, 5), (5, 3)), ojamn=.18, vrid=rng.uniform(0, 3), kantig=.3)
    N = 18
    for i in range(N):                                                      # kollision: muren i bitar
        a, b = 2 * pi * i / N, 2 * pi * (i + 1) / N
        Q = [[P(v, d, y) for v, d in ((a, -.02), (a, .33), (b, .33), (b, -.02))] for y in (-1.3, KANT)]
        m.col.append(([Q[0], Q[1]] + [[Q[0][j], Q[0][(j + 1) % 4], Q[1][(j + 1) % 4], Q[1][j]] for j in range(4)], mid(Q[0] + Q[1]), GM["concrete"]))
    Q = [[P(2 * pi * i / 10, -.02, y) for i in range(10)] for y in (-1.3, -.03)]
    m.col.append(([Q[0], Q[1]] + [[Q[0][j], Q[0][(j + 1) % 10], Q[1][(j + 1) % 10], Q[1][j]] for j in range(10)], mid(Q[0] + Q[1]), GM["concrete"]))
    m.build()
    m = M("Damm_Vatten")
    m.usage = ()
    for l in ALL:
        n = VARV[l]
        vag = lambda x, z: .0022 * sin(5.1 * x + 2.2 * z) + .0016 * sin(-3.3 * x + 6.4 * z + 1)
        yta(m, [[(x * k, VATTEN + (vag(x * k, z * k) if l < 2 else 0), z * k) for x, z in (strand(2 * pi * i / n, .15) for i in range(n))] for k in ((1, .85, .7, .55, .4, .25, .12, 1e-4) if l < 2 else (1, .5, 1e-4))], "FontVatten", l, -1)
    m.build()


B4 = lambda n: ("Blom4", (lambda q: ((q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])))(blom4_tex.uv(n)), 1.)


def flytblad(m, c, R, vr, typ, rng, lods):
    """Näckrosblad: rund skiva med skåra, svagt vågig, kanten en aning upp."""
    _, H, _ = B4(typ)
    c = Vector(c)
    lyft = rng.uniform(.0, .05) * R
    for l in lods:
        N, ringar = ((18, (0, .55, 1)), (11, (0, 1)), (7, (0, 1)))[l]
        def P(t, k):
            a = .17 + (2 * pi - .34) * t
            q = k * R * (1 + .025 * sin(5 * a + vr))
            if k == 0:
                a = pi
            y = .004 + lyft * k * k * max(0, sin(a + vr)) + .006 * R * k * sin(6 * a) + (.012 * R * k if k == 1 else 0)
            return c + Vector((q * sin(a + vr), y, q * cos(a + vr))), bland(H, .5 + .49 * k * sin(a), .5 + .49 * k * cos(a))
        for k0, k1 in zip(ringar, ringar[1:]):
            for i in range(N):
                Q = [P(i / N, k0), P((i + 1) / N, k0), P((i + 1) / N, k1), P(i / N, k1)]
                Q = Q[1:] if k0 == 0 else Q
                m.yta([tuple(q[0]) for q in Q], [q[1] for q in Q], [(0, 1, 0)] * len(Q), "Blom4", [.0] * len(Q), (l,), ut=(0, 1, 0))


def nackros(m, c, R, rng, farg, oppen=1.):
    c = Vector(c)
    for l in ALL:
        varv = (((4, 8, 1.02, "foder", .16), (9, 20, 1., farg, .15), (8, 40, .9, farg, .14), (7, 60, .74, farg, .12), (6, 78, .50, "stand", .07)), ((8, 20, 1., farg, .19), (7, 50, .85, farg, .18), (5, 78, .5, "stand", .12)), ((6, 28, 1., farg, .28), (4, 65, .7, farg, .24)))[l]
        for j, (n, lut, L, typ, b) in enumerate(varv):
            _, H, _ = B4(typ)
            for i in range(n):
                a = 2 * pi * (i + .5 * (j % 2)) / n + rng.uniform(-.06, .06)
                e, s = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
                v = math.radians(90 - (90 - lut) * oppen)
                seg = (3, 2, 1)[l]
                def P(x, t):
                    w = v + .45 * t
                    bred = b * R * 1.55 * sin(pi * min(1, .20 + .78 * t)) ** .8
                    p = c + e * (R * .06 + R * L * t * cos(w)) + Vector((0, R * L * t * sin(w) + .012, 0)) + s * bred * (x * 2 - 1)
                    nn = Vector((0, 1, 0)) * cos(w) - e * sin(w) * .8 + Vector((0, .55, 0))
                    return p + nn.normalized() * bred * .30 * (x * 2 - 1) ** 2, nn.normalized()
                for k in range(seg):
                    for x0, x1 in (((0, .5), (.5, 1)) if l == 0 else ((0, 1),)):
                        X = [(x0, k / seg), (x1, k / seg), (x1, (k + 1) / seg), (x0, (k + 1) / seg)]
                        Q = [P(*x) for x in X]
                        g = (Q[1][0] - Q[0][0]).cross(Q[3][0] - Q[0][0])
                        m.yta([tuple(q[0]) for q in Q], [bland(H, *x) for x in X], [tuple(q[1]) for q in Q], "Blom4", [.03] * 4, (l,), ut=g if g.dot(Q[0][1]) > 0 else -g)


VA = lambda x0, y0, x1, y1, fot="ner": r("VxVass", x0, y0, x1, y1, 800, 1600, fot)
VASSBLAD, VASSVIPPA, VASSSTRA = VA(248, 612, 360, 1590), VA(600, 955, 790, 1598), VA(103, 100, 195, 1500)


def ruggar(m, c, rad, n, rng, h0, h1, kaveldun):
    """Vass och kaveldun i en rugge, foten under vattnet."""
    for i in range(n):
        a, q = rng.uniform(0, 2 * pi), rad * math.sqrt(rng.random())
        f = Vector((c[0] + q * sin(a) * 1.5, .02, c[1] + q * cos(a)))
        H = rng.uniform(h0, h1)
        lut = Vector((rng.uniform(-.09, .09), 1, rng.uniform(-.09, .09))).normalized()
        lods = ALL if i % 3 == 0 else L01 if i % 3 == 1 else L0
        topp = f + lut * H
        kav = i < kaveldun
        w = (0., .85)
        for k in range(2 if not kav else 1):
            u = Vector((cos(a + k * pi / 2), 0, sin(a + k * pi / 2)))
            kort(m, f, lut, u, H, VASSSTRA, w, lods if k == 0 else L0, .016)
        if kav:
            _, HH, _ = B4("kolv")
            for l in lods:
                kn = (7, 5, 3)[l]
                for (y0, r0), (y1, r1) in zip(((-.20, .002), (-.19, .0125), (-.03, .0125), (-.02, .002)), ((-.19, .0125), (-.03, .0125), (-.02, .002))):
                    for j in range(kn):
                        b0, b1 = 2 * pi * j / kn, 2 * pi * (j + 1) / kn
                        E = [Vector((sin(b), 0, cos(b))) for b in (b0, b1)]
                        Q = [topp + lut * y0 + E[0] * r0, topp + lut * y0 + E[1] * r0, topp + lut * y1 + E[1] * r1, topp + lut * y1 + E[0] * r1]
                        m.yta([tuple(p) for p in Q], [bland(HH, x, y) for x, y in ((j / kn, .1), ((j + 1) / kn, .1), ((j + 1) / kn, .9), (j / kn, .9))], [tuple(E[k]) for k in (0, 1, 1, 0)], "Blom4", [.85] * 4, (l,), ut=E[0] + E[1])
        elif i % 2:
            kort(m, topp - lut * .10, lut + Vector((rng.uniform(-.2, .2), 0, rng.uniform(-.2, .2))), (cos(a), .2, sin(a)), .24, VASSVIPPA, (.8, 1.), lods, None, .15)
        for k in range(3 if kav else 5):                                    # bladen
            b = a + 2.4 * k
            e = Vector((sin(b), 0, cos(b)))
            t = rng.uniform(.05, .25) if kav else .25 + .13 * k
            kort(m, f + lut * H * t, lut * (1.8 if kav else .95) + e * .55, e * -1 + Vector((0, .8, 0)), H * (.62 if kav else .30) * rng.uniform(.85, 1.1), VASSBLAD, (.85 * t, 1.), lods if k < 3 else L0, .021 if kav else .026, -.42, 3 if kav else 2)


def dammvaxter():
    m, rng = V("Damm_Vaxter"), random.Random(21)
    tagna = [(0, -.35, .75), (0, .10, .98)]                                                # fri plats för Näcken i mitten bak
    grupper = [(-1.25, -.35), (1.15, .55), (-.35, .85), (1.45, -.35), (-1.55, .35)]
    n = 0
    for f in range(900):
        gx, gz = grupper[f % 5]
        R = rng.choice((.17, .15, .13, .11, .09))
        x, z = gx + rng.gauss(0, .38), gz + rng.gauss(0, .26)
        a = math.atan2(x / 2.55, z / 1.72)
        if math.hypot(x, z) > math.hypot(*strand(a, -.10)) - R or any(math.hypot(x - p, z - q) < s + R * .93 for p, q, s in tagna):
            continue
        tagna.append((x, z, R * .93))
        flytblad(m, (x, VATTEN + .004, z), R, rng.uniform(0, 6.28), rng.choices(("blad1", "blad2", "blad3"), (6, 2, 1))[0], rng, ALL)
        n += 1
        if n >= 46:
            break
    for i, (x, z, farg, o) in enumerate(((-1.10, -.52, "vit", 1), (-1.42, -.18, "vit", .75), (1.02, .72, "vit", 1), (1.40, .38, "rosa", 1), (-.25, .98, "vit", .9), (1.62, -.30, "rosa", .7), (-1.62, .30, "vit", 1), (-.62, .78, "vit", .35))):
        nackros(m, (x, VATTEN + .012, z), .085 if o > .5 else .070, rng, farg, o)
    ruggar(m, (-1.55, -.72), .33, 34, rng, 1.05, 1.55, 9)
    ruggar(m, (.95, -1.12), .24, 20, rng, .95, 1.35, 0)
    r2, driv = random.Random(77), (rng.uniform(0, 6), 2.3, 4.4)             # nedblåsta löv: vinden har samlat de flesta vid kanten på några ställen
    for i in range(64):
        a = r2.gauss(driv[i % 3], .34) if i % 4 else r2.uniform(0, 6.28)
        x, z = strand(a, -.05 - (abs(r2.gauss(0, .10)) if i % 4 else r2.uniform(.1, 1.1)))
        flytblad(m, (x, VATTEN + .006, z), r2.uniform(.020, .038), r2.uniform(0, 6.28), "blad3", r2, L01)
    m.build()


# ---------------------------------------------------------------- bron
SP, BH, BB = 2.45, .56, .86                                                 # halva spannet, stigning, halva bredden
brohojd = lambda x: .16 + BH * (1 - (x / SP) ** 2)


def bro():
    m, rng = M("Trabro"), random.Random(6)
    TRA, RACK, STEN = "BroTra", "BroRacke", "DammSten"
    lut = lambda x: math.atan(-2 * BH * x / SP ** 2)

    def bit(x, z0, z1, y0, y1, bx, mat, lods=ALL, dy=0.):
        """Tvärgående kloss som följer bågens lutning; y räknas vinkelrätt mot bågen."""
        a = lut(x)
        P = [(z0, u, v) for u, v in ((-bx, y0), (bx, y0), (bx, y1), (-bx, y1))]
        Q = [[(x + u * cos(a) - v * sin(a), brohojd(x) + dy + u * sin(a) + v * cos(a), z) for _, u, v in P] for z in (z0, z1)]
        m.solid([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 4], Q[1][(i + 1) % 4], Q[1][i]] for i in range(4)], mat, lods, None)
    n = 36
    for i in range(n):                                                      # plankorna
        x = -SP + (i + .5) * 2 * SP / n
        bit(x, -BB - rng.uniform(-.008, .012), BB + rng.uniform(-.008, .012), -.045, rng.uniform(-.003, .003), SP / n - .005, TRA, L01)
    for i in range(12):
        bit(-SP + (i + .5) * SP / 6, -BB, BB, -.045, 0, SP / 12, TRA, L2)
    seg = lambda n: [-SP + 2 * SP * i / n for i in range(n + 1)]

    def bage(z, bz, y0, y1, mat, lods, delar=(18, 12, 6), x0=-SP, x1=SP, bas=brohojd):
        for l in lods:
            X = [x0 + (x1 - x0) * i / delar[l] for i in range(delar[l] + 1)]
            for a, b in zip(X, X[1:]):
                Q = [[(x, bas(x) + y, zz) for zz, y in ((z - bz, y0), (z + bz, y0), (z + bz, y1), (z - bz, y1))] for x in (a, b)]
                for q, nn in ((0, (0, -1, 0)), (1, (0, 0, 1)), (2, (0, 1, 0)), (3, (0, 0, -1))):
                    P = [Q[0][q], Q[0][(q + 1) % 4], Q[1][(q + 1) % 4], Q[1][q]]
                    N = [Vector(nn) if nn[1] == 0 else Vector((-math.tan(lut(p[0])), 1, 0)).normalized() * nn[1] for p in P]
                    m.face(P, [(p[0] / TILE, (p[1] + p[2]) / TILE) for p in P], tuple((N[0] + N[2]).normalized()), mat, (l,), [tuple(v) for v in N])
            for x, sg in ((x0, -1), (x1, 1)):
                m.face([(x, bas(x) + y, zz) for zz, y in ((z - bz, y0), (z + bz, y0), (z + bz, y1), (z - bz, y1))], [(0, 0), (.1, 0), (.1, .1), (0, .1)], (sg, 0, 0), mat, (l,))
    for z in (-.62, 0, .62):                                                # bärande bågar
        bage(z, .055, -.27, -.045, TRA, ALL if z else L01)
    for sz in (-1, 1):
        z = sz * (BB + .01)
        bage(z, .024, -.20, -.02, RACK, ALL)                                # kantbräda utanpå
        n0 = len(m.f)
        for i in range(6):                                                  # stolparna står i lod
            x = -SP + .16 + i * (2 * SP - .32) / 5
            y = brohojd(x)
            ztt = z + sz * .064
            m.box(x - .042, x + .042, y - .24, y + 1.02, ztt - .040, ztt + .040, RACK, col=None)
            kantig(m, x, ztt, [(.075, y + 1.02), (.075, y + 1.035), (.0001, y + 1.085)], 4, RACK, L01, vrid=pi / 4)
            for yy in (y - .16, y - .06):
                kula(m, x, yy, ztt + sz * .040, .011, "TorgJarn", L0, 1.)
        lodrat(m, n0, (RACK,))
        zr = z + sz * .064
        bage(zr, .046, .945, .990, RACK, ALL, x0=-SP + .02, x1=SP - .02)     # ledstång och mellanslå
        bage(zr, .018, .50, .59, RACK, ALL, x0=-SP + .16, x1=SP - .16)
        for i in range(5):                                                  # kryss mellan stolparna
            xa, xb = (-SP + .16 + k * (2 * SP - .32) / 5 for k in (i, i + 1))
            for (a, ya), (b, yb) in (((xa, .09), (xb, .50)), ((xa, .50), (xb, .09))):
                d = .011 if ya < yb else -.011
                m.beam((a + .03, brohojd(a) + ya, zr + d), (b - .03, brohojd(b) + yb, zr + d), .020, .050, RACK, L01, None)
        for i in range(6):
            a, b = -SP + 2 * SP * i / 6, -SP + 2 * SP * (i + 1) / 6
            Q = [[(x, brohojd(x) + y, zz) for zz, y in ((zr - .05, -.2), (zr + .05, -.2), (zr + .05, 1.0), (zr - .05, 1.0))] for x in (a, b)]
            m.col.append(([Q[0], Q[1]] + [[Q[0][j], Q[0][(j + 1) % 4], Q[1][(j + 1) % 4], Q[1][j]] for j in range(4)], mid(Q[0] + Q[1]), GM["wood"]))
    for i in range(10):                                                     # gångbanans kollision
        a, b = -SP + 2 * SP * i / 10, -SP + 2 * SP * (i + 1) / 10
        Q = [[(x, brohojd(x) + y, zz) for zz, y in ((-BB, -.2), (BB, -.2), (BB, 0), (-BB, 0))] for x in (a, b)]
        m.col.append(([Q[0], Q[1]] + [[Q[0][j], Q[0][(j + 1) % 4], Q[1][(j + 1) % 4], Q[1][j]] for j in range(4)], mid(Q[0] + Q[1]), GM["wood"]))
    for sx in (-1, 1):                                                      # landfästen: huggen sten i skift, med en trampsten framför
        xs = lambda a, b: sorted((sx * a, sx * b))
        for j, (y0, y1) in enumerate(((-1.30, -.86), (-.86, -.46), (-.46, -.12), (-.12, .115))):
            z, slut = -1.06, 1.06
            while z < slut - .01:
                b = min(rng.uniform(.42, .72), slut - z)
                b = slut - z if slut - z - b < .25 else b
                x0, x1 = xs(SP - .16 - rng.uniform(0, .025), SP + .34 + rng.uniform(0, .02))
                m.box(x0, x1, y0 + .006, y1 - .006, z + .006, z + b - .006, STEN if rng.random() < .6 else "DammStenMork", col=None)
                z += b
        x0, x1 = xs(SP - .13, SP + .31)
        m.box(x0, x1, -1.30, .10, -1.03, 1.03, "DammBotten", col="concrete")
        x0, x1 = xs(SP + .004, SP + .345)
        m.box(x0, x1, .115, .158, -1.0, 1.0, STEN, col="concrete")
        x0, x1 = xs(SP + .36, SP + .92)
        m.box(x0, x1, -.55, .055, -.80, .80, STEN, col="concrete")
    m.build()


# ---------------------------------------------------------------- häcken
AV = lambda *a, fot="ner": r("VxAvenbok", *a, 800, 800, fot)
SKOTT = (AV(628, 563, 700, 628), AV(638, 640, 712, 718), AV(712, 700, 786, 778), AV(720, 575, 782, 620), AV(726, 636, 786, 676))
MATTA = (AV(318, 330, 450, 470), AV(290, 440, 445, 610), AV(330, 380, 470, 540), AV(66, 40, 290, 200), AV(470, 470, 605, 632, fot="upp"))
HB, HH = .32, 1.28                                                          # halva djupet, höjden


def bekla(m, ytor, rng, tat=1., MATTA=MATTA, SKOTT=SKOTT, vissna=1.):
    """Klär ytor med löv. ytor = [(f(u, v) -> (punkt, normal), area)]. Några vissna löv i klungor, och skotten som hunnit växa sedan klippningen."""
    torr = [(rng.uniform(0, 9), rng.uniform(0, 9)) for _ in range(3)]
    vissen = lambda p: sum(sin(3.1 * p.x + a) * sin(3.7 * p.y + b) * cos(2.9 * p.z + a - b) for a, b in torr) / 3
    byt = lambda ruta, p: ("VxAvenTorr", *ruta[1:]) if rng.random() < (.30 if vissen(p) > .42 else .025) * vissna else ruta
    for f, yt in ytor:
        for l, (n, h0, h1) in ((0, (78, .20, .28)), (1, (34, .32, .43)), (2, (13, .52, .68))):
            b_ = math.dist(f(0, .5)[0], f(.5, .5)[0]) + math.dist(f(.5, .5)[0], f(1, .5)[0])
            nu = max(1, round(b_ * math.sqrt(n * tat)))
            nv = max(1, round(yt * n * tat / nu))
            for k in range(nu * nv):
                p, no = f((k % nu + .5 + rng.uniform(-.45, .45)) / nu, (k // nu + .5 + rng.uniform(-.45, .45)) / nv)
                p, no = Vector(p), Vector(no)
                s = no.cross(Vector((0, 1, 0)))
                s = s.normalized() if s.length > .1 else Vector((1, 0, 0))
                u = s.cross(no) if abs(no.y) < .9 else Vector((0, 0, 1))
                a = rng.uniform(-1.3, 1.3) if abs(no.y) < .9 else rng.uniform(0, 6.28)
                langs = (u * cos(a) + s * sin(a) + no * rng.uniform(.08, .42)).normalized()
                h = rng.uniform(h0, h1)
                ut = (no + Vector((rng.uniform(-.35, .35), rng.uniform(-.1, .5), rng.uniform(-.35, .35)))).normalized()
                ruta = byt(rng.choice(MATTA), p)
                kort(m, p - langs * h * .5 - no * .035, langs, ut, h, ruta, (.10, .32), (l,), None, .10 if l == 0 else 0, 1, 0, .25, no)
            if l == 0:                                                      # små skott som sticker ut: nyklippt men levande
                for _ in range(int(yt * 34 * tat)):
                    p, no = f(rng.random(), rng.random())
                    no = Vector(no)
                    d = (no + Vector((rng.uniform(-.5, .5), rng.uniform(.1, .9), rng.uniform(-.5, .5)))).normalized()
                    kort(m, Vector(p) - no * .03, d, Vector((rng.uniform(-1, 1), .6, rng.uniform(-1, 1))), rng.uniform(.07, .115) if rng.random() < .85 else rng.uniform(.14, .22), byt(rng.choice(SKOTT), Vector(p)), (.15, .5), (0,), None, .1, 1, 0, .4, no)


def rektyta(o, a, b, n):
    o, a, b, n = map(Vector, (o, a, b, n))
    buk = lambda u, v: (.020 * sin(7 * u + 3 * v) + .016 * sin(11 * v + 2) + .014 * sin(17 * u + 5 * v + 1)) * sin(pi * min(1, max(0, u))) ** .3      # klippt för hand: inte spikrak, men lika i ändarna så att bitarna möts
    return (lambda u, v: (o + a * u + b * v + n * buk(u, v), n)), a.length * b.length


def ladytor(x0, x1, z0, z1, y0, y1, vilka="xXzZY"):
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    alla = {"x": ((x0, y0, z0), (0, 0, dz), (0, dy, 0), (-1, 0, 0)), "X": ((x1, y0, z0), (0, 0, dz), (0, dy, 0), (1, 0, 0)), "z": ((x0, y0, z0), (dx, 0, 0), (0, dy, 0), (0, 0, -1)),
            "Z": ((x0, y0, z1), (dx, 0, 0), (0, dy, 0), (0, 0, 1)), "Y": ((x0, y1, z0), (dx, 0, 0), (0, 0, dz), (0, 1, 0)), "y": ((x0, y0, z0), (dx, 0, 0), (0, 0, dz), (0, -1, 0))}
    return [rektyta(*alla[k]) for k in vilka]


def karna(m, x0, x1, z0, z1, y0, y1, i=.055, bx=True):
    """Mörk kärna innanför löven, och kollision."""
    m.box(x0 + (i if bx else 0), x1 - (i if bx else 0), y0, y1 - i, z0 + i, z1 - i, "HackKarna", col=None)
    lada(m, x0, x1, y0, y1, z0, z1, "wood")


def stammar(m, pts, rng):
    for x, z in pts:                                                        # stammarna syns nertill
        ror(m, [(x, -.35, z), (x + rng.uniform(-.02, .02), .10, z), (x + rng.uniform(-.05, .05), .32, z)], lambda t: .017 - .005 * t, "GardTra", L01, (6, 4, 3))


def hack():
    for namn, lador, fria in (("Hack_Rak", [(-1, 1, -HB, HB)], ["xXzZY"]), ("Hack_Horn", [(-1, HB, -HB, HB), (-HB, HB, HB, 1)], ["xXzZY", "xXZY"])):
        m, rng = V(namn), random.Random(5)
        m.usage = M.usage
        for (x0, x1, z0, z1), f in zip(lador, fria):
            karna(m, x0, x1, z0, z1, -.5, HH)
            bekla(m, ladytor(x0, x1, z0, z1, .02, HH, f), rng)
        m.build()
    # porten: två stammar som växer ihop till en båge, 1,3 m fri öppning och 2,15 m i tak
    m, rng = V("Hack_Port"), random.Random(9)
    m.usage = M.usage
    RI, RY, YC, D = .65, 1.27, 1.52, .36
    ytor = []
    for s in (-1, 1):
        x0, x1 = sorted((s * RI, s * RY))
        karna(m, x0, x1, -D, D, -.95, YC, bx=True)
        ytor += ladytor(x0, x1, -D, D, .02, YC, "xXzZ")
    n = 12
    e = lambda a, R: (R * cos(a), YC + R * sin(a))
    for i in range(n):
        a, b = pi * i / n, pi * (i + 1) / n
        for R, sg in ((RI + .055, -1), (RY - .055, 1)):
            P = [(*e(v, R), z) for v, z in ((a, -D + .055), (b, -D + .055), (b, D - .055), (a, D - .055))]
            m.face(P, [(0, 0), (.1, 0), (.1, .3), (0, .3)], (sg * cos((a + b) / 2), sg * sin((a + b) / 2), 0), "HackKarna")
        for z, sg in ((-D + .055, -1), (D - .055, 1)):
            P = [(*e(v, R), z) for v, R in ((a, RI + .055), (a, RY - .055), (b, RY - .055), (b, RI + .055))]
            m.face(P, [(p[0] / TILE, p[1] / TILE) for p in P], (0, 0, sg), "HackKarna")
        if i % 2 == 0:
            c = pi * (i + 2) / n
            Q = [[(*e(v, R), z) for v, R in ((a, RI), (a, RY), (c, RY), (c, RI))] for z in (-D, D)]
            m.col.append(([Q[0], Q[1]] + [[Q[0][j], Q[0][(j + 1) % 4], Q[1][(j + 1) % 4], Q[1][j]] for j in range(4)], mid(Q[0] + Q[1]), GM["wood"]))
    ytor.append((lambda u, v: ((*e(pi * u, RY), -D + 2 * D * v), (cos(pi * u), sin(pi * u), 0)), pi * RY * 2 * D))
    ytor.append((lambda u, v: ((*e(pi * u, RI), -D + 2 * D * v), (-cos(pi * u), -sin(pi * u), 0)), pi * RI * 2 * D))
    for s in (-1, 1):
        ytor.append((lambda u, v, s=s: ((*e(pi * u, math.sqrt(RI ** 2 + (RY ** 2 - RI ** 2) * v)), s * D), (0, 0, s)), pi * (RY ** 2 - RI ** 2) / 2))
    bekla(m, ytor, rng)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("paviljong", paviljong), ("damm", damm), ("vaxter", dammvaxter), ("bro", bro), ("hack", hack)):
        if not VAL or n in VAL:
            f()
    mo.spara()
