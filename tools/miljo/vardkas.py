r"""Vårdkas (ärende 17): grånade stockar resta som en kon kring ett inre av ris och ved, med sten runt foten. Fram -y, z upp, ca 4,6 m högt."""
import math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as d  # noqa: E402
t0 = time.time()
S = s.scen()
rng = random.Random(5)
D = []


def res(n, r0, r1, topp, l0, l1, tj, oppen=.0, fro=0, krok=.03):
    """n stockar i en ring: foten på radien r0-r1, alla lutar mot samma knippe uppe vid z = topp."""
    for i in range(n):
        a = -math.pi / 2 + (i + rng.uniform(.15, .85)) / n * 2 * math.pi
        if abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < oppen:
            continue
        r = rng.uniform(r0, r1)
        fot = Vector((r * math.cos(a), r * math.sin(a), rng.uniform(-.28, -.12)))
        c = a + rng.uniform(.5, 1.25)                                       # går förbi mitten på samma sida: ger den vridna toppen
        k = Vector((rng.uniform(.08, .24) * math.cos(c), rng.uniform(.08, .24) * math.sin(c), topp + rng.uniform(-.25, .2)))
        u = (k - fot).normalized()
        L = rng.uniform(l0, l1)
        r_ = rng.uniform(*tj)
        D.append(d.stock(fot, fot + u * L, r_, r_ * rng.uniform(.55, .72), rng.randrange(10 ** 6), krok * rng.uniform(.3, 1.3), 26, 18, rng.randint(4, 9), .10, .45))
        for _ in range(rng.choice((1, 2, 2, 3, 4))):                        # kapade kvistar: korta, tjocka tappar
            tk = rng.uniform(.18, .92)
            v = (u * .55 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.2, .5)))).normalized()
            q = fot + u * L * tk
            D.append(d.stock(q, q + v * (r_ + rng.uniform(.03, .16)), r_ * .26, r_ * .17, rng.randrange(10 ** 6), .02, 6, 8, 0, 0., 1e-6))


res(9, 1.05, 1.25, 3.35, 4.4, 5.0, (.070, .090), .30, krok=.006)
res(22, 1.35, 1.60, 3.20, 3.9, 4.9, (.060, .088), .28, krok=.007)
res(38, 1.75, 2.05, 3.05, 3.4, 4.7, (.052, .085), .24, krok=.008)
res(20, 2.05, 2.35, 2.85, 2.3, 3.9, (.050, .075), .30, krok=.009)
tr = d.tramat("trad", (.235, .222, .20), (.080, .073, .064), (.15, .10, .055), .80, 1., .34)
d.samla("stockar", D, tr)
D = []
for i in range(170):                                                        # ris och klen ved inuti, syns i öppningen
    a, z = rng.uniform(0, 6.3), rng.uniform(.0, 1.5)
    r = rng.uniform(.1, 1.15) * (1 - z / 3.6)
    p = Vector((r * math.cos(a), r * math.sin(a), z))
    u = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.2, .7))).normalized()
    L = rng.uniform(.5, 1.1)
    q0, q1 = p - u * L / 2, p + u * L / 2
    if min(q0.z, q1.z) < -.05 or max(math.hypot(q0.x, q0.y) / (1.55 - .42 * max(0, q0.z)), math.hypot(q1.x, q1.y) / (1.55 - .42 * max(0, q1.z))) > .86:
        continue
    x = rng.uniform(.008, .028)
    D.append(d.stock(q0, q1, x, x * .5, rng.randrange(10 ** 6), .05, 9, 7, 1, .3))
d.samla("ris", D, d.tramat("rismat", (.17, .13, .10), (.055, .040, .030), (.12, .06, .035), .6))
m = s.Nod("naver")                                                          # näver och tändved i öppningen
P = m.pos()
naver = m.ut(m.mix(m.ramp(m.brus(P, 40, 4), .5, .6), (.30, .24, .18), (.085, .055, .035)), .7, m.brus(P, 60, 4), .004)
D = []
for i in range(11):
    x, y, z = rng.uniform(-.40, .40), rng.uniform(-1.55, -1.15), rng.uniform(.01, .10)
    n, R_, L = 10, rng.uniform(.05, .10), rng.uniform(.14, .26)
    V = [(R_ * math.cos(k / n * 2.6) * (1 + .1 * j), j * L / 3, R_ * math.sin(k / n * 2.6) * (1 - .06 * j)) for j in range(4) for k in range(n + 1)]
    F = [(j * (n + 1) + k, j * (n + 1) + k + 1, (j + 1) * (n + 1) + k + 1, (j + 1) * (n + 1) + k) for j in range(3) for k in range(n)]
    D.append((d.vrid(np.array(V), Matrix.Rotation(rng.uniform(0, 6.3), 4, "Z") @ Matrix.Rotation(rng.uniform(-.4, .4), 4, "X"), (x, y, z)), F, {}))
d.samla("naver", D, naver)
D = []
for i in range(260):                                                        # yxflisor, barkbitar och kvistar som blev kvar när kasen restes
    a = rng.uniform(0, 6.3)
    r = rng.gauss(2.05, .42) if rng.random() < .7 else rng.uniform(.4, 1.6)
    if r > 3.0:
        continue
    x, y, M = r * math.cos(a), r * math.sin(a), Matrix.Rotation(rng.uniform(0, 6.3), 4, "Z") @ Matrix.Rotation(rng.uniform(-.22, .22), 4, "X")
    k = rng.random()
    if k < .55:                                                             # flisa: ljust virke, spetsig i ändarna
        L, B, T_ = rng.uniform(.05, .13), rng.uniform(.018, .042), rng.uniform(.004, .009)
        V = [(-L / 2, 0, 0), (-L * .2, -B / 2, 0), (L * .3, -B / 2, 0), (L / 2, B * .2, 0), (L * .1, B / 2, 0), (-L * .3, B * .4, 0)]
        f = rng.uniform(.0, .45)
    elif k < .85:                                                           # barkbit
        L, B, T_ = rng.uniform(.07, .20), rng.uniform(.03, .07), rng.uniform(.004, .008)
        V = [(-L / 2, -B * .3, 0), (-L * .1, -B / 2, .006), (L / 2, -B * .4, 0), (L * .45, B * .4, 0), (0, B / 2, .008), (-L * .45, B * .3, 0)]
        f = rng.uniform(.55, 1.)
    else:
        L = rng.uniform(.15, .55)
        P, F, A = d.stock((-L / 2, 0, .012), (L / 2, 0, .014), rng.uniform(.004, .010), .003, rng.randrange(10 ** 6), .05, 7, 5, 0, 0.)
        D.append((d.vrid(P, M, (x, y, .004)), F, {"fro": rng.uniform(.55, 1.)}))
        continue
    V = np.array([(p, q, h + T_) for p, q, h in V] + [(p, q, h) for p, q, h in V])
    F = [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(j + 6, (j + 1) % 6 + 6, (j + 1) % 6, j) for j in range(6)]
    D.append((d.vrid(V, M, (x, y, .006)), F, {"fro": f}))
m = s.Nod("flisor")
P, f = m.pos(), m.attr("fro")
g = m.mix(m.ramp(f, .48, .52), m.mix(m.brus(P, 60, 4), (.185, .135, .080), (.300, .245, .165)), m.mix(m.brus(P, 60, 5), (.030, .022, .016), (.095, .068, .050)))
d.samla("flisor", D, m.ut(m.mix(1, g, m.mix(f, (.75, .73, .70), (1.1, 1.08, 1.05)), "MULTIPLY"), .88, m.brus(P, 120, 4), .0012))
G = []
for i in range(60):                                                         # gräs som vuxit upp mellan stenarna
    a, r = rng.uniform(0, 6.3), rng.uniform(1.95, 2.55)
    G.append((r * math.cos(a), r * math.sin(a), -.01))
d.gras("gras", G, 3, d.grasmat(), (.10, .28))
D, LAG = [], []
for i in range(120):                                                        # stenarna håller foten på plats
    a = rng.uniform(0, 6.3)
    if abs((a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi) < .26:
        continue
    w = rng.uniform(.16, .46)
    lag = rng.random() < .28
    r = rng.uniform(1.95, 2.45) if not lag else rng.uniform(1.95, 2.2)
    P, F = d.sten((w, w * rng.uniform(.65, .95), w * rng.uniform(.5, .8)), rng.randrange(10 ** 6), 24)
    (LAG if lag else D).append((d.vrid(P, Matrix.Rotation(rng.uniform(0, 6), 4, "Z") @ Matrix.Rotation(rng.uniform(-.4, .4), 4, "X"), (r * math.cos(a), r * math.sin(a), w * .12)), F, {}))
from mathutils.bvhtree import BVHTree  # noqa: E402
for P, F, A in LAG:                                                         # den övre stenen sänks tills den vilar på de undre, annars står den på marken
    T = [BVHTree.FromPolygons([tuple(p) for p in q[0]], q[1]) for q in D]
    h = 0.
    for p in P[P[:, 2] < P[:, 2].mean()][::9]:
        for t in T:
            q = t.ray_cast(Vector((p[0], p[1], 3)), Vector((0, 0, -1)))[0]
            h = max(h, q.z - p[2]) if q else h
    if h < .30:
        D.append((P + np.array((0, 0, max(0, h - .05))), F, A))
d.samla("stenar", D, s.stenmat("stenar", .45, .90))
print("klart bygge", round(time.time() - t0), "s", flush=True)
d.kor("vardkas", "vardkas", {"snett": ((-4.6, -8.6, 1.75), (0, 0, 2.12), 52), "fram": ((0, -9.6, 1.6), (0, 0, 2.12), 52), "nara": ((1.0, -4.6, 1.6), (.1, 0, 1.15), 52), "topp": ((-2.4, -4.4, 2.2), (0, 0, 3.55), 60)})
print("KLAR", round(time.time() - t0), "s")
