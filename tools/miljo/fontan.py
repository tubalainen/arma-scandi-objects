r"""Gjutjärnsfontän med två skålar i en rund stenbassäng: stommen, vattnet och höstlöven som tre modeller.

    blender.exe -b --factory-startup --python tools\miljo\fontan.py -- <fbx-mapp> <mats.json> <ut.json>
Origo i marknivå mitt i bassängen. Muren går 1,1 m under origo och kanten ligger 0,60 m över: högst 15 graders lutning."""
import json, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "smaobjekt"))
import modell as mo  # noqa: E402
from modell import M, ALL, L0, L01, TILE, GM, sub, mid, sin, cos, pi  # noqa: E402
from mathutils import Vector  # noqa: E402
BOTTEN, KANT, YTA = -1.10, .60, .51
NEDRE, OVRE = 8, 6                                                          # pipar per skål
VARV, MUR = (72, 48, 24), (96, 64, 40)
LAGE = {}


def yta(m, G, mat, l, sg=1, sluten=True, skala=TILE):
    """Rutnät G[j][i] med mjuka normaler. sg vänder normalen."""
    J, I = len(G), len(G[0])
    V = [[Vector(p) for p in r] for r in G]
    N = []
    for j in range(J):
        rad = []
        for i in range(I):
            a = V[j][(i + 1) % I] - V[j][i - 1] if sluten else V[j][min(i + 1, I - 1)] - V[j][max(i - 1, 0)]
            b = V[min(j + 1, J - 1)][i] - V[max(j - 1, 0)][i]
            n = b.cross(a) * sg
            rad.append(n.normalized() if n.length > 1e-12 else None)
        N.append(rad)
    u = [0.]
    for i in range(1, I + 1):
        u.append(u[-1] + max((V[j][i % I] - V[j][i - 1]).length for j in range(J)))
    v = [[0.] * (I + 1)]
    for j in range(1, J):
        v.append([v[-1][i] + (V[j][i % I] - V[j - 1][i % I]).length for i in range(I + 1)])
    for j in range(J - 1):
        for i in range(I if sluten else I - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            P, U, S = [], [], []
            for a, b in q:
                p = V[a][b % I]
                if any((p - x).length < 1e-5 for x in P):
                    continue
                P.append(p), U.append((v[a][b] / skala, u[b] / skala) if mat.startswith(("Gard", "StangTra")) else (u[b] / skala, v[a][b] / skala))      # träets ådring följer stången
                S.append(N[a][b % I])
            if len(P) < 3:
                continue
            f = (P[1] - P[0]).cross(P[2] - P[0])
            if len(P) == 4:
                f += (P[2] - P[0]).cross(P[3] - P[0])
            if f.length < 1e-10:
                continue
            f.normalize()
            medel = sum((n for n in S if n), Vector())
            if f.dot(medel) < 0:
                f = -f
            S = [tuple(n) if n and n.dot(f) > .25 else tuple(f) for n in S]
            m.face([tuple(p) for p in P], U, tuple(f), mat, (l,), S)


def svarv(m, delar, mat, form=lambda a, r, y, t: (r, y), sg=-1, lods=ALL):
    """Svarvad kropp där radien får variera runt om. delar = profilbitar, skarp kant mellan dem."""
    langd = sum(len(d) - 1 for d in delar)
    for l in lods:
        n, k = VARV[l], 0
        for d in delar:
            P = d if l < 2 or len(d) < 4 else [d[0]] + d[2:-1:2] + [d[-1]]
            G = []
            for j, (r, y) in enumerate(P):
                t = (k + j * (len(d) - 1) / (len(P) - 1)) / langd
                G.append([(lambda q: (q[0] * sin(a), q[1], q[0] * cos(a)))(form(a, r, y, t)) for a in (2 * pi * i / n for i in range(n))])
            yta(m, G, mat, l, sg)
            k += len(d) - 1


def kurva(P, n=5):
    """Mjuk kurva genom profilpunkterna (Catmull-Rom)."""
    Q = [P[0]] + list(P) + [P[-1]]
    ut = []
    for i in range(1, len(Q) - 2):
        for k in range(n):
            t = k / n
            ut.append(tuple(.5 * (2 * Q[i][c] + (Q[i + 1][c] - Q[i - 1][c]) * t + (2 * Q[i - 1][c] - 5 * Q[i][c] + 4 * Q[i + 1][c] - Q[i + 2][c]) * t * t
                                  + (3 * Q[i][c] - Q[i - 1][c] - 3 * Q[i + 1][c] + Q[i + 2][c]) * t ** 3) for c in range(len(P[0]))))
    return ut + [tuple(P[-1])]


def ror(m, vag, rad, mat, lods=ALL, kant=(10, 6, 4), platt=1.):
    """Rör längs en väg; rad(t) = radien."""
    for l in lods:
        W = [Vector(p) for p in (vag if l == 0 else vag[::2] + ([vag[-1]] if (len(vag) - 1) % 2 else []))]
        G, u = [], None
        for j, p in enumerate(W):
            d = (W[min(j + 1, len(W) - 1)] - W[max(j - 1, 0)]).normalized()
            if u is None:
                u = Vector((0, 1, 0)).cross(d)
                u = u.normalized() if u.length > .05 else Vector((1, 0, 0))
            u = (u - d * u.dot(d)).normalized()
            w, r = d.cross(u), rad(j / (len(W) - 1))
            G.append([tuple(p + u * (cos(2 * pi * i / kant[l]) * r * platt) + w * (sin(2 * pi * i / kant[l]) * r)) for i in range(kant[l])])
        yta(m, G, mat, l, -1)


def vaggar(m, r0, r1, y0, y1, n, mat):
    """Ihålig ring som n konvexa kollisionsbitar."""
    for k in range(n):
        a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
        P = [[(r * sin(v), y, r * cos(v)) for r, v in ((r0, a), (r1, a), (r1, b), (r0, b))] for y in (y0, y1)]
        F = [P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)]
        m.col.append((F, mid(P[0] + P[1]), GM[mat]))


def cylkol(m, r0, r1, y0, y1, n, mat):
    P = [[(r * sin(2 * pi * i / n), y, r * cos(2 * pi * i / n)) for i in range(n)] for r, y in ((r0, y0), (r1, y1))]
    m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % n], P[1][(i + 1) % n], P[1][i]] for i in range(n)], mid(P[0] + P[1]), GM[mat]))


def pip(a, n, bredd=.075):
    """0..1: hur nära vinkeln a ligger en av n pipar."""
    d = abs((a * n / (2 * pi) + .5) % 1 - .5) * 2 * pi / n
    return math.exp(-(d / bredd) ** 2)


def skal(m, r, y, djup, stam, n, nock):
    """Skål: räfflad undersida, rundad läpp, pipar där vattnet rinner över, slät insida."""
    under = kurva([(stam, y - djup), (stam * 1.25, y - djup * .96), (r * .45, y - djup * .80), (r * .74, y - djup * .50), (r * .90, y - djup * .20), (r * .955, y - .045)], 4)
    lapp = kurva([(r * .955, y - .045), (r * 1.0, y - .040), (r * 1.022, y - .018), (r * 1.012, y + .006), (r * .975, y + .012), (r * .945, y - .004)], 3)
    inne = kurva([(r * .945, y - .004), (r * .90, y - djup * .165), (r * .70, y - djup * .42), (r * .40, y - djup * .66), (stam * .8, y - djup * .74)], 3)

    def raffla(a, q, h, t):
        k = max(0, min(1, (q - stam * 1.3) / (r * .3))) * max(0, min(1, (r * .95 - q) / (r * .06)))
        return q + .020 * r / .95 * k * abs(cos(nock * a / 2)) ** .7, h - .012 * k * abs(cos(nock * a / 2)) ** .7

    def lappen(a, q, h, t):
        g = pip(a, n, .075 * .95 / r) * max(0, min(1, (q - r * .945) / (r * .05)))
        return q + .048 * g, h - .026 * g
    svarv(m, [under], "FontJarn", raffla)
    svarv(m, [lapp], "FontJarnKant", lappen)
    svarv(m, [inne], "FontJarn")


def stomme():
    m = M("Fontan")
    # ---- bassängen
    for d, mat in (([(2.05, BOTTEN), (2.05, .075)], "FontSten"), ([(2.05, .075), (2.0, .115)], "FontSten"), ([(2.0, .115), (2.0, .462)], "FontSten"),
                   ([(1.76, .462), (1.76, .08)], "FontStenVat"), ([(1.76, .08), (.30, .062)], "FontStenVat")):
        m.lathe(d, mat, MUR, lods=ALL, caps=False)
    m.lathe([(2.29, -.95), (2.052, -.06)], "FontSten", MUR, lods=ALL, caps=False)         # under marken, även i 15 graders slänt: håller borta gräs som rotar sig precis utanför och sticker in genom väggen
    m.lathe([(2.02, .455), (1.74, .455)], "FontSten", MUR, lods=L0, caps=False)           # syns i fogarna
    prof = [(2.105, .462), (2.12, .478), (2.12, .562), (2.112, .582), (2.094, .596), (2.07, KANT), (1.785, KANT - .004), (1.755, KANT - .010), (1.738, KANT - .028), (1.735, .50), (1.75, .462)]
    st = 14
    for l in (0, 1):
        n = (8, 4)[l]
        for k in range(st):
            g = .0024
            a0, a1 = 2 * pi * k / st + g, 2 * pi * (k + 1) / st - g
            vink = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
            for (r0, h0), (r1, h1) in zip(prof, prof[1:] + prof[:1]):
                L = math.hypot(r1 - r0, h1 - h0)
                nr, nh = (h1 - h0) / L, -(r1 - r0) / L
                N = lambda a: (nr * sin(a), nh, nr * cos(a))
                for a, b in zip(vink, vink[1:]):
                    q = [(r0, h0, a), (r0, h0, b), (r1, h1, b), (r1, h1, a)]
                    m.face([(r * sin(v), h, r * cos(v)) for r, h, v in q], [(v * 1.9 / TILE + k * .37, (h + r) / TILE) for r, h, v in q], N((a + b) / 2), "FontSten", (l,), [N(v) for r, h, v in q])
            for a, sg in ((a0, -1), (a1, 1)):
                P = [(r * sin(a), h, r * cos(a)) for r, h in prof]
                m.face(P, [(r / TILE, h / TILE) for r, h in prof], (sg * cos(a), 0, -sg * sin(a)), "FontSten", (l,))
    m.lathe([(2.0, .462), (2.12, .478), (2.12, .575), (2.08, KANT), (1.75, KANT - .006), (1.735, .50), (1.76, .462)], "FontSten", MUR, lods=(2,), caps=False)
    vaggar(m, 1.74, 2.11, .02, KANT, 20, "concrete")
    cylkol(m, 2.05, 2.05, BOTTEN, .07, 20, "concrete")
    # ---- foten: stenplint, sedan gjutjärn med blad
    svarv(m, [[(.52, .05), (.52, .20)], kurva([(.52, .20), (.51, .222), (.48, .23)], 3), [(.48, .23), (.36, .232)]], "FontStenVat")
    fot = kurva([(.40, .232), (.405, .275), (.37, .30), (.31, .315), (.275, .36), (.285, .43), (.265, .50), (.19, .56), (.150, .60)], 4)
    svarv(m, [fot], "FontJarn", lambda a, r, y, t: (r * (1 + .055 * max(0, min(1, (y - .31) / .05)) * max(0, min(1, (.57 - y) / .06)) * abs(cos(4 * a)) ** .6), y))
    ring = lambda r, y, h, b: kurva([(r, y), (r + b * .8, y + h * .15), (r + b, y + h * .5), (r + b * .8, y + h * .85), (r, y + h)], 2)
    svarv(m, [ring(.148, .597, .046, .032)], "FontJarnKant")
    skaft = kurva([(.150, .640), (.128, .70), (.112, .80), (.108, .90), (.118, .97), (.135, 1.0)], 3)
    svarv(m, [skaft], "FontJarn", lambda a, r, y, t: (r * (1 - .10 * abs(sin(6 * a)) ** 2 * min(1, max(0, (y - .66) / .04)) * min(1, max(0, (.985 - y) / .03))), y))
    svarv(m, [ring(.132, .997, .034, .024)], "FontJarnKant")
    # ---- nedre skålen med fyra svängda konsoler
    skal(m, .95, 1.33, .30, .135, NEDRE, 24)
    for k in range(4):
        a = pi / 4 + k * pi / 2
        S = kurva([(.115, .70), (.20, .655), (.285, .70), (.30, .80), (.245, .90), (.27, .99), (.39, 1.055), (.52, 1.122)], 4)
        ror(m, [(r * sin(a), y, r * cos(a)) for r, y in S], lambda t: .026 - .010 * abs(2 * t - 1), "FontJarn", platt=.75)
        for r, y, q in ((.215, .70, .034), (.335, 1.0, .030)):                                    # snäckan i svängen
            V = [(r + q * (1 - .75 * t) * cos(5.2 * pi * t), y + q * (1 - .75 * t) * sin(5.2 * pi * t)) for t in (i / 18 for i in range(19))]
            ror(m, [(x * sin(a), h, x * cos(a)) for x, h in V], lambda t: .010, "FontJarnKant", (0,), (8, 4, 4))
    # ---- mellanstammen: vas och räfflad pelare
    vas = kurva([(.150, 1.105), (.165, 1.15), (.135, 1.19), (.090, 1.22), (.100, 1.27), (.145, 1.35), (.150, 1.43), (.110, 1.50), (.072, 1.55)], 4)
    svarv(m, [vas], "FontJarn", lambda a, r, y, t: (r * (1 + .05 * abs(cos(6 * a)) ** .6 * max(0, min(1, (y - 1.27) / .04)) * max(0, min(1, (1.50 - y) / .05))), y))
    svarv(m, [ring(.070, 1.548, .030, .020)], "FontJarnKant")
    svarv(m, [kurva([(.070, 1.576), (.062, 1.66), (.060, 1.78), (.072, 1.86), (.086, 1.885)], 3)], "FontJarn", lambda a, r, y, t: (r * (1 - .10 * sin(4 * a) ** 2), y))
    # ---- övre skålen och kotten
    skal(m, .50, 2.05, .17, .085, OVRE, 18)
    svarv(m, [kurva([(.075, 1.922), (.080, 1.97), (.045, 2.01), (.036, 2.07), (.050, 2.11)], 3)], "FontJarn")
    svarv(m, [ring(.048, 2.108, .020, .014)], "FontJarnKant")
    kotte = kurva([(.040, 2.126), (.070, 2.16), (.078, 2.20), (.066, 2.25), (.040, 2.30), (.018, 2.325)], 4)
    svarv(m, [kotte], "FontJarn", lambda a, r, y, t: (r * (1 + .10 * max(0, sin(6 * a + 95 * y)) * max(0, sin(6 * a - 95 * y))), y))
    svarv(m, [[(.018, 2.325), (.014, 2.355)], [(.014, 2.355), (.0, 2.355)]], "FontJarnKant", lods=L01)
    cylkol(m, .50, .40, .05, .32, 10, "concrete")
    cylkol(m, .27, .17, .32, .62, 8, "metal")
    cylkol(m, .14, .14, .62, 1.05, 8, "metal")
    cylkol(m, .30, .97, 1.05, 1.34, 12, "metal")
    cylkol(m, .14, .10, 1.34, 1.88, 8, "metal")
    cylkol(m, .12, .52, 1.88, 2.055, 10, "metal")
    cylkol(m, .07, .03, 2.055, 2.35, 6, "metal")
    m.build()


def bana(r0, y0, y1, v, a, n=12, upp=0.):
    """Vattnets väg från pipen till ytan under."""
    g = 9.82
    T = (upp + math.sqrt(upp * upp + 2 * g * (y0 - y1))) / g
    return [((r0 + v * t) * sin(a), y0 + upp * t - g * t * t / 2, (r0 + v * t) * cos(a)) for t in (T * i / n for i in range(n + 1))]


def vatten():
    m = M("Fontan_Vatten")
    m.usage = ()
    rng = random.Random(5)
    for r, y, n in ((1.755, YTA, (6, 3, 1)), (.888, 1.300, (4, 2, 1)), (.463, 2.024, (3, 1, 1))):
        for l in ALL:
            k = n[l]
            P = [(r * (1 - i / k), y) for i in range(k + 1)]
            m.lathe(P, "FontVatten", MUR, lods=(l,), caps=False)
    for antal, r, y0, y1, v, tj in ((NEDRE, .997, 1.306, YTA - .01, .50, .0130), (OVRE, .556, 2.026, 1.29, .34, .0095)):
        for k in range(antal):
            a = 2 * pi * k / antal
            B = bana(r - .03, y0, y1, v, a)
            LAGE.setdefault("lag", []).append((r, y0, y1, v, a))
            fas = rng.uniform(0, 6)
            for sida in (-1, 0, 1):                                              # tre trådar per pip: inget slätt rör
                W = [(x + cos(a) * (sida * .012 + .006 * sin(fas + i * .9 + sida)), h, z - sin(a) * (sida * .012 + .006 * sin(fas + i * .9 + sida))) for i, (x, h, z) in enumerate(B)]
                ror(m, W, lambda t: tj * (1 - .45 * t) * (.8 if sida else 1) * (1 + .22 * sin(fas + 19 * t + 2 * sida)), "FontStrale", ALL if sida == 0 else L0, (6, 4, 3))
    for k in range(9):                                                                  # toppstrålen faller ut som ett litet paraply
        a = 2 * pi * k / 9 + .2
        B = bana(.004, 2.35, 2.02, .20 + .05 * (k % 2), a, 14, 1.75 + .12 * (k % 3))
        ror(m, B, lambda t: .0065 * (1 - .35 * t) * (1 + .3 * sin(23 * t + k)), "FontStrale", ALL if k % 3 == 0 else L0, (5, 4, 3))
    m.build()


def lov():
    """Höstlöv på botten, i driva mot muren, i skålarna och några på kanten."""
    m = M("Fontan_Lov")
    m.usage = ()
    rng = random.Random(11)

    def blad(x, y, z, lut, l):
        s, a, k = rng.uniform(.035, .062), rng.uniform(0, 2 * pi), rng.uniform(.004, .016)
        mat = rng.choice(("FontLovGul", "FontLovGul", "FontLovRod", "FontLovBrun", "FontLovBrun"))
        f = Vector((sin(a), rng.uniform(-lut, lut), cos(a))).normalized()
        h = Vector((cos(a), rng.uniform(-lut, lut), -sin(a)))
        n = f.cross(h).normalized()
        n = n if n.y > 0 else -n
        h = n.cross(f)
        o = Vector((x, y, z))
        spin = [o - f * s, o + n * k * .2, o + f * s]
        for q in (1, -1):
            K = [o - f * s * .45 + h * q * s * .52 + n * k, o + f * s * .15 + h * q * s * .60 + n * k * 1.3, o + f * s * .62 + h * q * s * .26 + n * k * .8]
            for P in ([spin[0], K[0], K[1], spin[1]], [spin[1], K[1], K[2], spin[2]]):
                c = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
                c = c if c.dot(n) > 0 else -c
                U = [((p - o).dot(f), (p - o).dot(h)) for p in P]
                m.face([tuple(p) for p in P], U, tuple(c), mat, l)
                if l != (2,):
                    m.face([tuple(p - n * .0012) for p in P], U, tuple(-c), mat, l)
    vind = 2.4                                                                            # lövsidan
    for i in range(250):
        a = rng.gauss(vind, 1.15)
        r = 1.72 - abs(rng.gauss(0, .30)) if i % 5 else rng.uniform(.60, 1.7)
        r = max(.58, r)
        driva = .15 * math.exp(-((a - vind) / .8) ** 2) * max(0, 1 - (1.72 - r) / .42)
        blad(r * sin(a), .084 + rng.uniform(.004, .03) + driva * rng.uniform(.3, 1), r * cos(a), .35 if driva > .02 else .12, ALL if i % 3 == 0 else L01 if i % 3 == 1 else L0)
    for i in range(46):
        a, r = rng.uniform(0, 2 * pi), .15 + .62 * math.sqrt(rng.random())
        blad(r * sin(a), 1.10 + .19 * (r / .855) ** 2.1 + rng.uniform(.012, .03), r * cos(a), .12, ALL if i % 3 == 0 else L01)
    for i in range(14):
        a, r = rng.uniform(0, 2 * pi), .10 + .28 * math.sqrt(rng.random())
        blad(r * sin(a), 1.925 + .10 * (r / .45) ** 2.1 + rng.uniform(.012, .025), r * cos(a), .12, L01)
    for i in range(11):
        a, r = rng.gauss(vind, 1.5), rng.uniform(1.82, 2.05)
        blad(r * sin(a), KANT + .006, r * cos(a), .03, L01)
    m.build()


if __name__ == "__main__":                                                   # torget.py lånar formverktygen
    for f in (stomme, vatten, lov):
        f()
    Path(mo.INFO).with_name("fontan_lage.json").write_text(json.dumps(LAGE), encoding="utf-8")
    mo.spara()
