r"""Lekplatsen: gungställning, lektorn med rutschkana, sandlåda, fjädergunga (älg) och skylt.

    blender.exe -b --factory-startup --python tools\utemiljo\lekplats.py -- <fbx-mapp> <mats.json> <ut.json> [modeller]

Egen fil sedan 2026-12-28 (GitHub-issue 7). Allt trä läggs med ådringen längs trädelen (u = längs), ändarna får årsringar.
Kollisionen är enkla kroppar för sig (kol), nästan samma som förut. Mått utvändigt hålls inom de gamla (tools\gm\matt.txt).
"""
import json, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "smaobjekt"))
from mathutils import Vector  # noqa: E402
from mathutils.geometry import tessellate_polygon  # noqa: E402
import modell  # noqa: E402
from modell import ALL, L0, L01, M, UVR, TILE, cos, pi, sin, spara  # noqa: E402
UVR["lekskylt"] = (0, 0, 1609 / 2048, 1)
UVR["alu"] = (.82, .1, .98, .9)
TRA, ANDE, STAL, GUL, ROD, BLA, BRUN, GUMMI, ROSTFRI, SVART, SAND = ("LekTra", "LekAnde", "LekStal", "LekGul", "LekRod", "LekBla", "LekBrun", "LekGummi", "LekRostfri", "Svart", "LekSand")
TU, TV = 1.2, .6                                                           # träbildens storlek i meter
V3 = Vector


def profil(w, h, r, k):
    """Rundad rektangel moturs: [(u, v, normal u, normal v)], hörnpunkter dubblas inte. k = delar per hörn, 0 = skarpt."""
    if k == 0:
        return [(su * w / 2, sv * h / 2, su * .7071, sv * .7071) for su, sv in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    P = []
    for q, (su, sv) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(k + 1):
            a = pi / 2 * (q + i / k)
            P.append((su * (w / 2 - r) + r * cos(a), sv * (h / 2 - r) + r * sin(a), cos(a), sin(a)))
    return P


def catmull(P, n, sluten=True):
    """Mjuk kurva genom punkterna."""
    m, ut = len(P), []
    for i in range(m if sluten else m - 1):
        a, b, c, d = (P[(i + j) % m] if sluten else P[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            ut.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))))
    return ut if sluten else ut + [tuple(P[-1])]


class L(M):
    def __init__(s, name):
        super().__init__(name)
        s.rnd, s.tradel = random.Random(name), []

    def kol(s, f):
        """Bara kollision: f ritar med modell.py:s kroppar, ytorna kastas."""
        n = len(s.f)
        f()
        del s.f[n:]

    # ---------------------------------------------------------------- trä
    def virke(s, a, b, w, h, r=.006, upp=(0, 1, 0), fas=.004, rund=False, lods=ALL, mat=TRA, delar=1, ande=(1, 1)):
        """Regel (w åt sidan, h längs upp) eller rundstolpe från a till b med ådringen längs."""
        a, b = V3(a), V3(b)
        d = b - a
        Ln = d.length
        d.normalize()
        R = d.cross(V3(upp))
        R = R.normalized() if R.length > 1e-3 else V3((1, 0, 0))
        U = R.cross(d).normalized()
        ou, ov, vr = s.rnd.random(), s.rnd.random(), s.rnd.uniform(0, 2 * pi)
        for l in lods:
            if rund:
                n = (20, 12, 7)[l]
                P = [(w / 2 * cos(2 * pi * i / n - pi / 2), w / 2 * sin(2 * pi * i / n - pi / 2), cos(2 * pi * i / n - pi / 2), sin(2 * pi * i / n - pi / 2)) for i in range(n)]
            else:
                P = profil(w, h, r, (3, 1, 0)[l])
            n = len(P)
            V = [0.0]
            for i in range(n):
                p, q = P[i], P[(i + 1) % n]
                V.append(V[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
            if rund:                                                       # speglas i under- och översidan: ingen skarv runt om
                V = [min(v, V[-1] - v) for v in V]
            f = fas if l == 0 else 0
            pt = lambda p, t, k=1.0: tuple(a + d * t + R * (p[0] * k) + U * (p[1] * k))
            nm = lambda p, dd=0: tuple((R * p[2] + U * p[3] + d * dd).normalized())
            ki = 1 - f / (min(w, h) / 2)
            for i in range(n):
                p, q = P[i], P[(i + 1) % n]
                if l == 2 and not rund or V[i + 1] == V[i] and not rund:
                    N0 = N1 = ((p[2] + q[2]), (p[3] + q[3]))
                    N0 = N1 = (0, 0, N0[0], N0[1])
                else:
                    N0, N1 = p, q
                fn = tuple((R * (N0[2] + N1[2]) + U * (N0[3] + N1[3])).normalized())
                for j in range(delar):
                    t0, t1 = f + (Ln - 2 * f) * j / delar, f + (Ln - 2 * f) * (j + 1) / delar
                    F = [pt(p, t0), pt(q, t0), pt(q, t1), pt(p, t1)]
                    T = [(t0 / TU + ou, V[i] / TV + ov), (t0 / TU + ou, V[i + 1] / TV + ov), (t1 / TU + ou, V[i + 1] / TV + ov), (t1 / TU + ou, V[i] / TV + ov)]
                    s.face(F, T, fn, mat, (l,), [nm(N0), nm(N1), nm(N1), nm(N0)])
                    s.tradel.append((F, T, d))
                if f:                                                      # fasad ändkant
                    for t0, t1, dd in ((0, f, -1), (Ln, Ln - f, 1)):
                        F = [pt(p, t0, ki), pt(q, t0, ki), pt(q, t1), pt(p, t1)]
                        T = [(t0 / TU + ou, V[i] / TV + ov), (t0 / TU + ou, V[i + 1] / TV + ov), (t1 / TU + ou, V[i + 1] / TV + ov), (t1 / TU + ou, V[i] / TV + ov)]
                        s.face(F, T, nm(((0, 0, N0[2] + N1[2], N0[3] + N1[3])), dd * 1.2), mat, (l,), [nm(N0, dd), nm(N1, dd), nm(N1, dd), nm(N0, dd)])
            rm = max(math.hypot(p[0], p[1]) for p in P) / .47
            for t, sg, e in ((0, -1, ande[0]), (Ln, 1, ande[1])):
                if e:
                    T = [(.5 + (p[0] * cos(vr) - p[1] * sin(vr)) * ki / rm, .5 + (p[0] * sin(vr) + p[1] * cos(vr)) * ki / rm) for p in P]
                    s.face([pt(p, t, ki) for p in P], T, tuple(d * sg), ANDE, (l,))

    # ---------------------------------------------------------------- rör, kedja, bult
    def ror(s, P, r, mat, seg=(10, 6, 4), lods=ALL, sluten=False, lock=True, flat=None):
        """Rör längs en linje av punkter."""
        P = [V3(p) for p in P]
        n = len(P)
        T = []
        for i in range(n):
            v = (P[(i + 1) % n] - P[i - 1]) if sluten else P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
            T.append(v.normalized())
        x = T[0].cross(V3((0, 1, 0)))
        x = (x if x.length > .05 else T[0].cross(V3((1, 0, 0)))).normalized()
        X = []
        for i, t in enumerate(T):
            if i:
                x = T[i - 1].rotation_difference(t) @ x
            x = (x - t * x.dot(t)).normalized()
            X.append(x)
        for l in lods:
            m = seg[l]
            c = [(cos(2 * pi * (j + .5) / m), sin(2 * pi * (j + .5) / m)) for j in range(m)]
            ring = lambda i: [(X[i] * u + T[i].cross(X[i]) * v) for u, v in c]
            u = 0.0
            for i in range(n if sluten else n - 1):
                k = (i + 1) % n
                A, B = ring(i), ring(k)
                L_ = (P[k] - P[i]).length
                for j in range(m):
                    q = (j + 1) % m
                    s.face([tuple(P[i] + A[j] * r), tuple(P[i] + A[q] * r), tuple(P[k] + B[q] * r), tuple(P[k] + B[j] * r)],
                           [(2 * pi * r * j / m / TILE, u), (2 * pi * r * (j + 1) / m / TILE, u), (2 * pi * r * (j + 1) / m / TILE, u + L_ / TILE), (2 * pi * r * j / m / TILE, u + L_ / TILE)],
                           tuple(A[j] + A[q] + B[j] + B[q]), mat, (l,), [tuple(A[j]), tuple(A[q]), tuple(B[q]), tuple(B[j])])
                u += L_ / TILE
            if lock and not sluten:
                for i, sg in ((0, -1), (n - 1, 1)):
                    A = ring(i)
                    s.face([tuple(P[i] + q * r) for q in A], [(q[0] * r / TILE, q[1] * r / TILE) for q in c], tuple(T[i] * sg), mat, (l,))

    def kedja(s, a, b, tr=.003, del_=.036, br=.0125, mat=STAL):
        """Kedja av riktiga länkar, varannan vriden ett kvarts varv."""
        a, b = V3(a), V3(b)
        d = b - a
        n = round(d.length / del_)
        st = d / n
        d.normalize()
        X = d.cross(V3((0, 0, 1))).normalized()
        Z = X.cross(d)
        h = st.length / 2 + tr                                             # länkens halva längd till trådens mitt
        for i in range(n):
            c = a + st * (i + .5)
            S = X if i % 2 else Z
            for l, k in ((0, 4), (1, 2)):
                w = br - tr
                Q = []
                for sg in (1, -1):
                    for j in range(k):
                        v = pi * (j + (.5 if k == 2 else 0)) / (k if k == 2 else k - 1)
                        Q.append(c + S * (w * cos(v) * sg) + d * ((h - w + w * sin(v)) * sg))
                s.ror(Q, tr, mat, (4, 4, 4), (l,), True)
        s.ror([a, b], .0068, mat, (4, 4, 4), (2,), lock=False)

    def skiva(s, c, n, r, h, mat, ant=6, fas=0.0, lods=L01, r2=None):
        """Kort cylinder från c längs n (bultskalle, bricka, kåpa)."""
        c, n = V3(c), V3(n).normalized()
        x = n.cross(V3((0, 1, 0)))
        x = (x if x.length > .05 else V3((1, 0, 0))).normalized()
        y = n.cross(x)
        for l in lods:
            m = ant if l == 0 or ant < 8 else max(6, ant // (1 + l))
            D = [x * cos(2 * pi * i / m) + y * sin(2 * pi * i / m) for i in range(m)]
            pr = [(r, 0), (r, h - fas), ((r2 or r) - fas, h)] if fas else [(r, 0), (r2 or r, h)]
            for (r0, h0), (r1, h1) in zip(pr, pr[1:]):
                nn = n * (r0 - r1) / math.hypot(r0 - r1, h1 - h0)
                w = (h1 - h0) / math.hypot(r0 - r1, h1 - h0)
                for i in range(m):
                    p, q = D[i], D[(i + 1) % m]
                    N = [tuple(p * w + nn), tuple(q * w + nn), tuple(q * w + nn), tuple(p * w + nn)] if ant > 6 else None
                    s.face([tuple(c + p * r0 + n * h0), tuple(c + q * r0 + n * h0), tuple(c + q * r1 + n * h1), tuple(c + p * r1 + n * h1)],
                           [(i * r / TILE, h0 / TILE), ((i + 1) * r / TILE, h0 / TILE), ((i + 1) * r / TILE, h1 / TILE), (i * r / TILE, h1 / TILE)], tuple((p + q) * w / 2 + nn), mat, (l,), N)
            s.face([tuple(c + p * pr[-1][0] + n * h) for p in D], [(cos(2 * pi * i / m) * r / TILE, sin(2 * pi * i / m) * r / TILE) for i in range(m)], tuple(n), mat, (l,))

    def bult(s, c, n, r=.010, mat=STAL, lods=L01):
        """Bricka och sexkantsskalle."""
        n = V3(n).normalized()
        s.skiva(c, n, r * 1.75, .0025, mat, 12, 0, L0)
        s.skiva(V3(c) + n * .0025, n, r, .0075, mat, 6, .0015, lods)

    # ---------------------------------------------------------------- skivor med valfri kontur
    def platta(s, P, O, U, V, t, mat, hal=(), fas=.003, lods=ALL, glatt=True, uvr=None, uv=None, steg=1, fram=None):
        """Skiva med konturen P [(u, v)] i planet O + u U + v V; tjocklek t åt båda hållen från mitten. hal = konturer.
        uv = funktion (u, v) -> texturläge. fram = material på sidan mot W = U x V. LOD1/2 glesar ut konturen."""
        O, U, V = V3(O), V3(U).normalized(), V3(V).normalized()
        W = U.cross(V)
        uv0, uv = uv, uv or (lambda u, v: (u / TILE, v / TILE))
        yta = lambda K: sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(K, K[1:] + K[:1]))
        for l in lods:
            hs = [list(h) for h in hal] if l < 2 else []
            K = [list(P)] + hs
            if steg > 1 and l:
                K = [k[::min(steg, 2 ** l) if len(k) > 12 else 1] for k in K]
            K = [k if (yta(k) > 0) == (i == 0) else k[::-1] for i, k in enumerate(K)]                # ytterkant moturs, hål medurs
            f = fas if l == 0 else fas * .7 if l == 1 else 0
            rk = []
            for k in K:                                                    # kantnormaler, mjuka där vinkeln är flack
                n = len(k)
                E = []
                for i in range(n):
                    a, b = k[i], k[(i + 1) % n]
                    q = math.hypot(b[0] - a[0], b[1] - a[1])
                    E.append(((b[1] - a[1]) / q, (a[0] - b[0]) / q))
                inn = []
                for i in range(n):
                    e0, e1 = E[i - 1], E[i]
                    m = (e0[0] + e1[0], e0[1] + e1[1])
                    g = max(1 + e0[0] * e1[0] + e0[1] * e1[1], .4)
                    inn.append((k[i][0] - m[0] / g * f, k[i][1] - m[1] / g * f))
                rk.append((k, E, inn))
            pt = lambda p, w: tuple(O + U * p[0] + V * p[1] + W * w)
            nw = lambda e, w=0: tuple((U * e[0] + V * e[1] + W * w).normalized())
            plan = [p for _, _, inn in rk for p in inn]
            tri = tessellate_polygon([[V3((p[0], p[1], 0)) for p in inn] for _, _, inn in rk])
            for sg in (1, -1):
                mt = fram if fram and sg > 0 else mat
                for T in tri:
                    q = [plan[i] for i in T]
                    if abs(yta(q)) < 1e-9:
                        continue
                    if uvr and sg > 0:
                        us, vs = [p[0] for p in P], [p[1] for p in P]
                        a, b, c, d = UVR[uvr]
                        X = [(a + (c - a) * (max(us) - p[0]) / (max(us) - min(us)), b + (d - b) * (p[1] - min(vs)) / (max(vs) - min(vs))) for p in q]
                    else:
                        X = [uv(*p) for p in q]
                    s.face([pt(p, sg * t / 2) for p in q], X, tuple(W * sg), mt, (l,))
            for k, E, inn in rk:
                n, u = len(k), 0.0
                for i in range(n):
                    j = (i + 1) % n
                    e, e0, e1 = E[i], E[i - 1], E[j]
                    mj = lambda x: (x[0] + e[0], x[1] + e[1]) if glatt and x[0] * e[0] + x[1] * e[1] > .75 else e
                    na, nb = mj(e0), mj(e1)
                    q = math.dist(k[i], k[j])
                    c = (0, (t / 2 - f) / TILE)
                    if uv0:                                                # trä: kanten fortsätter ovansidans ådring
                        (a0, b0), (a1, b1) = uv(*k[i]), uv(*k[j])
                        z = lambda w: w / TV
                        s.face([pt(k[i], -t / 2 + f), pt(k[j], -t / 2 + f), pt(k[j], t / 2 - f), pt(k[i], t / 2 - f)], [(a0, b0 + z(t)), (a1, b1 + z(t)), (a1, b1), (a0, b0)], nw(e), mat, (l,))
                        for sg in (1, -1) if f else ():
                            s.face([pt(k[i], sg * (t / 2 - f)), pt(k[j], sg * (t / 2 - f)), pt(inn[j], sg * t / 2), pt(inn[i], sg * t / 2)], [(a0, b0), (a1, b1), uv(*inn[j]), uv(*inn[i])], nw(e, sg), mat, (l,))
                        continue
                    s.face([pt(k[i], -t / 2 + f), pt(k[j], -t / 2 + f), pt(k[j], t / 2 - f), pt(k[i], t / 2 - f)], [(u, -c[1]), (u + q / TILE, -c[1]), (u + q / TILE, c[1]), (u, c[1])],
                           nw(e), mat, (l,), [nw(na), nw(nb), nw(nb), nw(na)])
                    for sg in (1, -1) if f else ():
                        s.face([pt(k[i], sg * (t / 2 - f)), pt(k[j], sg * (t / 2 - f)), pt(inn[j], sg * t / 2), pt(inn[i], sg * t / 2)],
                               [(u, 0), (u + q / TILE, 0), (u + q / TILE, f / TILE), (u, f / TILE)], nw(e, sg), mat, (l,), [nw(na, sg * .6), nw(nb, sg * .6), nw(nb, sg * 1.6), nw(na, sg * 1.6)])
                    u += q / TILE

    def build(s):
        super().build()
        for l in (1, 2):
            for q in modell.coplanar(modell.bpy.data.objects[f"{s.name}_LOD{l}"])[:6]:
                print("  CP", l, s.name, q)

    def kontroll(s):
        """Ådringen ska följa trädelen: ändringen av u längs delen, inget v."""
        fel = 0
        for F, T, d in s.tradel:
            e = V3(F[3]) - V3(F[0])
            fel += abs(e.normalized().dot(d)) < .999 or abs(T[3][1] - T[0][1]) > 1e-6 or abs((T[3][0] - T[0][0]) * TU - e.length) > 1e-4
        print(f"ADRING {s.name}: {len(s.tradel)} ytor, {fel} fel")


ruta = lambda w, h, r, k=4, cu=0, cv=0: [(p[0] + cu, p[1] + cv) for p in profil(w, h, r, k)]
cirkel = lambda r, n=20, cu=0, cv=0: [(cu + r * cos(2 * pi * i / n), cv + r * sin(2 * pi * i / n)) for i in range(n)]
BARA = sys.argv[sys.argv.index("--") + 4:]
bygg = lambda n: not BARA or n in BARA


def stolpfot(m, a, d, w, x_ax):
    """Plattjärn på två sidor av stolpen ned i marken, så att träet står fritt. a = stolpens nederände, d = riktning uppåt."""
    a, d, x = V3(a), V3(d).normalized(), V3(x_ax)
    v = x.cross(d).normalized()
    for sg in (-1, 1):
        o = a + x * sg * (w / 2 + .0035)
        m.platta(ruta(.06, .95, .008, 2, 0, -.10), o, v, d, .006, STAL, fas=.001, lods=ALL)
        for h in (.12, .27):
            m.bult(o + d * h + x * sg * .003, x * sg)


# ================================================================== GUNGSTÄLLNING: två gungor, gungriktning z
if bygg("Lek_Gungor"):
    m = L("Lek_Gungor")
    YB, RS = 2.25, .066
    for s_ in (-1, 1):
        x = s_ * 1.75
        for q in (-1, 1):
            a, b = V3((x, -.5, q * 1.12)), V3((x, 2.135, q * .078))
            d = (b - a).normalized()
            m.virke(a + d * ((.10 + .5) / d.y), b, .095, .095, .010, (1, 0, 0), .005)
            stolpfot(m, a + d * ((.10 + .5) / d.y), d, .095, (1, 0, 0))
            m.kol(lambda: m.beam((x, -.5, q * 1.12), (x, YB - .06, q * .03), .11, .11, "Tra", ALL))
        m.virke((x + s_ * .0705, 1.0, -.64), (x + s_ * .0705, 1.0, .64), .045, .12, .005)               # tvärslå utanpå benen
        for q in (-1, 1):
            m.bult((x + s_ * .093, 1.0, q * .526), (s_, 0, 0), .012)
        # beslag: två plåtar som håller benen och stocken
        kont = [(-.150, 1.955), (-.055, 1.955), (0, 2.075), (.055, 1.955), (.150, 1.955), (.100, 2.215)] + [(.100 * cos(v), YB + .100 * sin(v)) for v in [pi * i / 16 for i in range(17)]] + [(-.100, 2.215)]
        for sg in (-1, 1):
            m.platta(kont, (x + sg * .0515, 0, 0), (0, 0, 1), (0, 1, 0), .007, STAL, fas=.0015, hal=(), lods=ALL)
            for z, y in ((-.128, 2.00), (.128, 2.00), (-.098, 2.085), (.098, 2.085)):
                m.bult((x + sg * .055, y, z), (sg, 0, 0), .010)
        m.bult((x + s_ * .055, YB + .083, 0), (s_, 0, 0), .007)
    m.virke((-1.985, YB, 0), (1.985, YB, 0), 2 * RS, 2 * RS, fas=.006, rund=True, delar=1)
    m.kol(lambda: m.lathe([(.065, -2.0), (.065, 2.0)], "Tra", (14, 10, 8), "x", (0, YB, 0), col="wood"))
    for g, sv in ((-.80, .10), (.80, -.06)):
        ys = .46
        for x in (g - .235, g + .235):
            m.lathe([(RS + .0005, -.025), (RS + .0055, -.025), (RS + .0055, .025), (RS + .0005, .025)], STAL, (20, 12, 7), "x", (x, YB, 0), ALL, caps=False)       # klämband
            m.platta(ruta(.034, .068, .012, 3), (x, YB - RS - .030, 0), (0, 0, 1), (0, 1, 0), .010, STAL, fas=.001, lods=L01)
            m.platta(ruta(.040, .030, .006, 2), (x, YB + RS + .018, 0), (0, 0, 1), (0, 1, 0), .034, STAL, fas=.002, lods=L01)                # klämbandets lås
            m.bult((x, YB + RS + .018, .020), (0, 0, 1), .007)
            m.skiva((x - .019, YB - RS - .056, 0), (1, 0, 0), .017, .038, STAL, 14, .003)                       # lagerhus
            yt = YB - RS - .078
            m.ror([(x, yt + .022, -.017), (x, yt - .002, -.017), (x, yt - .017, -.010), (x, yt - .020, 0), (x, yt - .017, .010), (x, yt - .002, .017), (x, yt + .022, .017)], .0058, STAL, (8, 5, 4), L01)
            top, bot = V3((x, yt - .0145, 0)), V3((x, ys + .105, sv))
            m.kedja(top, bot)
            # bygel från kedjan ned till sitsens kant
            m.ror([(x, ys + .022, sv - .055), (x, ys + .060, sv - .040), (x, ys + .100, sv - .008), (x, ys + .108, sv), (x, ys + .100, sv + .008), (x, ys + .060, sv + .040), (x, ys + .022, sv + .055)], .0045, STAL, (8, 5, 4), ALL)
            for z in (-.055, .055):
                m.ror([(x - math.copysign(.022, x - g), ys + .020, sv + z), (x + math.copysign(.008, x - g), ys + .020, sv + z)], .007, STAL, (8, 6, 4), L01)
            m.platta(ruta(.15, .026, .006, 2), (x - math.copysign(.0165, x - g), ys + .018, sv), (0, 0, 1), (0, 1, 0), .005, STAL, fas=.001, lods=L01)
        m.platta(ruta(.43, .175, .030, 6), (g, ys + .018, sv), (1, 0, 0), (0, 0, 1), .034, GUMMI, fas=.007, steg=2)
        for i in range(5):                                                 # halkräfflor i sitsen
            m.platta(ruta(.34, .010, .0045, 3), (g, ys + .0355, sv - .056 + i * .028), (1, 0, 0), (0, 0, 1), .004, GUMMI, fas=.0012, lods=L0)
        m.kol(lambda: m.box(g - .25, g + .25, ys, ys + .035, sv - .09, sv + .09, "Tra", ALL, "metal"))
    m.kontroll()
    m.build()

# ================================================================== LEKTORN: plattform 1,2 m, rutschkana åt +Z, stege i -Z
if bygg("Lek_Torn"):
    m = L("Lek_Torn")
    TW, PH = .60, 1.20
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.virke((sx * .65, .09, sz * .65), (sx * .65, 2.45, sz * .65), .10, .10, .010, (0, 0, 1), .006)
            stolpfot(m, (sx * .65, .09, sz * .65), (0, 1, 0), .10, (1, 0, 0) if sx > 0 else (1, 0, 0))
            m.kol(lambda: m.box(*sorted((sx * TW, sx * (TW + .10))), -.6, 2.45, *sorted((sz * TW, sz * (TW + .10))), "Tra", ALL, "wood"))
    for s_ in (-1, 1):                                                     # bärlinor på stolparnas insida, trall ovanpå
        m.virke((s_ * .5775, PH - .06, -.70), (s_ * .5775, PH - .06, .70), .045, .12, .005)
        for z in (-.65, .65):
            m.bult((s_ * .70, PH - .06, z), (s_, 0, 0), .011)
        m.virke((-.5545, PH - .06, s_ * .5775), (.5545, PH - .06, s_ * .5775), .045, .12, .005, lods=L01)
    for i in range(8):
        z = -.6 + .075 + i * .150
        m.virke((-.5995, PH + .0145, z), (.5995, PH + .0145, z), .142, .028, .004, fas=.002)
        for sx in (-1, 1):
            for o in (-.04, .04):
                m.skiva((sx * .575, PH + .0283, z + o), (0, 1, 0), .0045, .0022, STAL, 8, .0008, L0)
    m.kol(lambda: m.box(-TW, TW, PH - .12, PH + .028, -TW, TW, "Tra", ALL, "wood"))
    # sidoskivor av slagtålig plast, skruvade utanpå stolparna
    for s_, mt, hal in ((-1, GUL, [cirkel(.105, 24, -.30, PH + .42), cirkel(.075, 20, 0, PH + .34), cirkel(.105, 24, .30, PH + .42)]),
                        (1, BLA, [ruta(.085, .40, .042, 6, u, PH + .40) for u in (-.36, -.18, 0, .18, .36)])):
        m.platta(ruta(1.38, .70, .06, 6, 0, PH + .40), (s_ * .7105, 0, 0), (0, 0, 1), (0, 1, 0), .019, mt, hal, .004, steg=2)
        for z in (-.65, .65):
            for y in (PH + .13, PH + .67):
                m.bult((s_ * .720, y, z), (s_, 0, 0), .010)
        m.kol(lambda: m.box(*sorted((s_ * (TW + .10), s_ * (TW + .12))), PH + .05, PH + .75, -.69, .69, "Tra", ALL, "wood"))
    for sz in (-1, 1):                                                     # smala skivor bredvid öppningarna, med handtag
        for s_ in (-1, 1):
            m.platta(ruta(.375, .70, .05, 6, s_ * .5075, PH + .40), (0, 0, sz * .7105), (1, 0, 0), (0, 1, 0), .019, ROD, [ruta(.06, .30, .029, 6, s_ * .46, PH + .42)], .004, steg=2)
            for y in (PH + .13, PH + .67):
                m.bult((s_ * .655, y, sz * .720), (0, 0, sz), .010)
            X, Z = s_ * .365, sz * .720
            m.ror(catmull([(X, PH + .22, Z), (X, PH + .22, Z + sz * .045), (X, PH + .27, Z + sz * .062), (X, PH + .40, Z + sz * .062), (X, PH + .53, Z + sz * .062), (X, PH + .58, Z + sz * .045), (X, PH + .58, Z)], 3, False), .0125, STAL, (10, 6, 4), L01)
            for y in (PH + .22, PH + .58):
                m.skiva((X, y, Z), (0, 0, sz), .024, .005, STAL, 14, .001)
            m.kol(lambda: m.box(*sorted((s_ * .32, s_ * .695)), PH + .05, PH + .75, *sorted((sz * (TW + .10), sz * (TW + .12))), "Tra", ALL, "wood"))
    # sadeltak med nock längs z: takstolar, röda skivor, nockplåt, gavlar
    lut = .4667
    tak = lambda x: 2.36 + (.90 - abs(x)) * lut
    kl = math.hypot(1, lut)
    for s_ in (-1, 1):
        for z in (-.5765, .5765):
            f = lambda x: (s_ * x, tak(x) - .036 * kl, z)
            m.virke(f(.84), f(.024), .045, .07, .005)
            m.bult((s_ * .64, tak(.64) - .06, z + math.copysign(.0235, -z)), (0, 0, -z), .009, lods=L0)
        U, N = V3((s_ / kl, -lut / kl, 0)), V3((s_ * lut / kl, 1 / kl, 0))
        O = V3((0, 2.36 + .90 * lut, 0)) + N * .0085
        P = ruta(.90 * kl - .012, 1.76, .035, 5, .45 * kl + .006, 0)
        m.platta(P, O, U, (0, 0, 1), .015, ROD, fas=.003, steg=2)
        for z in (-.5765, .5765):
            for x in (.12, .48, .84):
                m.bult(V3((s_ * x, tak(x), z)) + N * .016, N, .008, lods=L0)
        m.kol(lambda: m.prism([(s_ * .90, 2.36), (s_ * .0003, 2.78), (s_ * .0003, 2.80), (s_ * .90, 2.38)], -.88, .88, "Tra", axis="z", col="wood"))
        m.platta(ruta(.09, 1.77, .008, 2, .045, 0), O + N * .0088, U, (0, 0, 1), .002, STAL, fas=.0006, lods=ALL)                     # nockplåt
    for sz in (-1, 1):
        g = lambda x: tak(x) - .006
        m.platta([(-.70, 2.355), (.70, 2.355), (.735, 2.385), (.735, g(.735)), (0, g(0)), (-.735, g(.735)), (-.735, 2.385)], (0, 0, sz * .7105), (1, 0, 0), (0, 1, 0), .019, GUL,
                 [cirkel(.075, 24, 0, 2.565)], .004, glatt=False)
        for x in (-.65, .65):
            m.bult((x, 2.405, sz * .720), (0, 0, sz), .010)
    # rutschkana: rostfri ränna mellan gula sidor, mjuk överst och nederst
    K = [(.590, 1.231), (.86, 1.215)] + [(.86 + .30 * t + .0 * t, 1.215 - .13 * t * t) for t in (.25, .5, .75, 1)]
    K += [(2.62, .345)] + [(2.62 + .32 * t, .345 - .165 * t + .085 * t * t) for t in (.25, .5, .75, 1)] + [(3.33, .245)]
    K[6:6] = [(1.16 + (2.62 - 1.16) * i / 4, 1.085 + (.345 - 1.085) * i / 4) for i in (1, 2, 3)]
    TV_ = []
    for i in range(len(K)):
        a, b = K[max(i - 1, 0)], K[min(i + 1, len(K) - 1)]
        q = math.dist(a, b)
        TV_.append(((b[0] - a[0]) / q, (b[1] - a[1]) / q))
    BX = .255
    tv = [(-BX, .060), (-BX, .030)] + [(-BX + .030 * (1 - cos(v)), .030 * (1 - sin(v))) for v in (pi / 6, pi / 3, pi / 2)]
    tv = tv + [(-x, y) for x, y in tv[::-1]]
    tn = []
    for i in range(len(tv)):
        a, b = tv[max(i - 1, 0)], tv[min(i + 1, len(tv) - 1)]
        q = math.dist(a, b)
        tn.append((-(b[1] - a[1]) / q, (b[0] - a[0]) / q))
    for l in ALL:
        ki = list(range(len(K))) if l == 0 else [0, 1, 3, 5, 9, 11, 13, 14] if l == 1 else [0, 1, 5, 9, 13, 14]
        ki = [i for i in ki if i < len(K)]
        ti = list(range(len(tv))) if l == 0 else [0, 2, 4, 5, 7, 9] if l == 1 else [4, 5]
        for sg, off in ((1, 0), (-1, -.003)):
            u = 0.0
            for i, j in zip(ki, ki[1:]):
                q = math.dist(K[i], K[j])
                for a, b in zip(ti, ti[1:]):
                    def pn(k, c):
                        (z, y), (tz, ty) = K[k], TV_[k]
                        nz, ny = -ty, tz
                        h = tv[c][1] + off
                        n_ = (tn[c][0] * sg, tn[c][1] * ny * sg, tn[c][1] * nz * sg)
                        return (tv[c][0], y + ny * h, z + nz * h), n_
                    Q = [pn(i, a), pn(i, b), pn(j, b), pn(j, a)]
                    s1 = [(tv[a][0] / TILE, u), (tv[b][0] / TILE, u), (tv[b][0] / TILE, u + q / TILE), (tv[a][0] / TILE, u + q / TILE)]
                    m.face([p for p, _ in Q], s1, tuple(sum(n_[k] for _, n_ in Q) for k in range(3)), ROSTFRI, (l,), [n_ for _, n_ in Q])
                u += q / TILE
    for k, dz in ((0, 0), (len(K) - 1, 0)):                                 # rullad kant i båda ändar
        m.ror([(-.255, K[k][1] - .010, K[k][0]), (.255, K[k][1] - .010, K[k][0])], .012, ROSTFRI, (12, 6, 4), ALL)
    sida = [(K[i][0] - TV_[i][1] * h, K[i][1] + TV_[i][0] * h) for h, I in ((-.075, range(1, len(K))), (.150, range(len(K) - 1, 0, -1))) for i in I]
    n_ = len(K) - 1
    sida = [(max(z, .735), y) for z, y in sida]
    A, B_ = sida[n_ - 1], sida[n_]
    ut = [(A[0] + .035 * sin(v), (A[1] + B_[1]) / 2 + (B_[1] - A[1]) / 2 * -cos(v)) for v in (pi / 5, 2 * pi / 5, 3 * pi / 5, 4 * pi / 5)]
    sida = sida[:n_] + ut + sida[n_:]
    for s_ in (-1, 1):
        m.platta([(z, y) for z, y in sida], (s_ * (BX + .0125), 0, 0), (0, 0, 1), (0, 1, 0), .019, GUL, fas=.004)
        for i in (2, 6, 8, 11):
            z, y = K[i]
            m.bult((s_ * (BX + .0220), y - .035, z), (s_, 0, 0), .008, lods=L0)
    m.kol(lambda: [m.prism([(K[i][0], K[i][1] - .04), (K[j][0], K[j][1] - .04), (K[j][0], K[j][1]), (K[i][0], K[i][1])], -.27, .27, "Tra") for i, j in ((0, 1), (1, 5), (5, 9), (9, 13), (13, 14)) if j < len(K)])
    m.kol(lambda: [m.prism([(K[i][0], K[i][1] - .07), (K[j][0], K[j][1] - .07), (K[j][0], K[j][1] + .15), (K[i][0], K[i][1] + .15)], *sorted((s_ * .255, s_ * .275)), "Tra") for s_ in (-1, 1) for i, j in ((1, 5), (5, 9), (9, 13), (13, 14)) if j < len(K)])
    for z in (1.75, 3.02):                                                  # ben av stålrör med tvärjärn
        i = max(k for k in range(len(K) - 1) if K[k][0] <= z)
        y = K[i][1] + (K[i + 1][1] - K[i][1]) * (z - K[i][0]) / (K[i + 1][0] - K[i][0]) - .095
        for s_ in (-1, 1):
            m.ror([(s_ * .225, -.4, z), (s_ * .225, y, z)], .021, STAL, (12, 7, 4), ALL)
            m.skiva((s_ * .225, .0, z), (0, 1, 0), .045, .012, STAL, 16, .002, L01)
            m.kol(lambda: m.box(*sorted((s_ * .20, s_ * .25)), -.4, y, z - .025, z + .025, "Tra", ALL, "metal"))
        m.virke((-.285, y + .012, z), (.285, y + .012, z), .05, .025, .003, mat=STAL, ande=(0, 0), fas=0, lods=ALL)
        for s_ in (-1, 1):
            m.platta(ruta(.05, .025, .003, 1), (s_ * .285, y + .012, z), (0, 0, 1), (0, 1, 0), .001, STAL, fas=0, lods=L01)
    # stege: vangstycken och steg av trä
    for s_ in (-1, 1):
        a, b = V3((s_ * .2775, .04, -TW - .55 + .24 * .43 / 1.42)), V3((s_ * .2775, PH + .02, -TW - .125))
        m.virke(a, b, .045, .11, .006, (0, 0, 1), .004)
        d = (b - a).normalized()
        m.platta(ruta(.05, .60, .006, 2, 0, -.06), a + V3((s_ * .0255, 0, 0)), V3((s_, 0, 0)).cross(d), d, .005, STAL, fas=.001, lods=ALL)
        m.bult(a + V3((s_ * .028, 0, 0)) + d * .10, (s_, 0, 0))
        m.kol(lambda: m.beam((s_ * .28, -.2, -TW - .55), (s_ * .28, PH + .02, -TW - .12), .045, .09, "Tra", ALL, "wood"))
    for i in range(5):
        y = .16 + i * .235
        z = -TW - .55 + (y + .2) / (PH + .22) * .43
        m.virke((-.2545, y, z), (.2545, y, z), .115, .032, .006, ande=(0, 0), fas=0)
        for s_ in (-1, 1):
            for o in (-.025, .025):
                m.bult((s_ * .3005, y, z + o), (s_, 0, 0), .006, lods=L0)
        m.kol(lambda: m.box(-.2555, .2555, y - .02, y + .02, z - .045, z + .045, "Tra", ALL, "wood"))
    m.kontroll()
    m.build()

# ================================================================== SANDLÅDA
if bygg("Lek_Sandlada"):
    m = L("Lek_Sandlada")
    R_, h = 1.25, .26
    B_ = .095
    for y0, y1, lx in ((-.18, -.006, 0), (-.002, .127, 1), (.131, h, 0)):      # tre varv, hörnen läggs omlott
        for s_ in (-1, 1):
            c = s_ * (R_ - B_ / 2)
            for ax in (0, 1):
                e = R_ if ax == lx else R_ - B_ + .010
                c = s_ * (R_ - B_ / 2 - (0 if ax == lx else .0025))
                p = [(-e, (y0 + y1) / 2, c), (e, (y0 + y1) / 2, c)] if ax else [(c, (y0 + y1) / 2, -e), (c, (y0 + y1) / 2, e)]
                m.virke(*p, B_, y1 - y0 - (0 if ax == lx else .004), .009, lods=ALL if y1 > 0 else L0, ande=(ax == lx,) * 2, fas=.005 if ax == lx else 0)
    for s_ in (-1, 1):
        m.kol(lambda: m.box(-R_, R_, -.3, h, *sorted((s_ * R_, s_ * (R_ - .10))), "Tra", ALL, "wood"))
        m.kol(lambda: m.box(*sorted((s_ * R_, s_ * (R_ - .10))), -.3, h, -R_ + .1005, R_ - .1005, "Tra", ALL, "wood"))
    for sx in (-1, 1):                                                     # hörnsitsar av tre brädor snett över hörnet
        for sz in (-1, 1):
            O, X, Y = V3((sx * (R_ + .015), h + .0165, sz * (R_ + .015))), V3((sx, 0, -sz)).normalized(), V3((-sx, 0, -sz)).normalized()
            for i, (d0, d1) in enumerate(((.012, .135), (.141, .264), (.270, .393))):
                ou, ov = m.rnd.random(), m.rnd.random()
                m.platta([(-d0, d0), (d0, d0), (d1, d1), (-d1, d1)], O, X, Y, .032, TRA, fas=.004, glatt=False, uv=lambda u, v: (u / TU + ou, v / TV + ov))
                for u in (-1, 1):
                    if i:
                        P = O + X * u * ((d0 + d1) / 2 - .06) + Y * (d0 + d1) / 2
                        m.skiva(P + V3((0, .0158, 0)), (0, 1, 0), .005, .0022, STAL, 8, .0008, L0)
            m.kol(lambda: m.solid([[(sx * (R_ + .02 - a), y, sz * (R_ + .02 - b)) for a, b in ((0, 0), (.55, 0), (0, .55))] for y in (h, h + .033)]
                                  + [[(sx * (R_ + .02 - a), y, sz * (R_ + .02 - b)) for (a, b), y in ((p, h), (q, h), (q, h + .033), (p, h + .033))] for p, q in (((0, 0), (.55, 0)), ((.55, 0), (0, .55)), ((0, .55), (0, 0)))], "Tra", ALL, "wood"))
    RI = R_ - B_ + .004
    gr = [(-.55, .45, .30, -.040), (.62, -.40, .34, -.045), (-.45, -.60, .26, -.030), (.20, .72, .24, .040), (-.05, -.05, .22, .050), (.80, .60, .22, -.030), (-.85, -.05, .18, .025)]

    def ys(x, z):
        """Sandens yta: gropar och högar, lägre i mitten där det lekts, uppkastad mot kanterna."""
        y = .085 + .030 * (max(abs(x), abs(z)) / RI) ** 3 + .010 * sin(x * 4.1 + .6) * cos(z * 3.7) + .006 * sin(9.3 * z + 5 * x)
        for gx, gz, r, d in gr:
            y += d * math.exp(-((x - gx) ** 2 + (z - gz) ** 2) / (r * r) * 2.2)
        return y
    for l, N in ((0, 26), (1, 12), (2, 5)):
        for i in range(N):
            for j in range(N):
                X = [(-RI + 2 * RI * (i + a) / N, -RI + 2 * RI * (j + b) / N) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                for T3 in ((0, 1, 2), (0, 2, 3)):
                    P = [(X[q][0], ys(*X[q]), X[q][1]) for q in T3]
                    nn = [((ys(p[0] - .02, p[2]) - ys(p[0] + .02, p[2])) / .04, 1, (ys(p[0], p[2] - .02) - ys(p[0], p[2] + .02)) / .04) for p in P]
                    m.face(P, [(p[0] / RI / 2 + .5, p[2] / RI / 2 + .5) for p in P], (sum(q[0] for q in nn), 3, sum(q[2] for q in nn)), SAND, (l,), nn)
    m.kol(lambda: m.box(-RI, RI, -.2, .10, -RI, RI, "Tra", ALL, "concrete"))
    # hink med handtag, sandkakor, spade och form
    hx, hz = .42, .22
    hy = ys(hx, hz) - .012
    m.lathe([(.056, 0), (.060, .004), (.078, .140), (.084, .141), (.085, .150), (.080, .152), (.076, .148), (.062, .075)], ROD, (24, 14, 8), "y", (hx, hy, hz), L01, caps=False)
    m.lathe([(.0, .082), (.030, .080), (.064, .072)], SAND, (24, 14, 8), "y", (hx, hy, hz), L01, caps=False)
    m.ror([(hx + .083 * cos(v), hy + .128 + .012 * sin(v) + .0 * v, hz + .083 * sin(v) + .02) for v in [pi * i / 10 for i in range(11)]], .003, "Papper", (6, 4, 4), L01)
    for x, z in ((-.10, .12), (.02, .27), (.13, .06)):
        m.lathe([(.082, -.03), (.079, .02), (.063, .094), (.055, .100), (.0, .101)], SAND, (20, 12, 8), "y", (x, ys(x, z), z), L01, caps=False)
    sx_, sz_ = -.42, -.22
    sy_ = ys(sx_, sz_) + .012
    r_ = V3((.93, .06, -.36)).normalized()
    p0 = V3((sx_, sy_, sz_))
    m.ror([p0, p0 + r_ * .26], .009, BLA, (10, 6, 4), L01)
    q_ = V3((-r_.z, 0, r_.x)).normalized()
    m.ror(catmull([p0 + q_ * .04 + r_ * .0, p0 - r_ * .010, p0 - q_ * .04, p0 - q_ * .045 - r_ * .045, p0 - r_ * .075, p0 + q_ * .045 - r_ * .045], 3), .007, BLA, (8, 5, 4), L01, True)
    m.platta(catmull([(0, -.035), (.02, -.048), (.09, -.050), (.135, -.030), (.150, 0), (.135, .030), (.09, .050), (.02, .048), (0, .035)], 3), p0 + r_ * .245 + V3((0, .002, 0)), r_, q_, .006, BLA, fas=.002, lods=L01, steg=2)
    fx, fz = -.30, .62
    m.platta([((.052 if i % 2 else .085) * cos(pi * i / 5), (.052 if i % 2 else .085) * sin(pi * i / 5)) for i in range(10)], (fx, ys(fx, fz) + .014, fz), (1, .1, 0), (0, .05, 1), .036, GUL, fas=.005, lods=L01, glatt=False)
    for i, (P, U, n, mt, l, N) in enumerate(m.f):
        if mt == SAND and len(P) and abs(n[1]) > .6 * math.sqrt(sum(q * q for q in n)):
            m.f[i] = (P, [(p[0] / RI / 2 + .5, p[2] / RI / 2 + .5) for p in P], n, mt, l, N)
    m.kontroll()
    m.build()

# ================================================================== ÄLG: gungdjur på fjäder, skivor av slagtålig plast
if bygg("Lek_Alg"):
    m = L("Lek_Alg")
    # sitsen 48 cm över marken (ärende 53). Djuret ritas i sina gamla mått och skalas och sänks sist: sidorna går ner på var sin
    # sida om fjädern, som sitter i en plåt strax under sitsen.
    S_, NER, FRAM = .80, .190, .030
    vv, FR = 6.5, .067
    for l, n, sg in ((0, 22, 8), (1, 10, 5), (2, 5, 3)):
        N = int(vv * n)
        P = [(FR * cos(2 * pi * i / n), .045 + .340 * min(max((i / n - .6) / (vv - 1.2), 0), 1) + .0, FR * sin(2 * pi * i / n)) for i in range(N + 1)]
        P = [(x, y + .012 * (min(i / n, .6) / .6 if i / n < .6 else 1) + (.012 * max(i / n - vv + .6, 0) / .6), z) for i, (x, y, z) in enumerate(P)]
        m.ror(P, .0105, ROD, (sg,) * 3, (l,))
    m.kol(lambda: m.lathe([(.078, .0), (.078, .39)], "Tra", (8, 6, 6), lods=ALL, col="metal"))
    m.skiva((0, .028, 0), (0, 1, 0), .125, .010, STAL, 28, .002, ALL)                 # fot- och toppfläns med klammer
    m.skiva((0, .4005, 0), (0, 1, 0), .076, .010, STAL, 28, .002, ALL)
    for i in range(4):
        v = pi / 4 + i * pi / 2
        m.bult((.108 * cos(v), .038, .108 * sin(v)), (0, 1, 0), .009)
        for y, sg in ((.038, 1),):
            m.platta(ruta(.034, .030, .006, 2), (FR * cos(v + .5), y + .012, FR * sin(v + .5)), (cos(v + .5), 0, sin(v + .5)), (0, 1, 0), .03, STAL, fas=.002, lods=L0)
    m.platta(ruta(.40, .40, .025, 4), (0, -.136, 0), (1, 0, 0), (0, 0, 1), .328, "Betong", fas=.010, lods=ALL)
    m.kol(lambda: m.box(-.20, .20, -.3, .028, -.20, .20, "Tra", ALL, "concrete"))
    n0, k0 = len(m.f), len(m.col)
    kropp = catmull([(-.405, .62), (-.375, .775), (-.28, .815), (-.13, .800), (.03, .800), (.14, .845), (.24, .835), (.30, .74), (.305, .56), (.315, .42), (.285, .375), (.205, .375), (.18, .43), (.15, .515), (.03, .545),
                     (-.12, .545), (-.225, .50), (-.255, .42), (-.285, .375), (-.365, .378), (-.395, .43), (-.40, .52)], 4)
    huvud = catmull([(.10, .60), (.09, .74), (.13, .90), (.20, 1.04), (.24, 1.10), (.215, 1.175), (.265, 1.185), (.32, 1.150), (.42, 1.145), (.53, 1.090), (.64, 1.020), (.725, .975), (.755, .915), (.735, .855), (.67, .830),
                     (.60, .845), (.53, .870), (.475, .855), (.455, .775), (.425, .715), (.40, .790), (.365, .770), (.335, .68), (.30, .59), (.20, .56)], 4)
    for s_ in (-1, 1):
        m.platta(kropp, (s_ * .0945, 0, 0), (0, 0, 1), (0, 1, 0), .019, BRUN, fas=.005, steg=4)
        for z, y in ((-.30, .70), (.21, .66), (.05, .60), (-.16, .60)):
            m.skiva((s_ * .104, y, z), (s_, 0, 0), .014, .005, STAL, 14, .002, L01)
        m.platta(catmull([(.43, .955), (.60, .915), (.69, .900), (.72, .905), (.70, .885), (.60, .893), (.43, .930)], 3), (s_ * .0305, 0, 0), (0, 0, 1), (0, 1, 0), .002, SVART, fas=0, lods=L0)      # mun
        m.skiva((s_ * .0295, .955, .705), (s_, 0, 0), .011, .002, SVART, 14, 0, L01)            # näsborre
        m.skiva((s_ * .0295, 1.065, .455), (s_, 0, 0), .024, .003, "Papper", 18, .001, L01)     # öga
        m.skiva((s_ * .0325, 1.062, .460), (s_, 0, 0), .013, .002, SVART, 14, 0, L01)
        # horn: skovlar som lutar utåt
        lu = math.radians(30)
        horn = catmull([(-.03, -.03), (.05, -.03), (.075, .055), (.145, .085), (.215, .070), (.205, .125), (.150, .160), (.205, .205), (.180, .240), (.115, .225), (.130, .300), (.095, .325), (.050, .265), (.030, .335), (-.010, .340),
                        (-.020, .265), (-.075, .300), (-.105, .270), (-.075, .200), (-.130, .180), (-.125, .135), (-.055, .110), (-.040, .050)], 3)
        m.platta(horn, (s_ * .043, 1.155, .32), (0, 0, 1), (s_ * sin(lu), cos(lu), 0), .015, GUL, fas=.004, steg=3)
        m.platta(ruta(.075, .06, .012, 3, 0, 0), (s_ * .0345, 1.12, .33), (0, 0, 1), (0, 1, 0), .010, STAL, fas=.0015, lods=L0)
        for z in (.31, .35):
            m.bult((s_ * .0395, 1.108, z), (s_, 0, 0), .005, lods=L0)
        # handtag och fotpinnar
        for y, z, i_, e_ in ((.985, .235, .029, .215), (.545, .245, .104, .225)):
            m.ror([(s_ * i_, y, z), (s_ * e_, y, z)], .0125, STAL, (12, 6, 4), ALL)
            m.lathe([(.0165, i_ + .035), (.0185, i_ + .040), (.0165, i_ + .046), (.0165, e_ - .010), (.0195, e_ - .004), (.0195, e_ + .006), (.013, e_ + .011)] if s_ > 0 else
                    [(.013, -e_ - .011), (.0195, -e_ - .006), (.0195, -e_ + .004), (.0165, -e_ + .010), (.0165, -i_ - .046), (.0185, -i_ - .040), (.0165, -i_ - .035)], GUMMI, (16, 8, 5), "x", (0, y, z), ALL)
            m.skiva((s_ * i_, y, z), (s_, 0, 0), .026, .006, STAL, 16, .002, L01)
    m.platta(huvud, (0, 0, 0), (0, 0, 1), (0, 1, 0), .058, BRUN, fas=.007, steg=4)
    m.platta(ruta(.30, .36, .06, 6), (0, .817, -.13), (1, 0, 0), (0, 0, 1), .022, GUMMI, fas=.006, steg=2)       # sits
    for x in (-.0945, .0945):
        for z in (-.24, -.02):
            m.skiva((x, .8278, z), (0, 1, 0), .011, .0025, STAL, 12, .001, L0)
    m.platta(ruta(.163, .22, .012, 3), (0, .7500, -.0375), (1, 0, 0), (0, 0, 1), .009, STAL, fas=.0015, lods=ALL)             # vinkeljärn mellan fjädern och sidorna
    for s_ in (-1, 1):
        m.platta(ruta(.24, .17, .012, 3, -.0375, .670), (s_ * .0815, 0, 0), (0, 0, 1), (0, 1, 0), .006, STAL, fas=.0015, lods=ALL)
    # samma kollision som förut: kropp, hals, huvud, horn (hopslagna) och sits
    for P, b in (([(-.40, .4555), (.30, .4555), (.30, .82), (-.38, .81)], .105), ([(.10, .70), (.32, .60), (.52, .90), (.24, 1.10)], .060), ([(.22, 1.10), (.52, .87), (.74, .84), (.74, .96), (.50, 1.11), (.26, 1.19)], .06)):
        m.kol(lambda: m.prism(P, -b, b, "Tra"))
    m.kol(lambda: m.box(-.15, .15, .806, .83, -.31, .05, "Tra", ALL, "metal"))
    ner = lambda p: (p[0], p[1] * S_ - NER, p[2] * S_ + FRAM)                               # noqa: E731
    nn = lambda n: tuple(V3((n[0] * S_, n[1], n[2])).normalized())                           # noqa: E731
    m.f[n0:] = [([ner(p) for p in P], U, nn(n), mt, l, *([nn(q) for q in r] if r else r for r in R)) for P, U, n, mt, l, *R in m.f[n0:]]
    m.col[k0:] = [([[ner(p) for p in P] for P in fs], ner(c), g) for fs, c, g in m.col[k0:]]
    m.build()

# ================================================================== SKYLT
if bygg("Lek_Skylt"):
    m = L("Lek_Skylt")
    m.lathe([(.030, -.6), (.030, 1.945)], STAL, (20, 12, 6), caps=False)
    m.lathe([(.0325, 1.925), (.0325, 1.952), (.028, 1.960), (.0, 1.965)], SVART, (20, 12, 6), caps=True)
    m.kol(lambda: m.lathe([(.030, -.6), (.030, 1.965)], "Tra", (14, 10, 6), col="metal"))
    m.platta(ruta(.55, .70, .030, 6, 0, 1.58), (0, 0, .0455), (1, 0, 0), (0, 1, 0), .003, STAL, fas=.0008, uvr="lekskylt", fram="LekSkylt", steg=2)
    for y in (1.4275, 1.838):                                                  # förstärkningsskenor och klammer på baksidan
        m.platta(ruta(.46, .030, .003, 1), (0, y, .0390), (1, 0, 0), (0, 1, 0), .009, STAL, fas=.0015, lods=L01)
        m.lathe([(.0302, -.014), (.0335, -.014), (.0335, .014), (.0302, .014)], STAL, (20, 12, 6), "y", (0, y, 0), L01, caps=False)
        for s_ in (-1, 1):
            m.platta(ruta(.026, .028, .004, 2), (s_ * .043, y, .0305), (1, 0, 0), (0, 1, 0), .006, STAL, fas=.001, lods=L01)
            m.bult((s_ * .046, y, .0275), (0, 0, -1), .005, lods=L0)
            m.skiva((s_ * .046, y, .0470), (0, 0, 1), .007, .0015, STAL, 12, .0005, L0)
    m.kol(lambda: m.box(-.275, .275, 1.23, 1.93, .034, .047, "Tra", ALL, "metal"))
    m.build()
spara()
