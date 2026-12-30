r"""Etapp 2, omgång 3: skogen, vattnet och syrenbersån. Vindskydd, eldstad, badbrygga med stege, ankare, nätställ, syrenberså.

    blender.exe -b --factory-startup --python tools\miljo\vatten.py -- <fbx-mapp> <mats.json> <ut_vatten.json> [namn...]
Origo i marknivå, framsidan mot +Z, +X åt vänster framifrån. Bryggans origo ligger i vattenytan: Game Master ställer den där."""
import math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, yta, cylkol, mo  # noqa: E402
from torget import kula, svarv_vid, lada, rund_ring  # noqa: E402
from vaxter import knol  # noqa: E402
from vaxtbas import bland, gras, r, kort  # noqa: E402
from stadspark import lodrat, langs, kluven, bekla  # noqa: E402
from kyrkogard import ny  # noqa: E402
import by_tex  # noqa: E402
L1, L2 = (1,), (2,)
SYM = [r("Syren", 512 * (k % 2), 256 * (k // 2) + 2, 512 * (k % 2) + 512, 256 * (k // 2) + 254, 1024) for k in range(4)]                       # mattor som lindas runt klasen, en per färgton
SYK = [[r("Syren", 128 * i + 2, 514 + 128 * k, 128 * i + 126, 638 + 128 * k, 1024) for i in range(8)] for k in range(4)]      # små knippen
TI = lambda *a, fot="ner": r("VxSyren", *a, 512, 256, fot)
SYREN = (TI(178, 14, 365, 195), TI(374, 0, 512, 150), TI(180, 140, 365, 254), TI(374, 100, 512, 215))


def stock(m, a, b, r0, r1, mat, rng, andar=("Ring1", "Ring2", "RingGra"), kant=(10, 7, 4), lods=ALL, krok=.012, col=True):
    """Rund stock med sågade ändar."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    f1, f2, k, o1, o2 = rng.uniform(0, 6), rng.uniform(0, 6), rng.uniform(-krok, krok), rng.random(), rng.random()
    ring = andar if isinstance(andar, str) else "RingGra" if mat.startswith(("GardTraMork", "TimmerMork")) else rng.choice(andar)
    for l in lods:
        n, st = kant[l], (4, 2, 1)[l]
        G = []
        for j in range(st + 1):
            t = j / st
            p = a.lerp(b, t) + u * (k * sin(pi * t))
            R = (r0 + (r1 - r0) * t)
            G.append([tuple(p + (u * cos(q) + w * sin(q)) * (R * (1 + .035 * sin(2 * q + f1) + .02 * sin(5 * q + f2 + 3 * t)))) for q in (2 * pi * i / n for i in range(n))])
        n0 = len(m.f)
        yta(m, G, mat, l, -1)
        for q in range(n0, len(m.f)):                                       # ådringen löper längs stocken, varje stock har sin egen bit av texturen
            P, uv, *resten = m.f[q]
            m.f[q] = (P, [(x + o1, y + o2) if mat.startswith(("Gard", "StangTra")) else (y + o1, x + o2) for x, y in uv], *resten)
        for g, dd in ((G[0], -d), (G[-1], d)):
            P = g if (Vector(g[1]) - Vector(g[0])).cross(Vector(g[2]) - Vector(g[0])).dot(dd) > 0 else g[::-1]
            c = sum((Vector(p) for p in P), Vector()) / n
            if isinstance(andar, str):
                m.face(P, [((Vector(p) - c).dot(u) / .5 + .5, (Vector(p) - c).dot(w) / .5 + .5) for p in P], tuple(dd), andar, (l,))
            else:                                                           # årsringar, ringarna fyller hela änden
                R_ = max((Vector(p) - c).length for p in P) * 2.04
                m.face(P, [by_tex.uv(ring, (Vector(p) - c).dot(u) / R_ + .5, (Vector(p) - c).dot(w) / R_ + .5) for p in P], tuple(dd), "ByVara", (l,))
    if col:
        Q = [[tuple(p + (u * x + w * y) * R * .92) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, R in ((a, r0), (b, r1))]
        m.col.append(([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 4], Q[1][(i + 1) % 4], Q[1][i]] for i in range(4)], mid(Q[0] + Q[1]), GM["wood"]))


def platta(m, P, t, mat, lods=ALL, col="wood"):
    """Fyrhörning P med tjockleken t nedåt längs normalen."""
    V_ = [Vector(p) for p in P]
    n = (V_[1] - V_[0]).cross(V_[3] - V_[0]).normalized()
    n = n if n.y > 0 else -n
    A, B = [tuple(p) for p in V_], [tuple(p - n * t) for p in V_]
    m.solid([A, B] + [[A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]] for i in range(4)], mat, lods, col)


# ---------------------------------------------------------------- vindskyddet
def vindskydd():
    m, rng = ny("Vindskydd"), random.Random(41)
    T, B, D, HB, HF = "Timmer", 1.85, 1.25, 1.02, 2.18                      # halva bredden, halva djupet, höjd bak och fram
    for x in (-B, 0, B):                                                    # stenar under hörnen, går djupt
        for z in (-D, D):
            kluven(m, (x, -.30, z), (.24, .48, .24), rng, rng.choice(("RestSten", "RestStenRod")), ALL, vrid=rng.uniform(0, 3), lut=.08)
    r0 = .092
    tak = lambda z: HB + (HF - HB) * (z + D) / (2 * D)                       # takets underkant
    y, STEG = .24, .160                                                     # stockarna ligger tätt, med mossa i fogarna

    def mossa(a, b, ut):                                                    # smal, ojämn mossa i fogen, hela vägen ut till stockändarna
        a, b, ut, upp = Vector(a), Vector(b), Vector(ut), Vector((0, 1, 0))
        for l in ALL:
            n = max(2, round((b - a).length / .16)) if l == 0 else 1
            G = []
            for j in range(n + 1):
                w = rng.uniform(.050, .063) if l == 0 else .056
                c = a.lerp(b, j / n) + upp * (rng.uniform(-.006, .006) if l == 0 else 0)
                G.append([tuple(c + ut * w), tuple(c + upp * .034), tuple(c - ut * w), tuple(c - upp * .034)])
            yta(m, G, "FogMossa", l, -1 if (b - a).cross(ut).y > 0 else 1)
            for g, s in ((G[0], -1), (G[-1], 1)):
                dd = (b - a).normalized() * s
                P = g if (Vector(g[1]) - Vector(g[0])).cross(Vector(g[2]) - Vector(g[0])).dot(dd) > 0 else g[::-1]
                m.face(P, [(p[2] / 2 + p[0] / 2, p[1] / 2) for p in P], tuple(dd), "FogMossa", (l,))
    while y < HF - .05:                                                     # sidorna: liggande stockar som blir kortare uppåt mot taket
        zb = max(-D, -D + (y + .10 - HB) / (HF - HB) * 2 * D) if y + .10 > HB else -D
        for sx in (-1, 1):
            R = r0 * rng.uniform(.93, 1.06)
            stock(m, (sx * B, y, zb - (.20 if zb == -D else .02)), (sx * B, y, D + rng.uniform(.10, .20)), R, R * .96, rng.choice((T, T, "TimmerMork")), rng)
            if y + STEG < HF - .05:
                mossa((sx * B, y + STEG / 2, zb - (.16 if zb == -D else 0)), (sx * B, y + STEG / 2, D + .10), (1, 0, 0))
        y += STEG
    nb = round((HB + .06 - .155 - (.24 + STEG / 2)) / STEG)                 # bakväggen, en halv stock högre, ända upp mot takåsen
    for i in range(nb + 1):
        yb = .24 + STEG / 2 + (HB + .06 - .155 - .24 - STEG / 2) * i / nb
        R = r0 * rng.uniform(.95, 1.06)
        stock(m, (-B - .20, yb, -D), (B + .20, yb, -D), R, R * .97, rng.choice((T, T, "TimmerMork")), rng)
        mossa((-B - .185, yb + .079, -D), (B + .185, yb + .079, -D), (0, 0, 1))
    mossa((-B - .185, .24, -D), (B + .185, .24, -D), (0, 0, 1))
    stock(m, (-B - .20, .20, D), (B + .20, .20, D), .10, .095, T, rng)      # syllen fram
    for sx in (-1, 1):                                                      # stolpar fram bär takåsen
        stock(m, (sx * (B - .19), .10, D - .02), (sx * (B - .19), HF - .05, D - .02), .080, .072, T, rng)
    stock(m, (-B - .34, HF, D - .02), (B + .34, HF, D - .02), .090, .080, T, rng)
    stock(m, (-B - .30, HB + .06, -D), (B + .30, HB + .06, -D), .085, .080, T, rng)
    stock(m, (-B - .30, tak(0) + .03, 0), (B + .30, tak(0) + .03, 0), .080, .075, T, rng, col=False)
    n0 = len(m.f)
    for i in range(12):                                                     # golvet: brits av plank
        z = -D + .16 + .198 * i
        n1 = len(m.f)
        m.box(-B + .09, B - .09, .345, .385, z - .095, z + .095, "BroTra", ALL, None)
        langs(m, n1, (1, 0, 0), rng)
    m.box(-B + .08, B - .08, -.05, .385, -D + .06, D + .02, {"*": None}, col="wood")
    m.box(-B + .09, B - .09, .02, .34, D - .005, D + .018, "BroTra", ALL, None)
    ut_ = .42                                                               # taket: brädor på längden med näver och torv ovanpå
    nn = Vector((0, 2 * D, -(HF - HB))).normalized()
    P = lambda x, z, h: tuple(Vector((x, tak(z) + .115, z)) + nn * h)
    for sx in (-1, 1):                                                      # sparrar ovanpå väggarna: tätar trappan mot taket
        for dy in (.045, -.075):
            stock(m, (sx * B, tak(-D) + dy, -D - .20), (sx * B, tak(D) + dy, D + .16), .078, .072, T, rng, col=False)
    for i in range(19):
        x0, x1 = -B - .36 + (2 * B + .72) * i / 19, -B - .36 + (2 * B + .72) * (i + 1) / 19 - .008
        e = rng.uniform(-.015, .02)
        n1 = len(m.f)
        platta(m, [P(x0, -D - ut_, .024), P(x1, -D - ut_, .024), P(x1, D + ut_ + e, .024), P(x0, D + ut_ + e, .024)], .024, rng.choice(("GardTra", "BroTra", "GardTraLjus")), ALL, None)
        langs(m, n1, (0, HF - HB, 2 * D), rng)
    platta(m, [P(-B - .36, -D - ut_, .15), P(B + .36, -D - ut_, .15), P(B + .36, D + ut_, .15), P(-B - .36, D + ut_, .15)], .17, {"*": None}, ALL, "wood")
    for l, (nx, nz) in ((0, (22, 16)), (1, (10, 7)), (2, (3, 2))):          # torven
        hj = lambda x, z: .105 + .022 * sin(2.7 * x + 1) * sin(3.1 * z) + .014 * sin(7 * x + 4 * z)
        X, Z = [-B - .32 + (2 * B + .64) * i / nx for i in range(nx + 1)], [-D - ut_ + .05 + (2 * D + 2 * ut_ - .10) * i / nz for i in range(nz + 1)]
        yta(m, [[P(x, z, hj(x, z)) for x in X] for z in Z], "Torv", l, -1, False)
        for kant in ([(x, Z[0]) for x in X], [(x, Z[-1]) for x in X][::-1], [(X[-1], z) for z in Z], [(X[0], z) for z in Z][::-1]):
            for (xa, za), (xb, zb) in zip(kant, kant[1:]):
                Q = [P(xa, za, .024), P(xb, zb, .024), P(xb, zb, hj(xb, zb)), P(xa, za, hj(xa, za))]
                q = (Vector(Q[1]) - Vector(Q[0])).cross(Vector(Q[3]) - Vector(Q[0])).normalized()
                c = Vector(P(0, 0, .06))
                if q.dot(Vector(Q[0]) - c) < 0:
                    Q, q = Q[::-1], -q
                m.face(Q, [((p[0] + p[2]) / TILE, p[1] / TILE) for p in Q], tuple(q), "Torv", (l,))
    for z, s in ((D + ut_ - .03, 1), (-D - ut_ + .03, -1)):                  # mullbräda som håller torven
        a, b = P(-B - .38, z, .10), P(B + .38, z, .10)
        m.beam(a, b, .032, .15, "GardTraMork", ALL, None)
    for _ in range(300):                                                    # gräs på taket
        x, z = rng.uniform(-B - .28, B + .28), rng.uniform(-D - ut_ + .10, D + ut_ - .10)
        gras(m, P(x, z, .095), rng.uniform(.07, .20), rng, ax=rng.random() < .15)
    m.build()


def eldstad():
    m, rng = ny("Eldstad"), random.Random(43)
    n = 11
    for i in range(n):
        a = 2 * pi * i / n + rng.uniform(-.06, .06)
        kluven(m, (.56 * sin(a), .055 + rng.uniform(-.02, .02), .56 * cos(a)), (.155 * rng.uniform(.85, 1.1), .125 * rng.uniform(.8, 1.15), .115), rng, rng.choice(("RestSten", "RestStenRod", "SotSten")), ALL, vrid=a)
    cylkol(m, .68, .66, -.45, .14, 10, "concrete")
    for l, k in ((0, 18), (1, 10), (2, 6)):                                 # aska
        G = [[(R * (1 + .06 * sin(5 * v + 2)) * sin(v), h + .010 * sin(7 * v) * sin(9 * R), R * cos(v)) for v in (2 * pi * i / k for i in range(k))] for R, h in ((.50, .005), (.36, .035), (.18, .062), (.004, .072))]
        yta(m, G, "Aska", l, -1)
    for a, L, y in ((.3, .30, .10), (1.5, .27, .115), (2.55, .31, .10), (4.0, .22, .13), (5.2, .25, .12)):      # kolade vedklabbar
        d = Vector((sin(a), 0, cos(a)))
        stock(m, tuple(d * .06 + Vector((0, y + .06, 0))), tuple(d * (.06 + L) + Vector((0, y - .045, 0))), .036, .042, "Kol", rng, "Kol", (7, 5, 3), L01, col=False)
    for sx in (-1, 1):                                                      # järnställning med galler
        ror(m, [(sx * .47, -.30, 0), (sx * .47, .46, 0)], lambda t: .010, "TorgJarn", ALL, (6, 4, 3))
    ror(m, [(-.50, .46, 0), (.50, .46, 0)], lambda t: .009, "TorgJarn", ALL, (6, 4, 3))
    for x in (0, .24):                                                   # krokar och kaffepanna
        ror(m, [(x, .468, 0), (x, .40, .0), (x, .385, .012)], lambda t: .004, "TorgJarn", L0, (5, 4, 3))
    svarv_vid(m, 0, 0, [kurva([(.070, .175), (.082, .19), (.078, .26), (.052, .315)], 3), [(.052, .315), (.054, .322), (.020, .338), (.010, .350), (.001, .352)]], "SotJarn", L01)
    ror(m, [(.062 * cos(t), .315 + .078 * sin(t), 0) for t in (pi * i / 8 for i in range(9))], lambda t: .0035, "SotJarn", L01, (5, 4, 3))
    ror(m, [(-.072, .225, 0), (-.115, .27, 0), (-.13, .315, 0)], lambda t: .013 - .005 * t, "SotJarn", L01, (6, 4, 3))
    for a, L in ((pi / 2, 1.55), (-pi / 2, 1.55)):                           # sittstockar på var sida
        c = Vector((sin(a) * 1.42, .16, 0))
        stock(m, tuple(c + Vector((.05, 0, -L / 2))), tuple(c + Vector((-.05, 0, L / 2))), .175, .160, "Timmer", rng, kant=(14, 9, 5))
    for i in range(12):
        a = 2 * pi * i / 12 + rng.uniform(-.2, .2)
        gras(m, (.74 * sin(a), -.01, .74 * cos(a)), rng.uniform(.08, .20), rng)
    m.build()


# ---------------------------------------------------------------- badbryggan
def brygga():
    m, rng = ny("Badbrygga"), random.Random(47)
    L, B, Y = 4.0, .90, .52                                                 # halva längden, halva bredden, däckets höjd över vattnet. Stranden åt -Z
    n = 56
    for i in range(n):
        z = -L + 2 * L * (i + .5) / n
        e = rng.uniform(-.012, .012)
        n1 = len(m.f)
        m.box(-B + e, B + e, Y - .032 + rng.uniform(-.0015, .0015), Y, z - L / n + .006, z + L / n - .006, rng.choice(("BroTra", "BroTra", "GardTra", "GardTraLjus")), L01, None)
        langs(m, n1, (1, 0, 0), rng)
    m.box(-B, B, Y - .032, Y - .001, -L, L, "BroTra", L2, None)
    m.box(-B, B, Y - .06, Y, -L, L, {"*": None}, col="wood")
    n1 = len(m.f)
    for x in (-.68, 0, .68):                                                # bärlinor
        m.box(x - .038, x + .038, Y - .20, Y - .033, -L + .02, L - .02, "BroTra", ALL, None)
    langs(m, n1, (0, 0, 1), rng)
    for i, z in enumerate((-3.4, -1.2, 1.1, 3.55)):                          # pålar som går ned i botten
        for sx in (-1, 1):
            h = Y + (.52 if i == 3 else -.02)
            x = sx * (B + .10)
            stock(m, (x, -3.6, z), (x, h, z), .088, .080, "BryggPale", rng, kant=(12, 8, 5), krok=.02)
            svarv_vid(m, x, z, [[(.0885, -.32), (.0895, -.30), (.0885, .13), (.086, .16)]], "AlgPale", L01)      # våt och algig vid vattenlinjen
        m.box(-B - .16, B + .16, Y - .345, Y - .205, z - .115, z - .080, "BroTra", ALL, None)
    for sx in (-1, 1):                                                      # avbärare längs kanten
        m.box(sx * (B + .001) - .018, sx * (B + .001) + .018, Y - .17, Y - .035, -L, L, "GardTraMork", ALL, None)
    langs(m, len(m.f) - 36, (0, 0, 1), rng, ("GardTraMork",))
    # badstegen i slutet: bockade rör och trappsteg i trä
    for sx in (-1, 1):
        x = sx * .27
        ror(m, kurva([(x, Y + .005, L - .42), (x, Y + .62, L - .36), (x, Y + .92, L - .10), (x, Y + .78, L + .15), (x, Y + .10, L + .20), (x, -1.35, L + .34)], 5), lambda t: .021, "TorgZink", ALL, (10, 6, 4))
        svarv_vid(m, x, L - .42, [[(.052, Y), (.050, Y + .008), (.024, Y + .012)]], "TorgZink", L0)
        cylk = [(x + a, y, z + b) for y, z in ((Y, L - .42), (Y + .9, L - .10)) for a, b in ((-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03))]
        Q = [cylk[:4], cylk[4:]]
        m.col.append(([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 4], Q[1][(i + 1) % 4], Q[1][i]] for i in range(4)], mid(cylk), GM["metal"]))
    for k in range(6):
        y = Y - .20 - .27 * k
        z = L + .20 + .14 * max(0, (Y + .10 - y) / (Y + 1.45))
        m.box(-.25, .25, y - .016, y + .016, z - .055, z + .055, "BroTra", ALL if k < 4 else L0, None)
    m.box(-.30, .30, -1.2, Y - .10, L + .16, L + .34, {"*": None}, col="metal")
    # livboj på stolpe
    x, z, c = B + .10, 3.55, Y + .30
    G = [[(x - .10 - .042 * cos(q), c + (.245 + .058 * sin(q)) * sin(v), z + (.245 + .058 * sin(q)) * cos(v)) for q in (2 * pi * j / 8 for j in range(8))] for v in (2 * pi * i / 24 for i in range(25))]
    for l, a, b in ((0, 1, 1), (1, 2, 2), (2, 4, 4)):
        for k in range(4):                                                  # vitt med fyra röda fält
            for st, sl, mat in ((0, 4, "BojVit"), (4, 6, "BojRod")):
                S = [g[::b] for g in G[k * 6 + st:k * 6 + sl + 1][::a if l == 0 else (a if (sl - st) % a == 0 else 1)]]
                if S[-1] != G[k * 6 + sl][::b]:
                    S.append(G[k * 6 + sl][::b])
                yta(m, S, mat, l, -1)
    m.build()


# ---------------------------------------------------------------- ankaret
def ankare():
    F.VARV = (16, 10, 6)
    m, rng = ny("Ankare"), random.Random(53)
    J = "AnkarJarn"
    kluven(m, (0, -.10, 0), (.62, .40, .36), rng, "RestSten", ALL, lut=.06, varv=((20, 13), (12, 8), (7, 5)))      # stenen det står på
    m.box(-.58, .58, -.6, .24, -.32, .32, {"*": None}, col="concrete")
    y0, H = .30, 1.55
    ror(m, [(0, y0, 0), (0, y0 + .7, 0), (0, y0 + H, 0)], lambda t: .055 - .016 * t, J, ALL, (10, 7, 4))      # läggen
    A = [(-.62 * sin(t), y0 + .50 - .52 * cos(t), 0) for t in (-1.38 + 2.76 * i / 14 for i in range(15))]
    ror(m, A, lambda t: .060 - .030 * abs(2 * t - 1) ** 1.5, J, ALL, (10, 7, 4))                 # armarna
    for sx in (-1, 1):                                                      # flyn
        c, ut_ = Vector((sx * .575, y0 + .335, 0)), Vector((sx * .16, .99, 0)).normalized()
        n = Vector((ut_.y * sx, -ut_.x * sx, 0))
        P = [c - ut_ * .15 + Vector((0, 0, -.045)), c - ut_ * .15 + Vector((0, 0, .045)), c + ut_ * .05 + Vector((0, 0, .125)), c + ut_ * .20, c + ut_ * .05 + Vector((0, 0, -.125))]
        P = [p - n * .045 for p in P]
        Q = [[tuple(p + n * d) for p in P] for d in (-.012, .012)]
        m.solid([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 5], Q[1][(i + 1) % 5], Q[1][i]] for i in range(5)], J, ALL, "metal")
    ys = y0 + H - .20                                                       # stocken tvärs genom läggen
    ror(m, [(0, ys, -.62), (0, ys, 0), (0, ys, .56), (0, ys - .02, .64), (0, ys - .09, .67)], lambda t: .028, J, ALL, (8, 6, 4))
    for z in (-.64, .60):
        kula(m, 0, ys if z < 0 else ys - .13 + .02, z if z < 0 else .672, .045, J, L01)
    ror(m, [(.115 * sin(v), y0 + H + .085 + .115 * cos(v), 0) for v in (2 * pi * i / 18 for i in range(19))], lambda t: .017, J, ALL, (8, 5, 4))
    m.box(-.055, .055, y0 - .05, y0 + H, -.055, .055, {"*": None}, col="metal")
    m.box(-.62, .62, y0 - .05, y0 + .42, -.06, .06, {"*": None}, col="metal")
    K = kurva([(.0, y0 + H - .03, .03), (.10, y0 + H - .30, .12), (.17, y0 + .72, .20), (.13, y0 + .28, .30), (.30, y0 + .02, .34), (.52, .06, .44), (.40, .035, .66), (.10, .035, .72), (-.18, .035, .62)], 7)      # kättingen
    vag, s = [Vector(p) for p in K], 0.
    langd = [0.]
    for a, b in zip(vag, vag[1:]):
        langd.append(langd[-1] + (b - a).length)
    N = int(langd[-1] / .078)
    for i in range(N):
        t = langd[-1] * (i + .5) / N
        j = max(1, next(k for k, x in enumerate(langd) if x >= t))
        p, d = vag[j - 1].lerp(vag[j], (t - langd[j - 1]) / (langd[j] - langd[j - 1])), (vag[j] - vag[j - 1]).normalized()
        u = d.cross(Vector((0, 1, 0)) if abs(d.y) < .8 else Vector((1, 0, 0))).normalized()
        u = u if i % 2 else d.cross(u)
        ring = [tuple(p + d * (.052 * cos(v)) + u * (.030 * sin(v))) for v in (2 * pi * q / 8 for q in range(9))]
        ror(m, ring, lambda t: .0095, J, L0, (5, 4, 3))
        ror(m, ring[::2], lambda t: .0105, J, L1, (3, 3, 3))
    ror(m, [tuple(p) for p in vag[::4]], lambda t: .022, J, L2, (3, 3, 3))
    for i in range(12):
        a = 2 * pi * i / 12
        gras(m, (.66 * sin(a), -.01, .42 * cos(a)), rng.uniform(.10, .24), rng, ax=rng.random() < .25)
    m.build()


# ---------------------------------------------------------------- nätstället
def natstall():
    m, rng = ny("Natstall"), random.Random(59)
    L, H = 2.30, 1.86
    for x in (-L, 0, L):                                                    # bockar av stör
        for sz in (-1, 1):
            stock(m, (x, -.60, sz * .62), (x + rng.uniform(-.03, .03), H + .12, -sz * .05), .044, .036, rng.choice(("GardTra", "GardTraMork")), rng, kant=(9, 6, 4))
        stock(m, (x + .05, .62, -.46), (x + .05, .62, .46), .028, .026, "GardTra", rng, kant=(7, 5, 3), col=False)
    stock(m, (-L - .35, H + .055, 0), (L + .35, H + .055, 0), .046, .040, "GardTraLjus", rng, kant=(10, 7, 4), krok=.03)
    m.box(-L, L, .1, H, -.05, .05, {"*": None}, col="wood")
    for (x0, x1, y1, z0, fas) in ((-2.15, -.12, .42, .075, 0), (.14, 1.55, .60, .070, 2)):      # näten hänger dubbla över slanan
        for sz in (-1, 1):
            for l, (nx, ny_) in ((0, (26, 9)), (1, (12, 5)), (2, (5, 2))):
                def P(u, v):
                    x = x0 + (x1 - x0) * u
                    b = .050 * sin(9 * u * (x1 - x0) + fas + sz) * v + .028 * sin(21 * u + 2 * fas) * v
                    ner = y1 + .10 * abs(sin(pi * u * 3 + fas)) + (.12 if sz < 0 else 0)
                    return (x + .03 * sin(5 * v + 7 * u), H + .10 - (H + .10 - ner) * v, sz * (.012 + z0 * min(1, v * 3)) + b)
                for j in range(ny_):
                    for i in range(nx):
                        Q = [(i / nx, j / ny_), ((i + 1) / nx, j / ny_), ((i + 1) / nx, (j + 1) / ny_), (i / nx, (j + 1) / ny_)]
                        V_ = [P(*q) for q in Q]
                        uv = [((q[0] * (x1 - x0) * 1.35) / .15, q[1] * (H - y1) / .15) for q in Q]
                        n_ = (Vector(V_[1]) - Vector(V_[0])).cross(Vector(V_[3]) - Vector(V_[0])).normalized()
                        w = [.06 + .34 * q[1] for q in Q]
                        m.yta(V_, uv, [tuple(n_)] * 4, "VxNat", w, (l,), ut=n_)
            tel = [(x0 + (x1 - x0) * u, *P(u, 1.)[1:]) for u in (i / 20 for i in range(21))]      # telnen med flöten nertill
            ror(m, tel, lambda t: .006, "Rep", L01, (5, 3, 3))
            for i in range(1, 20, 3):
                x, y, z = tel[i]
                ror(m, [(x - .045, y, z), (x, y, z), (x + .045, y, z)], lambda t: .021 - .006 * abs(2 * t - 1), "Kork", L01, (8, 5, 3))
    for i, (r_, mat) in enumerate(((.135, "BojGlas"), (.115, "BojRod"))):        # flöten i rep på gaveln
        x, y, z = 1.95 + .22 * i, 1.12 - .22 * i, .085
        kula(m, x, y, z, r_ * .8, mat, L01)
        ror(m, [(x, y + r_ * .8, z), (x, H + .10, .03)], lambda t: .006, "Rep", L01, (5, 3, 3))
    for x, z, h in ((-1.3, .55, .30), (.9, -.52, .34)):                       # fisklåda och balja intill
        n0 = len(m.f)
        if z > 0:
            for a, b, c, d in ((-.34, .34, -.20, -.18), (-.34, .34, .18, .20), (-.34, -.32, -.18, .18), (.32, .34, -.18, .18)):
                m.box(x + a, x + b, .015, h - .06, z + c, z + d, "GardTra", ALL, None)
            m.box(x - .33, x + .33, .02, .05, z - .19, z + .19, "GardTra", ALL, None)
            m.box(x - .34, x + .34, -.05, h - .06, z - .20, z + .20, {"*": None}, col="wood")
        else:
            svarv_vid(m, x, z, [[(.20, -.02), (.255, h)], [(.255, h), (.240, h + .004), (.20, .06), (.001, .055)]], "HinkZink", ALL)
            cylkol(m, .2, .25, 0, .01, 6, "metal")
    m.build()


# ---------------------------------------------------------------- syrenbersån
def klase(m, fot, axel, L, ton, rng, langt):
    """Syrenklase med volym: kägelformad kropp av små blommor, knippen som bryter kanten, och två blad vid foten. langt = syns även på långt håll."""
    fot, d = Vector(fot), Vector(axel).normalized()
    a, R, v0, f0 = d.orthogonal().normalized(), L * rng.uniform(.20, .25), rng.uniform(0, 6), rng.uniform(0, 6)
    b = d.cross(a)
    mat, H, _ = SYM[ton]
    PR = ((0, .40), (.18, 1.), (.62, .66), (1., .05))
    rad = lambda t: next(r0 + (r1 - r0) * (t - t0) / (t1 - t0) for (t0, r0), (t1, r1) in zip(PR, PR[1:]) if t <= t1)
    P = lambda q, t, k=1.: fot + d * (L * t) + (a * cos(q) + b * sin(q)) * (R * rad(t) * k * (1 + .13 * sin(2 * q + f0 + 5 * t) + .10 * sin(9 * t + f0)))
    for l, (n, T) in enumerate(((6, (0, .18, .62, 1.)), (4, (0, .20, 1.)), (3, (0, .20, 1.)))):
        if l == 2 and not langt:
            continue
        s = 1.25 if l == 2 else 1.
        for t0, t1 in zip(T, T[1:]):
            for i in range(n):
                X = [(i, t0), (i + 1, t0), (i + 1, t1), (i, t1)]
                Q = [P(v0 + 2 * pi * x / n, t, s) for x, t in X]
                N = [tuple((a * cos(v0 + 2 * pi * x / n) + b * sin(v0 + 2 * pi * x / n) + d * .35).normalized()) for x, t in X]
                m.yta([tuple(p) for p in Q], [bland(H, x / n, t) for x, t in X], N, mat, [.25 + .30 * t for _, t in X], (l,), ut=(Q[1] + Q[2] + Q[3] + Q[0]) / 4 - fot - d * (L * (t0 + t1) / 2))
    for i in range(13):                                                     # knippen: varannat står rakt ut och bryter kanten, varannat ligger som ett fjäll på kroppen
        q, t = v0 + 2.4 * i, .04 + .90 * (i + rng.random()) / 13
        ut = a * cos(q) + b * sin(q)
        tv = d.cross(ut)
        h = L * rng.uniform(.34, .44) * (1 - .38 * t)
        la = (ut + d * rng.uniform(.5, .9)).normalized() if i % 2 else (d + ut * rng.uniform(.45, .75)).normalized()
        kort(m, P(q, t, .9) - la * h * (.40 if i % 2 else .22), la, tv + ut * .35 if i % 2 else ut - d * .5, h, SYK[ton][rng.randrange(8)], (.25 + .3 * t, .30 + .3 * t), L0, h, 0, 1, 0, .5, ut)
    for s in (-1, 1):                                                       # ett bladpar vid foten
        la = (a * s + d * .55).normalized()
        kort(m, fot - d * .02, la, d, rng.uniform(.09, .13), rng.choice(SYREN[2:]), (.2, .4), L0, None, .15, 1, 0, .4, d)


def bersa():
    m, rng = ny("Syrenbersa"), random.Random(61)
    RY, RI, H, OPP = 2.62, 1.78, 2.25, .30                                   # yttre och inre radie, höjd, halva öppningens vinkel
    RM, HB = (RY + RI) / 2, (RY - RI) / 2
    buk = lambda a, v: .085 * sin(5 * a + 1) * sin(3 * v + 2) + .060 * sin(11 * a + 4 * v) + .04 * sin(19 * a - 7 * v)

    def f(u, v):
        a = OPP + (2 * pi - 2 * OPP) * u
        P = [(HB, .02), (HB * 1.06, H * .55), (HB * .82, H * .90), (0, H * 1.06), (-HB * .82, H * .88), (-HB * 1.02, H * .55), (-HB * .92, .10)]
        t = v * (len(P) - 1)
        i = min(int(t), len(P) - 2)
        k = t - i
        d, y = P[i][0] * (1 - k) + P[i + 1][0] * k, P[i][1] * (1 - k) + P[i + 1][1] * k
        tx, ty = P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]
        e = math.hypot(tx, ty)
        nd, nny = ty / e, -tx / e
        slut = min(1, min(u, 1 - u) * 8)                                   # rundas av vid öppningen
        d *= .55 + .45 * slut ** .5
        b = buk(a, v * 6)
        rad = RM + d + nd * b
        return (rad * sin(a), max(.02, y * (.72 + .28 * slut ** .7) * (1 + .07 * sin(4 * a + 2) + .045 * sin(9 * a + .5) + .035 * sin(17 * a + 4)) + nny * b), rad * cos(a)), Vector((nd * sin(a), nny, nd * cos(a))).normalized()
    yt = RM * (2 * pi - 2 * OPP) * (2 * H + 2 * HB)
    bekla(m, [(f, yt)], rng, .85, SYREN, SYREN, 0.)
    for v0, v1 in ((.0, .26), (.80, 1.)):                                   # tätare nertill, där den mörka kärnan annars syns
        bekla(m, [(lambda u, v, v0=v0, v1=v1: f(u, v0 + (v1 - v0) * v), yt * (v1 - v0))], rng, .9, SYREN, SYREN, 0.)
    for s in (-1, 1):                                                       # gavlarna vid öppningen
        a = s * OPP
        g = lambda u, v, a=a, s=s: ((( RM + HB * .62 * (2 * u - 1)) * sin(a), .05 + H * .72 * v, (RM + HB * .62 * (2 * u - 1)) * cos(a)), Vector((-s * cos(a), 0, s * sin(a))))
        bekla(m, [(g, 2 * HB * .6 * H)], rng, .85, SYREN, SYREN, 0.)
    n = 12
    for i in range(n):                                                      # mörk kärna av grenar, och kollisionen
        a, b = OPP + .06 + (2 * pi - 2 * OPP - .12) * i / n, OPP + .06 + (2 * pi - 2 * OPP - .12) * (i + 1) / n
        for k, (dy, di, y1, mat) in enumerate(((HB * .45, HB * .45, H * .70, "HackKarna"), (HB * .9, HB * .9, H * .95, None))):
            Q = [[(R * sin(v), y, R * cos(v)) for R, v in ((RM - di, a), (RM + dy, a), (RM + dy, b), (RM - di, b))] for y in (.38 if mat else -.4, y1)]
            S = [Q[0], Q[1]] + [[Q[0][j], Q[0][(j + 1) % 4], Q[1][(j + 1) % 4], Q[1][j]] for j in range(4)]
            if mat:
                m.solid(S, mat, ALL, None)
            else:
                m.col.append((S, mid(Q[0] + Q[1]), GM["wood"]))
        for _ in range(3):                                                  # stammarna syns nertill
            v, R = rng.uniform(a, b), RM + rng.uniform(-.24, .24)
            p = Vector((R * sin(v), -.35, R * cos(v)))
            ror(m, [tuple(p), tuple(p + Vector((rng.uniform(-.05, .05), .55, rng.uniform(-.05, .05)))), tuple(p + Vector((rng.uniform(-.14, .14), 1.05, rng.uniform(-.14, .14))))], lambda t: .026 - .008 * t, "GardTraMork", L01, (6, 4, 3))
    for i in range(250):                                                    # blomklasarna: på korta skaft i skottens spetsar, oftast två och två
        u, v = rng.random(), rng.triangular(.05, .94, .38)
        p, no = f(u, v)
        p, no = Vector(p), Vector(no)
        d = (Vector((0, 1, 0)) + no * rng.uniform(.25, .75) + Vector((rng.uniform(-.25, .25), 0, rng.uniform(-.25, .25)))).normalized()
        sida = d.cross(Vector((rng.uniform(-1, 1), .1, rng.uniform(-1, 1)))).normalized()
        ton = rng.choices(range(4), (5, 3, 3, 2))[0]
        L = rng.uniform(.125, .19)
        for k in range(2 if i % 5 < 2 else 1):                                # paren är olika stora och sitter olika högt, annars liknar de fjärilar
            dd = (d + sida * (.75 if k else -.08)).normalized()
            klase(m, p + no * rng.uniform(.045, .085) + dd * .02 - d * (.05 * k), dd, L * (rng.uniform(.55, .75) if k else 1), ton, rng, i % 2 == 0 and not k)
    for i in range(130):                                                    # långa skott som vuxit ut sedan klippningen, mest upptill: ingen klippt låda
        u, v = rng.random(), rng.triangular(.22, .74, .46)
        p, no = f(u, v)
        d = (Vector((0, 1, 0)) + Vector(no) * rng.uniform(.1, .6) + Vector((rng.uniform(-.45, .45), 0, rng.uniform(-.45, .45)))).normalized()
        kort(m, Vector(p) - d * .06, d, Vector((rng.uniform(-1, 1), .3, rng.uniform(-1, 1))), rng.uniform(.24, .46), rng.choice(SYREN), (.15, .6), L01 if i % 2 else ALL, None, .12, 1, 0, .4, Vector(no))
    V_ = "PavVit"                                                           # trädgårdsbord och tre bänkar, avskavd vit färg
    F.VARV = (22, 14, 8)
    svarv_vid(m, 0, -.10, [[(.46, .690), (.475, .695), (.475, .722), (.462, .728)], [(.462, .728), (.001, .728)], [(.001, .690), (.46, .690)]], V_)
    svarv_vid(m, 0, -.10, [kurva([(.075, .10), (.050, .20), (.062, .40), (.038, .55), (.075, .69)], 3)], V_, L01)
    for k in range(3):
        a = k * 2 * pi / 3 + .5
        m.beam((.02 * sin(a), .16, -.10 + .02 * cos(a)), (.34 * sin(a), -.18, -.10 + .34 * cos(a)), .055, .050, V_, ALL, None)
    m.box(-.40, .40, .66, .728, -.50, .30, {"*": None}, col="wood"), m.box(-.07, .07, -.2, .66, -.17, -.03, {"*": None}, col="wood")
    for a in (pi, pi - 1.22, pi + 1.22):
        n0 = len(m.f)
        kol0 = len(m.col)
        for k in range(4):
            m.box(-.60, .60, .425, .450, -.17 + .088 * k - .038, -.17 + .088 * k + .038, V_, ALL, None)
        for k in range(3):
            m.box(-.60, .60, .56 + .115 * k, .635 + .115 * k, -.245 - .018 * k, -.223 - .018 * k, V_, ALL, None)
        for sx in (-1, 1):
            m.box(sx * .52 - .024, sx * .52 + .024, -.25, .424, .06, .108, V_, ALL, None)
            m.beam((sx * .52, -.25, -.21), (sx * .52, .87, -.29), .048, .045, V_, ALL, None)
            m.box(sx * .52 - .020, sx * .52 + .020, .365, .424, -.24, .11, V_, L01, None)
        m.box(-.60, .60, -.2, .45, -.24, .13, {"*": None}, col="wood")
        ca, sa, R = cos(a), sin(a), 1.30
        vr = lambda p, o=1: (p[0] * ca + p[2] * sa + o * R * sa, p[1], -p[0] * sa + p[2] * ca + o * R * ca)
        # bänken ser mot mitten: vänd ett halvt varv
        vv = lambda p, o=1: vr((-p[0], p[1], -p[2]), o)
        for i in range(n0, len(m.f)):
            Q, uv, nn, mt, l, sm, *rest = m.f[i]
            m.f[i] = ([vv(p) for p in Q], uv, vv(nn, 0), mt, l, [vv(q, 0) for q in sm] if sm else sm, *rest)
        for i in range(kol0, len(m.col)):
            S, c, g = m.col[i]
            m.col[i] = ([[vv(p) for p in s] for s in S], vv(c), g)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("vindskydd", vindskydd), ("eldstad", eldstad), ("brygga", brygga), ("ankare", ankare), ("nat", natstall), ("bersa", bersa)):
        if not VAL or n in VAL:
            f()
    mo.spara()
