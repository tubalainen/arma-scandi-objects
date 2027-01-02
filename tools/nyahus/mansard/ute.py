"""Huset med brutet tak, utsidan: panel, sockel, tak, kupor, förstukvist, köksingång. x = husets x, y = husets z (framsidan mot +), z = höjd."""
import math
from form import *  # noqa: F401,F403
import form
import importlib.util
from pathlib import Path as _P
_s = importlib.util.spec_from_file_location("verk_ute", _P(__file__).resolve().parents[1] / "verkstad/ute.py"); V = importlib.util.module_from_spec(_s); _s.loader.exec_module(V)
vid, lok, fall, bradkant, VAGG, vagglampa = V.vid, V.lok, V.fall, V.bradkant, V.VAGG, V.vagglampa
from plan import *  # noqa: F401,F403,E402
import plan as P_  # noqa: E402
tak, FO, PL_, TE = P_.tak, "mhfod", "mhplat", "ntegel"
hojd = lambda z: .02 + .94 * max(0, min(1, (z - .42) / 7.1))
PLAN = {"n": NZ, "s": -NZ, "o": BX, "v": -BX}


def kolp(Q, d, typ="wood"):
    """Kollision: konvex månghörning Q (x, y, z) utdragen med vektorn d."""
    if form.LOD: return
    A = [E(form.T[-1] @ Vector(q)) for q in Q]; B_ = [E(form.T[-1] @ (Vector(q) + Vector(d))) for q in Q]; n = len(A)
    MOD_ = form.MOD; MOD_.col.append(([A, B_, *[[A[i], A[(i + 1) % n], B_[(i + 1) % n], B_[i]] for i in range(n)]], [sum(p[i] for p in A + B_) / (2 * n) for i in range(3)], GM[typ]))


def brytl(L): return lambda x: next((ya + (yb - ya) * (x - a) / (b - a) for (a, ya), (b, yb) in zip(L, L[1:]) if x <= b + 1e-6), L[-1][1]) if x >= L[0][0] else L[0][1]


def panel(r, plan, topp, hal=(), bot=.42, steg=.205, kolla=True):
    """Lockpanel. topp = [(läge i husets mått, höjd)...] från vänster till höger, bot = höjd eller likadan lista. Spik i varje knick, så takets brott följs."""
    s = VAGG[r][1]; TL = sorted((s * a, h) for a, h in topp); BL = sorted((s * a, h) for a, h in bot) if isinstance(bot, list) else [(TL[0][0], bot), (TL[-1][0], bot)]; zt, zb = brytl(TL), brytl(BL)
    lo, hi = TL[0][0], TL[-1][0]; H_ = [(*lok(r, h[0], h[1]), h[2], h[3]) for h in hal]; S = sorted({lo, hi, *(a for a, _ in TL + BL if lo <= a <= hi), *(min(max(v, lo), hi) for h in H_ for v in h[:2])}); fas = (abs(plan) * .37) % 1; n = max(1, round((hi - lo) / steg)); st = (hi - lo) / n; M1, M2 = "mhpan", "mhpan"
    def fria(a, b, d=0):
        m = (a + b) / 2; t = [((zb(a), zb(b)), (zt(a), zt(b)))]
        for h in sorted((h for h in H_ if h[0] - d < m < h[1] + d), key=lambda h: h[2]):
            u, v = t.pop(); t += [(u, (h[2],) * 2), ((h[3] + .4 * d,) * 2, v)]
        return [(u, v) for u, v in t if max(v[0] - u[0], v[1] - u[1]) > .02]
    with vid(r, plan):
        for p, q in zip(S, S[1:]):
            if q - p < .003: continue
            for u, v in fria(p, q):
                P = [(p, 0, u[0]), (q, 0, u[1]), (q, 0, max(v[1], u[1])), (p, 0, max(v[0], u[0]))]; P = [a for i, a in enumerate(P) if math.dist(a, P[i - 1]) > .002]
                if len(P) < 3: continue
                ruta(P, [(x[0] / 1.2 + fas, hojd(x[2])) for x in P], M1, (0, 1, 0))
                if kolla: kolp(P, (0, -T, 0))
        if form.LOD < 2:
            for i in range(n):
                x = lo + (i + .5) * st; b_ = .024
                for u, v in fria(x - b_, x + b_, .03):
                    u, v = max(u), min(v)
                    if v - u < .05: continue
                    o = i * .37 + fas
                    if form.LOD == 0: lada(x - b_, x + b_, -.004, .0185, u, v, M2, .003, adr=2, uv=lambda V, o=o: (V[0] / 1.2 + V[1] / 1.2 + o, hojd(V[2])))
                    else: [ruta(P, [(c[0] / 1.2 + o, hojd(c[2])) for c in P], M2, N) for P, N in (([(x - b_, .0185, u), (x + b_, .0185, u), (x + b_, .0185, v), (x - b_, .0185, v)], (0, 1, 0)), ([(x - b_, 0, u), (x - b_, .0185, u), (x - b_, .0185, v), (x - b_, 0, v)], (-1, 0, 0)), ([(x + b_, 0, u), (x + b_, .0185, u), (x + b_, .0185, v), (x + b_, 0, v)], (1, 0, 0)))]


def knut(x, y, sx, sy, z0, z1, b=.125):
    a = sorted((x - sx * b, x + sx * .034)); c = sorted((y - sy * .01, y + sy * .034)); lada(*a, *c, z0, z1, FO, .003, adr=2); a = sorted((x - sx * .01, x + sx * .0335)); c = sorted((y - sy * b, y - sy * .011)); lada(*a, *c, z0, z1 - .002, FO, .003, adr=2)


def foder(r, a, b, z0, z1, dorr=False):
    """Slätt foder med kronlist och fönsterbleck, och vita smygar genom hela väggen."""
    pl = PLAN[r]; a, b = lok(r, a, b); w = .115
    with vid(r, pl):
        for x0, x1 in ((a - w, a + .004), (b - .004, b + w)): lada(x0, x1, -.05, .030, z0 if dorr else z0 - .02, z1, FO, .004, adr=2)
        lada(a - w - .010, b + w + .010, -.05, .034, z1 - .004, z1 + w, FO, .004, adr=0); lada(a - w - .035, b + w + .035, -.02, .066, z1 + w - .002, z1 + w + .026, FO, .006, adr=0)
        if dorr:                                                                            # täcklister över karmens flisiga kanter, ute och inne
            m = (a + b) / 2
            for d0, d1, e, mt in ((-.0325, -.024, .630, FO), (-.226, -.2175, .628, "mhlist")):
                for s in (-1, 1): lada(*sorted((m + s * e, m + s * (b - a) / 2 - s * .001)), d0, d1, z0 + .02, z1 - .001, mt, .002, adr=2)
                lada(m - e - .001, m + e + .001, d0, d1, z1 - (.040 if mt == FO else .060), z1 - .002, mt, .002, adr=0)
        if not dorr:
            with at(0, 0, z0 - .022, rx=-7): lada(a - w - .02, b + w + .02, -.08, .078, 0, .014, PL_, .002)
            lada(a - w, b + w, -.01, .026, z0 - .125, z0 - .026, FO, .004, adr=0)
        for P, N in (([(a, 0, z0), (a, -T, z0), (a, -T, z1), (a, 0, z1)], (1, 0, 0)), ([(b, 0, z0), (b, -T, z0), (b, -T, z1), (b, 0, z1)], (-1, 0, 0)), ([(a, 0, z1), (b, 0, z1), (b, -T, z1), (a, -T, z1)], (0, 0, -1)), ([(a, 0, z0), (b, 0, z0), (b, -T, z0), (a, -T, z0)], (0, 0, 1))): ruta(P, [(p[0] + p[1], p[2] + p[1]) for p in P], "mhsteg" if dorr and N[2] > 0 else "mhlist", N)


def sockel(r, a, b, hal=(), topp=.40, ut=.035, bot=-.6):
    lo, hi = lok(r, a, b); S = [lo, *sorted(v for h in hal for v in lok(r, *h)), hi]
    with vid(r, PLAN[r]):
        for i in range(0, len(S), 2): lada(S[i], S[i + 1], -.06, ut, bot - .01 * (r in "ov"), topp - .002 * (i % 3) - .006 * (r in "ov"), "mhsock", .010, adr=0)
        lada(lo - .01, hi + .01, -.02, .055, topp - .012 * (r in "ov") - .004, topp + .028 - .004 * (r in "ov"), FO, .006, adr=0)                                 # droppbräda mellan sockel och panel


def takyta(P, zf, mat="mhtak", kolla=True, bort=.10):
    """Tegelyta: P = (x, y) i planet, zf höjden. Teglet ligger plant med bilden längs fallet."""
    gx, gy = zf(1, 0) - zf(0, 0), zf(0, 1) - zf(0, 0); L = math.sqrt(1 + gx * gx + gy * gy); n = (-gx, -gy, 1); X = [(x, y, zf(x, y)) for x, y in P]
    uv = (lambda p: (p[0] / 2.1, p[1] * L / 2.1)) if abs(gy) > abs(gx) else (lambda p: (p[1] / 2.1, p[0] * L / 2.1)); s = -1 if (gy if abs(gy) > abs(gx) else gx) > 0 else 1                          # bildens nedkant mot takfoten
    U = [(u, -v * s) for u, v in map(uv, P)]
    for i in range(1, len(X) - 1): ruta([X[0], X[i], X[i + 1]], [U[0], U[i], U[i + 1]], mat, n)
    if kolla: m = Vector(n).normalized() * -bort; kolp(X, tuple(m), "tiles")


def remsa_(P, Q, mat, n, k=1.):
    """Band mellan två linjer (punktlistor)."""
    for a, b, c, d in zip(P, P[1:], Q[1:], Q): w = math.dist(a, b); h = math.dist(b, c); ruta([a, b, c, d], [(0, 0), (w / k, 0), (w / k, h / k), (0, h / k)], mat, n)


def taket():
    X = BX + GAV; (y0, z0), (y1, z1), (y2, z2), (y3, z3) = TAK; plan_ = lambda a, za, b, zb, s: (lambda x, y: za + (zb - za) * (s * y - a) / (b - a)); K = KUPA
    for s in (1, -1):
        takyta([(-X, 0), (X, 0), (X, s * y1), (-X, s * y1)], plan_(y0, z0, y1, z1, s))
        for a, b in ((-X, -K), (K, X)):
            takyta([(a, s * y1), (b, s * y1), (b, s * y2), (a, s * y2)], plan_(y1, z1, y2, z2, s)); takyta([(a, s * y2), (b, s * y2), (b, s * y3), (a, s * y3)], plan_(y2, z2, y3, z3, s))
            h = .030; yf = s * (y3 - .03); lo, hi = sorted((yf, s * (y3 + .004))); lada(a, b, lo, hi, SOFF - .03, z3 - .012, FO, .005, adr=0)       # takfotsbräda, inklädd takfot
            ruta([(a, s * NZ, SOFF), (b, s * NZ, SOFF), (b, yf, SOFF), (a, yf, SOFF)], [(a, 0), (b, 0), (b, .5), (a, .5)], FO, (0, 0, -1)); lo, hi = sorted((s * (NZ - .03), s * (NZ + .05))); lada(a + GAV * (a < 0 and a == -X), b - GAV * (b == X), lo, hi, SOFF - .055, SOFF + .01, FO, .008, adr=0)
            for x, k in ((a, -1), (b, 1)):                                                                                  # takfotens gavlar och svankens ände
                P = [(x, s * NZ, SOFF - .03), (x, s * y3, SOFF - .03), (x, s * y3, z3 - .01), (x, s * NZ, tak(NZ) - .01)]; ruta(P, [(p[1], p[2]) for p in P], FO, (k, 0, 0))
        if form.LOD < 2:                                                                                                    # brottets plåtbeslag
            for a, b in ((-X, X),): lada(a, b, *sorted((s * (y1 - .07), s * (y1 + .045))), z1 - .004, z1 + .040, PL_, .012, adr=0)
    # vindskivor i tre stycken per takfall, och takets tjocklek på gaveln
    for sx in (-1, 1):
        for s in (-1, 1):
            L = [Vector((s * y, z)) for y, z in TAK]; nr_ = [Vector((s * (p[1] - q[1]), abs(q[0] - p[0]))).normalized() for p, q in zip(L, L[1:])]; H = []     # gerade skarvar: förskjutningen per knick
            for i, p in enumerate(L):
                if i == 0: H.append(Vector((0, 1 / nr_[0][1])))
                elif i == len(L) - 1: H.append(Vector((0, 1 / nr_[-1][1])))                                                       # lodrätt avskuren vid takfoten
                else: m = (nr_[i - 1] + nr_[i]).normalized(); H.append(m / m.dot(nr_[i]))
            for i in range(len(L) - 1):
                q = [L[i] + H[i] * .035, L[i + 1] + H[i + 1] * .035, L[i + 1] - H[i + 1] * .17, L[i] - H[i] * .17]; nr = Vector((0, nr_[i][0], nr_[i][1])); xy = (sx * (X + .024), sx * (X - .002))
                for x, k in zip(xy, (sx, -sx)): ruta([(x, *p) for p in q], [(p[0] + p[1], 0 if j < 2 else .2) for j, p in enumerate(q)], FO, (k, 0, 0))
                for j, k, n in ((0, 1, nr), (3, 2, -nr)): ruta([(xy[0], *q[j]), (xy[0], *q[k]), (xy[1], *q[k]), (xy[1], *q[j])], [(0, 0), (1, 0), (1, .03), (0, .03)], PL_ if j == 0 else FO, n)
                if i == len(L) - 2: ruta([(xy[0], *q[1]), (xy[0], *q[2]), (xy[1], *q[2]), (xy[1], *q[1])], [(0, 0), (.2, 0), (.2, .03), (0, .03)], FO, (0, s, 0))
                U = [(sx * BX, *(L[i] - H[i] * .05)), (sx * BX, *(L[i + 1] - H[i + 1] * .05)), (sx * X, *(L[i + 1] - H[i + 1] * .05)), (sx * X, *(L[i] - H[i] * .05))]; ruta(U, [(p[1], p[0]) for p in U], "mhtra", -nr)
    if form.LOD < 2:                                                                                                        # nockpannor
        n = round(2 * X / .36)
        for i in range(n):
            a = -X + i * 2 * X / n
            with at(a, 0, z0 - .045, ry=90): svarv([(.120, 0), (.126, .004), (.112, 2 * X / n + .03), (.106, 2 * X / n + .03)], "mhtak", 10, 60, tat=False)
    else: lada(-X, X, -.11, .11, z0 - .03, z0 + .07, "mhtak", 0)


def kupor():
    K, U = KUPA, KUPA + KE; zr = lambda x, y=0: KN - KP * abs(x)
    yv = lambda x: (lambda z: TAK[1][0] - (z - TAK[1][1]) / ((TAK[0][1] - TAK[1][1]) / TAK[1][0]) if z > TAK[1][1] else TAK[1][0] + (TAK[1][1] - z) * (TAK[2][0] - TAK[1][0]) / (TAK[1][1] - TAK[2][1]))(zr(x))   # där frontespisens tak möter stortaket
    xb = (KN - TAK[1][1]) / KP; yt = NZ + .36
    for s in (-1, 1): takyta([(0, yv(0)), (s * xb, TAK[1][0]), (s * U, yv(U)), (s * U, yt), (0, yt)], zr)
    for s in (-1, 1):
        bradkant((0, yt), (s * U, yt), lambda x, y: zr(x) - .03, (0, 1), h=.19, mat=FO, d=.05, t=.024); N = (s, 0)
        bradkant((s * U, yv(U) + .05), (s * U, yt), lambda x, y: zr(U), N, h=.13, mat=FO, d=-.012, t=.022)
        Q = [(0, NZ, zr(0) - .05), (s * U, NZ, zr(U) - .05), (s * U, yt, zr(U) - .05), (0, yt, zr(0) - .05)]; ruta(Q, [(p[0], p[1]) for p in Q], "mhtra", (-s * KP, 0, -1)); Q = [(s * K, 3.3, zr(K) - .05), (s * U, yv(U), zr(U) - .05), (s * U, NZ, zr(U) - .05), (s * K, NZ, zr(K) - .05)]; ruta(Q, [(p[0], p[1]) for p in Q], "mhtra", (-s * KP, 0, -1))
        if form.LOD < 2: lada(-.5, .5, 0, 0, 0, 0, FO, 0) if False else None
    if form.LOD < 2:                                                                                                        # frontespisens nock
        m = 9; L = (yt - yv(0)) / m
        for i in range(m):
            with at(0, yt - i * L, KN - .045, rx=90): svarv([(.114, 0), (.120, .004), (.106, L + .03), (.100, L + .03)], "mhtak", 10, 60, tat=False)
    if form.LOD < 2:                                                                                                        # ränndalarnas plåt
        for s in (-1, 1):
            A = [(0, yv(0)), (s * xb, TAK[1][0]), (s * U, yv(U))]
            for (xa, ya), (xc, yc) in zip(A, A[1:]): ror([(xa, ya, zr(xa) + .004), (xc, yc, zr(xc) + .004)], .034, PL_, 6)
    # väggar: framsida, kinder, baksida
    topp = lambda y: KN - KP * K - .05
    panel("n", NZ, [(-K, zr(K) - .05), (0, zr(0) - .05), (K, zr(K) - .05)], P_.hal("n", 3) + [h for h in P_.hal("n", 0, 3) if abs(h[0] + h[1]) < .5])
    zb = lambda y: BAK[0] + (NZ - abs(y)) * BAK[1]; ys = (TAK[0][1] - BAK[0] - NZ * BAK[1]) / ((TAK[0][1] - TAK[1][1]) / TAK[1][0] - BAK[1])
    panel("s", -NZ, [(-K, zb(NZ) - .03), (K, zb(NZ) - .03)], P_.hal("s", 3) + [h for h in P_.hal("s", 0, 3) if h[1] < K and h[0] > -K])
    for r, x in (("o", K), ("v", -K)):
        F = [(NZ, tak(NZ)), (TAK[2][0], TAK[2][1]), (TAK[1][0], TAK[1][1])]; panel(r, x, [(3.33, zr(K) - .05), (NZ, zr(K) - .05)], bot=[(a, h) for a, h in F] + [(3.33, tak(3.33))] if False else [(3.33, tak(3.33)), (TAK[2][0], TAK[2][1]), (NZ, tak(NZ))], steg=.2)
        panel(r, x, [(-ys, zb(ys) - .03), (-NZ, zb(NZ) - .03)], bot=[(-ys, tak(ys)), (-TAK[1][0], TAK[1][1]), (-TAK[2][0], TAK[2][1]), (-NZ, tak(NZ))], steg=.2)
    for sx in (-1, 1): knut(sx * K, NZ, sx, 1, tak(NZ) - .05, zr(K) - .10, .11); knut(sx * K, -NZ, sx, -1, tak(NZ) - .05, zb(NZ) - .07, .11)
    B_ = K + .22; PB = [(-B_, -ys + .0), (B_, -ys), (B_, -NZ - .30), (-B_, -NZ - .30)]; fall(PB, lambda x, y: zb(y), "y", mat=PL_, d=.035, steg=.52, e=.05); X = [(x, y, zb(y) + .03) for x, y in PB]; kolp(X, (0, 0, -.1), "metal")
    bradkant((-B_, -NZ - .30), (B_, -NZ - .30), lambda x, y: zb(y), (0, -1), h=.15, mat=FO, d=.03); [bradkant((s * B_, -ys + .3), (s * B_, -NZ - .30), lambda x, y: zb(y), (s, 0), h=.13, mat=FO, d=.03) for s in (-1, 1)]


def vaggarna():
    K = KUPA; g = lambda z: tak(z) - .05; G = [(-NZ, g(NZ)), (-TAK[2][0], g(TAK[2][0])), (-TAK[1][0], g(TAK[1][0])), (0, g(0)), (TAK[1][0], g(TAK[1][0])), (TAK[2][0], g(TAK[2][0])), (NZ, g(NZ))]
    for r in "ov": panel(r, PLAN[r], G, P_.hal(r))
    for r in "ns":
        for a, b in ((-BX, -K), (K, BX)): panel(r, PLAN[r], [(a, SOFF + .02), (b, SOFF + .02)], [h for h in P_.hal(r, 0, 3) if a <= h[0] and h[1] <= b])
    for sx in (-1, 1):
        for sy in (-1, 1): knut(sx * BX, sy * NZ, sx, sy, .425, SOFF - .03)
    for r, c, y, s in UT: w, h = MATT[s]; foder(r, c - w / 2, c + w / 2, y, y + h, s in "db")
    for r in "nsov":
        L = (NZ if r in "ov" else BX); sockel(r, -L - .028 * (r in "ns"), L + .028 * (r in "ns"), [])
    kol(-BX, BX, -NZ, NZ, -.6, F0 - .05, "concrete")
    with vid("o", BX): _lucka(0, 6.45)
    with vid("v", -BX): _lucka(0, 6.45)
    for x, y in ((-4.6, 0), (4.6, 0)): pass


def _lucka(x, z):
    """Liten vindslucka med spjälor högt på gaveln."""
    lada(x - .30, x + .30, -.02, .034, z - .36, z + .36, FO, .005); lada(x - .215, x + .215, .030, .037, z - .275, z + .275, "mhtra", .002)
    if form.LOD < 2: [lada(x - .215, x + .215, .033, .062, z - .26 + i * .078, z - .215 + i * .078, FO, .003, adr=0) for i in range(7)]


def ranna(a, b, y, z, sy, stup=()):
    """Hängränna (öppen halvrund) längs x, med stuprör vid ändarna."""
    R_ = .062; n = 8 if form.LOD == 0 else 4; K_1 = [(y + R_ * cos(pi * i / n + pi), z + R_ * sin(pi * i / n + pi)) for i in range(n + 1)]
    for (p, q), (u, v) in zip(K_1, K_1[1:]):
        m = (0, (p + u) / 2 - y, (q + v) / 2 - z)
        for s in (1, -1): ruta([(a, p + m[1] * .0 * s, q), (b, p, q), (b, u, v), (a, u, v)], [(0, 0), (b - a, 0), (b - a, .03), (0, .03)], PL_, tuple(s * c for c in m))
    if form.LOD < 2:
        for x in (a, b): platta_ = [(x, c, d) for c, d in K_1]; [ruta([platta_[0], platta_[i], platta_[i + 1]], [(0, 0), (.1, 0), (0, .1)], PL_, (k, 0, 0)) for i in range(1, n) for k in (1, -1)]
    for x in stup:
        w = sy * (NZ + .085); ror([(x, y, z - .05), (x, y, z - .16), (x, w, z - .50), (x, w, .32), (x, w + sy * .13, .20)], .040, PL_, 10, .07, 3)
        if form.LOD == 0: [lada(x - .052, x + .052, *sorted((sy * (NZ - .012), w + sy * .045)), h, h + .022, PL_, .003) for h in (1.0, 2.3)]


def farstu():
    """Förstukvisten: trägolv på stenfot, fyra stolpar, räcken, bänk på ena sidan och sadeltak av plåt."""
    W, D0, D1 = 1.30, NZ + .055, 5.95; G0 = F0 - .03; zr = lambda x, y=0: 3.62 - .44 * abs(x); S = "mhfod"
    lada(-W + .06, W - .06, D0, D1 - .06, -.6, .30, "mhsock", .012); lada(-W, W, D0 - .02, D1, .29, G0 - .03, "mhfod", .004, adr=0); kol(-W, W, NZ, D1, -.6, G0, "wood")
    m = 9 if form.LOD < 2 else 1
    for i in range(m): b = (D1 + .03 - D0) / m; lada(-W - .02, W + .02, D0 + i * b + .002, D0 + (i + 1) * b - .004, G0 - .034, G0, "mhtra", .004, adr=0)
    for i, h in enumerate((.28, .14)): a = D1 + .02 + i * .29; lada(-.72, .72, a, a + .31, -.3, h, "nbetong", .012)
    kolp([(-.72, D1, -.1), (-.72, D1, .40), (-.72, D1 + .62, .02), (-.72, D1 + .62, -.1)], (1.44, 0, 0), "concrete")
    for sx in (-1, 1):
        for y in (D1 - .12, NZ + .09): lada(sx * 1.17 - .06, sx * 1.17 + .06, y - .06, y + .06, G0 - .002, 2.86, S, .010, adr=2); kol(sx * 1.17 - .06, sx * 1.17 + .06, y - .06, y + .06, G0, 2.86, "wood")
        for z0, z1 in ((.92 + .42, .985 + .42), (.12 + .42, .165 + .42)): lada(sx * 1.17 - .032, sx * 1.17 + .032, NZ + .14, D1 - .17, z0, z1, S, .006, adr=1); lada(*sorted((sx * 1.12, sx * .76)), D1 - .15, D1 - .09, z0, z1, S, .006, adr=0)
        lada(sx * .735 - .04, sx * .735 + .04, D1 - .16, D1 - .08, G0 - .002, 1.45, S, .006, adr=2)
        if form.LOD < 2:
            for i in range(11): y = NZ + .22 + i * .131; lada(sx * 1.17 - .014, sx * 1.17 + .014, y - .030, y + .030, .58, 1.345, S, .003, adr=2)
            for i in range(3): x = sx * (.845 + i * .095); lada(x - .030, x + .030, D1 - .134, D1 - .106, .58, 1.345, S, .003, adr=2)
        kol(*sorted((sx * 1.13, sx * 1.21)), NZ + .1, D1 - .1, G0, 1.405, "wood"); kol(*sorted((sx * .70, sx * 1.17)), D1 - .16, D1 - .08, G0, 1.405, "wood")
        lada(sx * 1.17 - .055, sx * 1.17 + .055, NZ + .02, D1 + .02, 2.84, 3.00, S, .006, adr=1)
        fall([(0, NZ + .005), (sx * 1.52, NZ + .005), (sx * 1.52, D1 + .20), (0, D1 + .20)], zr, "y", mat=PL_, d=.045, steg=.5); kolp([(0, NZ, zr(0) + .04), (sx * 1.52, NZ, zr(1.52) + .04), (sx * 1.52, D1 + .2, zr(1.52) + .04), (0, D1 + .2, zr(0) + .04)], (0, 0, -.07), "metal")
        bradkant((0, D1 + .18), (sx * 1.52, D1 + .18), zr, (0, 1), h=.16, mat=S, d=.03); bradkant((sx * 1.50, NZ + .01), (sx * 1.50, D1 + .19), zr, (sx, 0), h=.10, mat=S, d=.03)
    lada(-1.2, 1.2, D1 - .175, D1 - .065, 2.84, 3.00, S, .006, adr=0)
    with vid("n", D1 - .10): panel_(-1.17, 1.17, 2.99, lambda x: zr(x) - .03)
    lada(-.055, .055, D1 - .10, D1 + .03, zr(0) - .46, zr(0) - .02, S, .006, adr=2)
    ror([(0, NZ, zr(0) + .06), (0, D1 + .2, zr(0) + .06)], .030, PL_, 8)


def panel_(a, b, z0, zt):
    """Förstukvistens gavelfält: stående panel, syns från båda håll."""
    P = [(a, 0, z0), (b, 0, z0), (b, 0, zt(b)), (0, 0, zt(0)), (a, 0, zt(a))]
    for n, y in (((0, 1, 0), .012), ((0, -1, 0), -.012)):
        for i in range(1, 4): Q = [(p[0], y, p[2]) for p in (P[0], P[i], P[i + 1])]; ruta(Q, [(p[0] / 1.2, hojd(p[2])) for p in Q], "mhpan", n)
    if form.LOD == 0:
        for i in range(11): x = a + (i + .5) * (b - a) / 11; lada(x - .02, x + .02, .008, .030, z0, zt(abs(x) + .02) - .01, "mhpan", .003, adr=2, uv=lambda V: (V[0] / 1.2, hojd(V[2])))


def koksing():
    """Köksingången på baksidan: gjuten trappa med järnräcke och ett litet skärmtak."""
    c = next(q[1] for q in UT if q[3] == "b"); y = -NZ - .04; G0 = F0 - .03
    lada(c - .80, c + .80, y - 1.15, y + .02, -.5, G0, "nbetong", .014); lada(c - .80, c + .80, y - 1.45, y - 1.14, -.4, .28, "nbetong", .014); lada(c - .80, c + .80, y - 1.75, y - 1.44, -.4, .14, "nbetong", .014); kol(c - .8, c + .8, y - 1.15, y + .02, -.5, G0, "concrete"); kolp([(c - .8, y - 1.15, -.1), (c - .8, y - 1.15, .40), (c - .8, y - 1.77, .02), (c - .8, y - 1.77, -.1)], (1.6, 0, 0), "concrete")
    for x in (c - .74, c + .74):
        ror([(x, y - .06, G0 - .02), (x, y - .06, 1.32), (x, y - 1.10, 1.32), (x, y - 1.70, 1.02), (x, y - 1.70, .10)], .017, PL_, 8, .05); ror([(x, y - 1.10, G0 - .02), (x, y - 1.10, 1.31)], .015, PL_, 8); ror([(x, y - .06, .88), (x, y - 1.10, .88), (x, y - 1.70, .58)], .010, PL_, 6)
        kolp([(x, y - .05, G0), (x, y - 1.10, G0), (x, y - 1.10, 1.33), (x, y - .05, 1.33)], (.03, 0, 0), "metal")
    zf = lambda x, yy: 3.06 + .16 * (yy - y); fall([(c - .95, y), (c + .95, y), (c + .95, y - 1.0), (c - .95, y - 1.0)], zf, "y", mat=PL_, d=.03, steg=.47); bradkant((c - .95, y - 1.0), (c + .95, y - 1.0), zf, (0, -1), h=.11, mat=FO, d=.02); [bradkant((c + s * .95, y), (c + s * .95, y - 1.0), zf, (s, 0), h=.10, mat=FO, d=.02) for s in (-1, 1)]
    kolp([(c - .95, y, 3.09), (c + .95, y, 3.09), (c + .95, y - 1, 2.93), (c - .95, y - 1, 2.93)], (0, 0, -.06), "metal")
    for s in (-1, 1): ror([(c + s * .88, y + .03, 2.45), (c + s * .88, y - .82, 2.90)], .022, FO, 6)


def skorsten():
    x0, x1, y0, y1 = MUR; x0, x1, y0, y1 = x0 + .04, x1 - .02, y0 + .04, y1 - .04; z = 6.9
    lada(x0, x1, y0, y1, z, 8.42, TE, .006, uv=lambda V: ((V[0] + V[1]) / 1.0, V[2] / 1.0)); lada(x0 - .035, x1 + .035, y0 - .035, y1 + .035, 8.30, 8.43, TE, .006, uv=lambda V: ((V[0] + V[1]) / 1.0, V[2] / 1.0)); kol(x0, x1, y0, y1, z, 8.5, "concrete")
    lada(x0 - .05, x1 + .05, y0 - .05, y1 + .05, 8.425, 8.465, PL_, .004)
    if form.LOD < 2:
        for a in (x0 + .05, x1 - .05):
            for b in (y0 + .05, y1 - .05): lada(a - .015, a + .015, b - .015, b + .015, 8.46, 8.66, PL_, 0)
    lada(x0 - .07, x1 + .07, y0 - .07, y1 + .07, 8.65, 8.675, PL_, .004)
    a, b = tak(y0) + .012, tak(y1) + .012                                                                                      # plåtstos mot teglet
    lada(x0 - .012, x1 + .012, y0 - .012, y1 + .012, 6.95, a + .13, PL_, .003)
    # takstege från frontespisens sida upp till skorstenen
    X = x1 + .42; zf = lambda y: tak(y) + .07
    for dx in (-.17, .17): ror([(X + dx, 3.15, zf(3.15)), (X + dx, .22, zf(.22))], .016, PL_, 6)
    if form.LOD < 2: [ror([(X - .17, y, zf(y)), (X + .17, y, zf(y))], .012, PL_, 6) for y in (3.0 - i * .30 for i in range(10))]
    zg = lambda z: TAK[1][0] + (TAK[1][1] - z) * (TAK[2][0] - TAK[1][0]) / (TAK[1][1] - TAK[2][1]) + .075                          # nedre delen på det branta fallet
    for dx in (-.17, .17): ror([(X + dx, 3.15, zf(3.15)), (X + dx, zg(5.80) + .03, 5.80), (X + dx, zg(3.66), 3.66)], .016, PL_, 6)
    if form.LOD < 2: [ror([(X - .17, zg(z), z), (X + .17, zg(z), z)], .012, PL_, 6) for z in (5.60 - i * .29 for i in range(7))]


def utsidan():
    vaggarna(); taket(); kupor(); farstu(); koksing(); skorsten(); X = BX + GAV
    for s in (1, -1):
        for a, b, st in ((-X, -KUPA - .02, (-BX - .0 + .16,)), (KUPA + .02, X, (BX - .16,))): ranna(a, b, s * (TAK[3][0] + .066), TAK[3][1] - .025, s, st)
    ranna(-KUPA - .22, KUPA + .22, -NZ - .365, BAK[0] - .075, -1)
    with vid("n", NZ): vagglampa(-1.02, .022, 2.62)
    with vid("s", -NZ): vagglampa(-3.46, .022, 2.50)


import inne as I  # noqa: E402


def portaler():
    """Ljusportaler i fönster och ytterdörrar, mitt i väggen."""
    if form.LOD: return
    form.modell.PRT["win90x142"] = "PRT_90x142_A_EM_C9492DBFAE77AABB"
    for r, c, y, s in UT:
        b, h = MATT[s]; c = lok(r, c, c)[0]
        with vid(r, PLAN[r] - VAGG_UT[r] * T / 2): form.MOD.prt.append(({"f": "win90x142", "g": "window"}.get(s, "door_ext"), [E(form.T[-1] @ Vector(q)) for q in ((c - b / 2, 0, y), (c + b / 2, 0, y), (c + b / 2, 0, y + h), (c - b / 2, 0, y + h))], E(form.T[-1].to_3x3() @ Vector((0, 1, 0)))))


VAGG_UT = {"n": 1, "s": -1, "o": 1, "v": -1}


def huset(): utsidan(); I.insidan(); portaler()


UTE = {"Fasad_A": (huset,)}
