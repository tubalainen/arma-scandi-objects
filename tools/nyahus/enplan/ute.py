"""Enplansvillan, utsidan: tegel, panelpartier, sockel, sadeltak, indragen entré, altan. x = husets x, y = husets z (framsidan mot +), z = höjd."""
import math, random
from form import *  # noqa: F401,F403
import form
import importlib.util
from pathlib import Path as _P
_s = importlib.util.spec_from_file_location("verk_ute", _P(__file__).resolve().parents[1] / "verkstad/ute.py"); V = importlib.util.module_from_spec(_s); _s.loader.exec_module(V)
vid, lok, fall, bradkant, VAGG, vagglampa = V.vid, V.lok, V.fall, V.bradkant, V.VAGG, V.vagglampa
from plan import *  # noqa: F401,F403,E402
import plan as P_  # noqa: E402
tak, FO, PL_, TE, PA = P_.tak, "mhfod", "mhplat", "entegr", "enpan"
PLAN = {"n": NZ, "s": -NZ, "o": BX, "v": -BX}; SX = .27                                    # sockelns överkant
hojd = lambda z: .02 + .94 * max(0, min(1, (z - .25) / 4.9)); tuv = lambda p: (p[0] / 1.2, p[2] / 1.2)


def plan_ut(r, s): return RZ if s == "d" else PLAN[r]


def kolp(Q, d, typ="wood"):
    """Kollision: konvex månghörning Q (x, y, z) utdragen med vektorn d."""
    if form.LOD: return
    A = [E(form.T[-1] @ Vector(q)) for q in Q]; B_ = [E(form.T[-1] @ (Vector(q) + Vector(d))) for q in Q]; n = len(A)
    form.MOD.col.append(([A, B_, *[[A[i], A[(i + 1) % n], B_[(i + 1) % n], B_[i]] for i in range(n)]], [sum(p[i] for p in A + B_) / (2 * n) for i in range(3)], GM[typ]))


def brytl(L): return lambda x: next((ya + (yb - ya) * (x - a) / (b - a) for (a, ya), (b, yb) in zip(L, L[1:]) if x <= b + 1e-6), L[-1][1]) if x >= L[0][0] else L[0][1]


def vagg(r, plan, topp, hal=(), bot=SX - .01, falt=(), lakt=.20, tj=T, panel=False):
    """Yttervägg. topp = [(läge i husets mått, höjd)...]. falt = partier (a, b) med stående panel; panel = hela väggen i panel. Resten är tegel."""
    s = VAGG[r][1]; TL = sorted((s * a, h) for a, h in topp); zt = brytl(TL); lo, hi = TL[0][0], TL[-1][0]; H_ = [(*lok(r, h[0], h[1]), h[2], h[3]) for h in hal]; FL = [lok(r, *f) for f in falt]
    S = sorted({lo, hi, *(a for a, _ in TL), *(min(max(v, lo), hi) for h in [*H_, *FL] for v in h[:2])}); fas = (abs(plan) * .37) % 1; ip = lambda x: panel or any(a < x < b for a, b in FL)

    def fria(a, b, d=0):
        m = (a + b) / 2; t = [((bot, bot), (zt(a), zt(b)))]
        for h in sorted((h for h in H_ if h[0] - d < m < h[1] + d), key=lambda h: h[2]): u, v = t.pop(); t += [(u, (h[2],) * 2), ((h[3] + .4 * d,) * 2, v)]
        return [(u, v) for u, v in t if max(v[0] - u[0], v[1] - u[1]) > .02]
    with vid(r, plan):
        for p, q in zip(S, S[1:]):
            if q - p < .003: continue
            w = ip((p + q) / 2)
            for u, v in fria(p, q):
                P = [(p, 0, u[0]), (q, 0, u[1]), (q, 0, max(v[1], u[1])), (p, 0, max(v[0], u[0]))]; P = [a for i, a in enumerate(P) if math.dist(a, P[i - 1]) > .002]
                if len(P) < 3: continue
                ruta(P, [(x[0] / 1.2 + fas, hojd(x[2])) for x in P] if w else [tuv(x) for x in P], PA if w else TE, (0, 1, 0)); kolp(P, (0, -tj, 0), "wood" if w else "concrete")
        if form.LOD < 2:
            for a_, b_ in ([(lo, hi)] if panel else FL):
                n = max(1, round((b_ - a_) / lakt)); st = (b_ - a_) / n
                for i in range(n):
                    x = a_ + (i + .5) * st; k = .024
                    for u, v in fria(x - k, x + k, .03):
                        u, v = max(u), min(v)
                        if v - u < .05: continue
                        o = i * .37 + fas
                        if form.LOD == 0: lada(x - k, x + k, -.004, .0185, u, v, PA, .003, adr=2, uv=lambda V, o=o: (V[0] / 1.2 + V[1] / 1.2 + o, hojd(V[2])))
                        else: [ruta(P, [(c[0] / 1.2 + o, hojd(c[2])) for c in P], PA, N) for P, N in (([(x - k, .0185, u), (x + k, .0185, u), (x + k, .0185, v), (x - k, .0185, v)], (0, 1, 0)), ([(x - k, 0, u), (x - k, .0185, u), (x - k, .0185, v), (x - k, 0, v)], (-1, 0, 0)), ([(x + k, 0, u), (x + k, .0185, u), (x + k, .0185, v), (x + k, 0, v)], (1, 0, 0)))]
            for a_, b_ in FL:                                                                      # lister där panelen möter teglet
                for x in (a_, b_): lada(x - .03, x + .03, -.01, .028, bot + .03, min(zt(x), SOFF) - .02, FO, .004, adr=2)


def foder(r, a, b, z0, z1, pl, dorr=False):
    """Slätt foder, fönsterbleck och vita smygar genom hela väggen."""
    a, b = lok(r, a, b); w = .085
    with vid(r, pl):
        for x0, x1 in ((a - w, a + .012), (b - .012, b + w)): lada(x0, x1, -.05, .030, z0 if dorr else z0 - .02, z1, FO, .004, adr=2)
        lada(a - w - .006, b + w + .006, -.05, .034, z1 - .012, z1 + w, FO, .004, adr=0)
        if dorr == "d":                                                                            # täcklister över karmens flisiga kanter, ute och inne
            m = (a + b) / 2
            for d0, d1, e, mt in ((-.0575, -.049, .630, FO), (-.251, -.2425, .628, "mhlist")):
                for s in (-1, 1): lada(*sorted((m + s * e, m + s * (b - a) / 2 - s * .001)), d0, d1, z0 + .02, z1 - .001, mt, .002, adr=2)
                lada(m - e - .001, m + e + .001, d0, d1, z1 - (.040 if mt == FO else .060), z1 - .002, mt, .002, adr=0)
        if not dorr:
            with at(0, 0, z0 - .022, rx=-7): lada(a - w - .015, b + w + .015, -.08, .078, 0, .014, PL_, .002)
        for P, N in (([(a, 0, z0), (a, -T, z0), (a, -T, z1), (a, 0, z1)], (1, 0, 0)), ([(b, 0, z0), (b, -T, z0), (b, -T, z1), (b, 0, z1)], (-1, 0, 0)), ([(a, 0, z1), (b, 0, z1), (b, -T, z1), (a, -T, z1)], (0, 0, -1)), ([(a, 0, z0), (b, 0, z0), (b, -T, z0), (a, -T, z0)], (0, 0, 1))): ruta(P, [(p[0] + p[1], p[2] + p[1]) for p in P], "mhsteg" if dorr and N[2] > 0 else "mhlist", N)


def sockel(r, a, b, pl=None, hal=(), bot=-.6):
    lo, hi = lok(r, a, b); S = [lo, *sorted(v for h in hal for v in lok(r, *h)), hi]
    with vid(r, PLAN[r] if pl is None else pl):
        for i in range(0, len(S), 2): lada(S[i], S[i + 1], -.06, -.012, bot - .01 * (r in "ov"), SX - .002 * (i % 3) - .004 * (r in "ov"), "mhsock", .006, adr=0)


def takyta(P, zf, mat="entak", kolla=True, bort=.10):
    """Tegelyta: P = (x, y) i planet, zf höjden. Pannorna löper med bilden längs fallet."""
    gy = zf(0, 1) - zf(0, 0); L = math.sqrt(1 + gy * gy); n = (0, -gy, 1); X = [(x, y, zf(x, y)) for x, y in P]; s = -1 if gy > 0 else 1; U = [(x / 2.1, -y * L / 2.1 * s) for x, y in P]
    for i in range(1, len(X) - 1): ruta([X[0], X[i], X[i + 1]], [U[0], U[i], U[i + 1]], mat, n)
    if kolla: m = Vector(n).normalized() * -bort; kolp(X, tuple(m), "tiles")


def taket():
    X = BX + GAV; zk = tak(TF); ze = lambda x, y: tak(y)
    for s in (1, -1):
        takyta([(-X, 0), (X, 0), (X, s * TF), (-X, s * TF)], lambda x, y, s=s: NOCK - LUT * s * y); yf = s * (TF - .03)
        if form.LOD == 0:                                                                                                   # pannornas framkant vid takfoten
            n = round(2 * X / .30); [lada(-X + (i + .06) * 2 * X / n, -X + (i + .94) * 2 * X / n, *sorted((s * (TF - .10), s * (TF + .012))), zk - .020, zk + .022, "entak", .010, adr=0) for i in range(n)]
        lada(-X, X, *sorted((yf, s * (TF + .002))), SOFF - .04, zk - .022, FO, .005, adr=0)                                   # takfotsbräda
        ruta([(-X, s * NZ, SOFF), (X, s * NZ, SOFF), (X, yf, SOFF), (-X, yf, SOFF)], [(-X, 0), (X, 0), (X, .5), (-X, .5)], FO, (0, 0, -1))
        if form.LOD == 0: [lada(x - .004, x + .004, *sorted((s * (NZ + .01), yf)), SOFF - .003, SOFF + .01, PL_, 0) for x in (-X + i * .6 for i in range(1, round(2 * X / .6)))]
        for k in (-1, 1): P = [(k * X, s * NZ, SOFF - .01), (k * X, s * TF, SOFF - .01), (k * X, s * TF, zk - .02), (k * X, s * NZ, tak(NZ) - .02)]; ruta(P, [(p[1], p[2]) for p in P], FO, (k, 0, 0))
        for sx in (-1, 1):                                                                                                  # vindskivor och gavelsprångets undersida
            bradkant((sx * (X - .004), 0), (sx * (X - .004), s * (TF + .012)), ze, (sx, 0), h=.21, mat=FO, d=.035, t=.026); bradkant((sx * (X + .002), 0), (sx * (X + .002), s * (TF + .014)), ze, (sx, 0), h=.030, mat=PL_, d=.050, t=.050)
            U = [(sx * BX, 0, tak(0) - .05), (sx * BX, s * TF, zk - .05), (sx * X, s * TF, zk - .05), (sx * X, 0, tak(0) - .05)]; ruta(U, [(p[1], p[0]) for p in U], FO, (0, -s * LUT, -1))
    if form.LOD < 2:                                                                                                        # nockpannor
        n = round(2 * X / .38)
        for i in range(n):
            with at(-X + i * 2 * X / n, 0, NOCK - .050, ry=90): svarv([(.120, 0), (.126, .004), (.112, 2 * X / n + .03), (.106, 2 * X / n + .03)], "entak", 10, 60, tat=False)
    else: lada(-X, X, -.11, .11, NOCK - .03, NOCK + .07, "entak", 0)


def ranna(y, z, sy, stup=()):
    """Hängränna (öppen halvrund) längs hela takfoten, med stuprör."""
    a, b = -BX - GAV, BX + GAV; R_ = .062; n = 8 if form.LOD == 0 else 4; K_1 = [(y + R_ * cos(pi * i / n + pi), z + R_ * sin(pi * i / n + pi)) for i in range(n + 1)]
    for (p, q), (u, v) in zip(K_1, K_1[1:]):
        m = (0, (p + u) / 2 - y, (q + v) / 2 - z)
        for s in (1, -1): ruta([(a, p, q), (b, p, q), (b, u, v), (a, u, v)], [(0, 0), (b - a, 0), (b - a, .03), (0, .03)], PL_, tuple(s * c for c in m))
    if form.LOD < 2:
        for x in (a, b): Q = [(x, c, d) for c, d in K_1]; [ruta([Q[0], Q[i], Q[i + 1]], [(0, 0), (.1, 0), (0, .1)], PL_, (k, 0, 0)) for i in range(1, n) for k in (1, -1)]
    for x in stup:
        w = sy * (NZ + .075); ror([(x, y, z - .05), (x, y, z - .13), (x, w, z - .42), (x, w, .26), (x, w + sy * .13, .14)], .038, PL_, 10, .07, 3)
        if form.LOD == 0: [lada(x - .050, x + .050, *sorted((sy * (NZ - .012), w + sy * .043)), h, h + .022, PL_, .003) for h in (.9, 2.1)]


def entre():
    """Den indragna entrén: panelväggar, plattgolv, steg, tak av slätspont och en smal träpelare."""
    vagg("n", RZ, [(-RX, SOFF + .02), (RX, SOFF + .02)], [(-DB / 2, DB / 2, F0, F0 + DH)], panel=True)
    for r, x in (("o", -RX), ("v", RX)): vagg(r, x, [(RZ, SOFF + .02), (NZ, SOFF + .02)], panel=True, tj=.20); sockel(r, RZ, NZ, x)
    sockel("n", -RX, RX, RZ); foder("n", -DB / 2, DB / 2, F0, F0 + DH, RZ, "d")
    Q = [(-RX, RZ, SOFF), (RX, RZ, SOFF), (RX, NZ, SOFF), (-RX, NZ, SOFF)]; ruta(Q, [(p[0], p[1]) for p in Q], FO, (0, 0, -1))
    if form.LOD == 0: [lada(-RX, RX, y - .004, y + .004, SOFF - .003, SOFF + .01, PL_, 0) for y in (RZ + .137 * i for i in range(1, 10))]
    for sx in (-1, 1): lada(*sorted((sx * (RX - .030), sx * (RX + .085))), NZ - .05, NZ + .030, SX + .01, SOFF - .01, FO, .004, adr=2)
    lada(-RX + .01, RX - .01, RZ - .05, NZ + .42, -.5, .245, "nbetong", .014); kol(-RX, RX, RZ - .05, NZ + .42, -.5, .245, "concrete"); lada(-RX - .15, RX + .15, NZ + .40, NZ + .80, -.4, .12, "nbetong", .014)
    kolp([(-RX - .15, NZ + .42, -.1), (-RX - .15, NZ + .42, .245), (-RX - .15, NZ + .84, .0), (-RX - .15, NZ + .84, -.1)], (2 * RX + .3, 0, 0), "concrete")
    if form.LOD < 2:                                                                                                        # gång av betongplattor fram till steget
        R_ = random.Random(5)
        for i in range(3):
            for j in range(3): x, y = -.80 + i * .80, NZ + 1.22 + j * .80; lada(x - .392, x + .392, y - .392, y + .392, -.12, .012 + R_.uniform(-.004, .005), "nbetong", .008)


def skorsten():
    x0, x1, z0, z1 = SPIS; cx, cy = (x0 + x1) / 2, (z0 + z1) / 2; a, b, c, d = cx - .33, cx + .33, cy - .45, cy + .45; z = tak(d) - .35; uv = lambda V: ((V[0] + V[1]) / 1.2, V[2] / 1.2); H_ = 5.95
    lada(a, b, c, d, z, H_, "enmur", .006, uv=uv); kol(a, b, c, d, z, H_ + .1, "concrete"); lada(a - .05, b + .05, c - .05, d + .05, H_ - .005, H_ + .045, PL_, .004); lada(a - .014, b + .014, c - .014, d + .014, tak(c) - .20, tak(d) + .13, PL_, .003)
    for y in (cy - .20, cy + .20):
        if form.LOD < 2: cyl(cx, y, H_ + .03, H_ + .24, .105, PL_, 14); cyl(cx, y, H_ + .30, H_ + .32, .15, PL_, 14); [lada(cx + u * .09 - .008, cx + u * .09 + .008, y + w * .09 - .008, y + w * .09 + .008, H_ + .2, H_ + .31, PL_, 0) for u, w in ((-1, 0), (1, 0), (0, 1), (0, -1))]
    if form.LOD < 2:
        X = b + .40; zf = lambda y: tak(y) + .075                                                                           # takstege från altansidan, avluftning och tv-antenn
        for k in (-.17, .17): ror([(X + k, -5.15, zf(5.15)), (X + k, -.20, zf(.20))], .016, PL_, 6)
        for i in range(16): ror([(X - .17, -5.05 + i * .31, zf(5.05 - i * .31)), (X + .17, -5.05 + i * .31, zf(5.05 - i * .31))], .012, PL_, 6)
        for x, y in ((2.1, -1.5), (-.5, -2.4)): cyl(x, y, tak(y) - .1, tak(y) + .36, .055, PL_, 12); cyl(x, y, tak(y) + .36, tak(y) + .40, .085, PL_, 12); lada(x - .20, x + .20, y - .22, y + .22, tak(y) - .09, tak(y) + .012, PL_, .004) if False else None
        ror([(b + .05, d - .1, H_ - .8), (b + .05, d - .1, H_ + 1.35)], .016, "stal", 8); ror([(b + .05, d - .75, H_ + 1.25), (b + .05, d + .45, H_ + 1.25)], .009, "stal", 6)
        for i in range(7): y = d - .70 + i * .18; w = .34 - .025 * i; ror([(b + .05 - w, y, H_ + 1.265), (b + .05 + w, y, H_ + 1.265)], .005, "stal", 6)


def altan():
    """Trallad altan med räcke på gaveln, spaljé och ett steg ner mot gräset."""
    x0, x1, y1 = ALT; G = F0 - .035; y0 = -NZ - .012; A = "enaltan"
    if form.LOD < 2:
        n = round((y0 - y1) / .125); st = (y0 - y1) / n; [lada(x0, x1, y1 + i * st + .003, y1 + (i + 1) * st - .004, G - .028, G, A, .004, adr=0) for i in range(n)]
    else: lada(x0, x1, y1, y0, G - .028, G, A, 0)
    lada(x0 + .02, x1 - .02, y1 + .02, y0, -.25, G - .027, A, .004, adr=0); kol(x0, x1, y1, y0, -.4, G, "wood")
    lada(-5.0, -3.2, y1 - .32, y1 + .02, -.2, .135, A, .006, adr=0); kolp([(-5.0, y1, -.1), (-5.0, y1, G), (-5.0, y1 - .36, .02), (-5.0, y1 - .36, -.1)], (1.8, 0, 0), "wood")
    P = [(x0 + .05, y0 - .10), (x0 + .05, (y0 + y1) / 2), (x0 + .05, y1 + .05), (-5.2, y1 + .05), (-3.0, y1 + .05), (x1 - .05, y1 + .05)]                # räckets stolpar
    for x, y in P: lada(x - .045, x + .045, y - .045, y + .045, -.2, G + .98, A, .006, adr=2)
    for (a, b), (c, d) in ((P[0], P[2]), (P[2], P[3]), (P[4], P[5])):
        u, v = sorted((a, c)), sorted((b, d)); l = a == c; u = u if l or u[0] > x0 + 1 else [u[0] + .1165, u[1]]
        lada(u[0] - (.065 if l else .05), u[1] + (.065 if l else .05), v[0] - (.05 if l else .065), v[1] + (.05 if l else .065), G + .965, G + 1.00, A, .006, adr=1 if l else 0); kol(u[0] - .03, u[1] + .03, v[0] - .03, v[1] + .03, G, G + 1.0, "wood")
        for h in (.16, .39, .62): lada(u[0] - .012 + (.055 if l else 0), u[1] + .012 + (.055 if l else 0), v[0] - .012 + (0 if l else .055), v[1] + .012 + (0 if l else .055), G + h, G + h + .145, A, .004, adr=1 if l else 0)
    X = x1 - .05                                                                                                            # insynsskydd mot grannen: ribbor mellan två stolpar
    for y in (y0 - .08, y0 - 1.95): lada(X - .045, X + .045, y - .045, y + .045, -.2, G + 1.85, A, .006, adr=2)
    lada(X - .05, X + .05, y0 - 2.02, y0 - .01, G + 1.83, G + 1.87, A, .005, adr=1); kol(X - .04, X + .04, y0 - 1.99, y0 - .02, G, G + 1.87, "wood")
    if form.LOD < 2: [lada(X + (-.030 if i % 2 else .012), X + (-.012 if i % 2 else .030), y0 - 1.94, y0 - .09, G + .08 + i * .110, G + .172 + i * .110, A, .003, adr=1) for i in range(16)]
    else: lada(X - .03, X + .03, y0 - 1.94, y0 - .09, G + .08, G + 1.83, A, 0)


def _ventil(x, z, w=.44, h=.30):
    lada(x - w / 2, x + w / 2, -.01, .030, z - h / 2, z + h / 2, FO, .004); lada(x - w / 2 + .03, x + w / 2 - .03, .026, .033, z - h / 2 + .03, z + h / 2 - .03, PL_, 0)
    if form.LOD < 2: [lada(x - w / 2 + .03, x + w / 2 - .03, .028, .048, z - h / 2 + .045 + i * .05, z - h / 2 + .075 + i * .05, FO, .002, adr=0) for i in range(int((h - .08) / .05))]


def vaggarna():
    h0 = SOFF + .02
    vagg("s", -NZ, [(-BX, h0), (BX, h0)], P_.hal("s"), falt=FALT["s"])
    for a, b in ((-BX, -RX), (RX, BX)): vagg("n", NZ, [(a, h0), (b, h0)], [h for h in P_.hal("n") if a < h[0] < b], falt=[f for f in FALT["n"] if a < f[0] < b])
    for r in "ov":
        vagg(r, PLAN[r], [(-NZ, h0), (NZ, h0)], P_.hal(r)); g = lambda z: max(h0 + .001, tak(z) - .05); N = NZ + .0
        with at(0, 0, 0):                                                                                                   # gavelspetsen i stående panel, lite utanför teglet
            s = VAGG[r][1]
            with vid(r, PLAN[r] + (.022 if r == "o" else -.022)):
                P = [(-N, 0, h0 - .03), (N, 0, h0 - .03), (N, 0, g(N)), (0, 0, g(0)), (-N, 0, g(N))]; [ruta(Q, [(p[0] / 1.2, hojd(p[2])) for p in Q], PA, (0, 1, 0)) for Q in ([P[0], P[1], P[2]], [P[0], P[2], P[3]], [P[0], P[3], P[4]])]; kolp(P, (0, -.25, 0)); n = round(2 * N / .2)
                ruta([(-N, 0, h0 - .03), (N, 0, h0 - .03), (N, -.03, h0 - .03), (-N, -.03, h0 - .03)], [(0, 0), (1, 0), (1, .03), (0, .03)], PA, (0, 0, -1))
                if form.LOD < 2:
                    for i in range(n): x = -N + (i + .5) * 2 * N / n; lada(x - .024, x + .024, -.004, .0185, h0 - .03, min(g(x - .024), g(x + .024)), PA, .003 if form.LOD == 0 else 0, adr=2, uv=lambda V, o=i * .37: (V[0] / 1.2 + V[1] / 1.2 + o, hojd(V[2])))
                lada(-N, N, -.02, .034, h0 - .075, h0 - .025, FO, .004, adr=0); _ventil(0, 4.20)
    for r, c, y, s in UT:
        w, h = MATT[s]
        if s != "d": foder(r, c - w / 2, c + w / 2, y, y + h, PLAN[r], s if s in "dp" else False)
    for r in "sov": L = NZ if r in "ov" else BX; sockel(r, -L, L)
    for a, b in ((-BX, -RX), (RX, BX)): sockel("n", a, b)
    kol(-BX, BX, -NZ, RZ, -.6, F0 - .05, "concrete"); [kol(*sorted((s * RX, s * BX)), RZ, NZ, -.6, F0 - .05, "concrete") for s in (-1, 1)]


def smatt():
    """Lampor, brevlåda, utekran med slang och elskåp."""
    with vid("n", RZ): vagglampa(.95, .018, 2.10)
    lada(-.42, .42, RZ + .16, RZ + .68, .243, .258, "gummi", .004)                                                         # dörrmatta
    with vid("s", -NZ): vagglampa(lok("s", -4.62, -4.62)[0], .022, 2.42)
    with vid("n", NZ):
        V.brevlada(1.58, 1.34); lada(3.62, 3.96, 0, .15, 1.05, 1.62, "vsock", .010); lada(3.645, 3.935, .148, .156, 1.075, 1.595, "vsock", .004); lada(3.72, 3.86, .154, .160, 1.36, 1.50, "stal", .002); ror([(3.79, .05, 1.06), (3.79, .05, .1)], .020, "vsock", 8)
    with vid("s", -NZ):
        x = lok("s", .95, .95)[0]; ror([(x, 0, .62), (x, .07, .62), (x, .09, .58)], .012, "stal", 8); klump(x, .05, .655, .028, .010, .010, "stal"); cyl(x, .0, .40, .42, .01, "stal", 6) if False else None
        if form.LOD < 2:
            for i in range(4): ror([(x + .34 + (.150 + .009 * i) * cos(2 * pi * t / 20), .035 + .018 * (i % 2), .78 + (.19 + .009 * i) * sin(2 * pi * t / 20)) for t in range(21)], .010, "vbla", 6)
            lada(x + .28, x + .40, 0, .09, .94, .965, "stal", .003)


def utsidan():
    vaggarna(); entre(); taket(); skorsten(); altan(); smatt()
    for s in (1, -1): ranna(s * (TF + .066), tak(TF) - .030, s, (-BX + .10, BX - .10))


import inne as I  # noqa: E402
VAGG_UT = {"n": 1, "s": -1, "o": 1, "v": -1}


def portaler():
    """Ljusportaler i fönster och ytterdörrar, mitt i väggen."""
    if form.LOD: return
    form.modell.PRT.update({"win90x142": "PRT_90x142_A_EM_C9492DBFAE77AABB", "win195x142": "PRT_195x142_A_EM_19D4C8EB97DF02AB", "win195x182": "PRT_195x182_A_EM_21AC9F856E331806", "door_patio": "PRT_DOOR_EXT_GLASS_A_EM_EBB2191AB49E6C11"})
    for r, c, y, s in UT:
        b, h = MATT[s]; c = lok(r, c, c)[0]
        with vid(r, plan_ut(r, s) - VAGG_UT[r] * T / 2): form.MOD.prt.append(({"f": "win90x142", "g": "window", "w": "win195x142", "v": "win195x182", "p": "door_patio"}.get(s, "door_ext"), [E(form.T[-1] @ Vector(q)) for q in ((c - b / 2, 0, y), (c + b / 2, 0, y), (c + b / 2, 0, y + h), (c - b / 2, 0, y + h))], E(form.T[-1].to_3x3() @ Vector((0, 1, 0)))))


def huset(): utsidan(); I.insidan(); portaler()


UTE = {"Fasad_A": (huset,)}
