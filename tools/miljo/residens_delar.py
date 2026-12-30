r"""Delarna till Residensstadens torg: klippta lindar, granitsteg, bänkar, kiosk och fontän.

    blender.exe -b --factory-startup --python tools\miljo\residens_delar.py -- <fbx-mapp> <mats.json> <ut_residens_delar_x.json> [del ...]
Origo i marknivå, framsidan mot +Z, +X till vänster framifrån. För plan mark. Fontänen och den vågformade bänken är egna former."""
import math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, mo, cylkol  # noqa: E402
from mathutils import noise  # noqa: E402
from torget import svarv_vid, kantig, lada, rund_ring  # noqa: E402
from vaxtbas import V, L1, L2, kort, r  # noqa: E402
LOV = [r("LindLov", 256 * i + 4, 256 * j + 2, 256 * i + 252, 256 * j + 254, 1024) for j in range(4) for i in range(4)]
INNE = [("LindInne", *q[1:]) for q in LOV[:8]]
N3 = lambda p, s, fro: noise.noise(Vector(p) * s + Vector((fro * 7.13, fro * 3.7, fro * 1.9)))


def ny(namn):
    m = V(namn)
    m.usage = M.usage
    return m


# ---------------------------------------------------------------- klippt lind. Raden löper längs X, 6,2 m mellan träden
def lind(fro):
    m, rng = ny(f"Lind_Klippt_0{fro}"), random.Random(40 + fro)
    HX, HZ, Y0, Y1 = 3.12, 1.66, 2.30 + (.0, .12, -.08)[fro - 1], 5.85 + (.0, -.10, .12)[fro - 1]
    CY, HY = (Y0 + Y1) / 2, (Y1 - Y0) / 2

    def punkt(q):
        """Kubens yta -> kronans yta: rundade kanter, ojämn klippning."""
        s = max(1e-6, abs(q[1]) ** 4.5 + abs(q[2]) ** 4.5) ** (-1 / 4.5) * max(abs(q[1]), abs(q[2]), 1e-6)      # rundad tvärs raden, rak längs den: grannarnas kronor går i varandra
        p = Vector((q[0] * (HX + .22), CY + q[1] * s * HY, q[2] * s * HZ))
        if abs(q[0]) == 1:
            n = Vector((q[0], 0, 0))
        else:
            n = Vector((0, abs(q[1]) ** 3.5 * (1 if q[1] > 0 else -1) / HY, abs(q[2]) ** 3.5 * (1 if q[2] > 0 else -1) / HZ)).normalized()
        ner, upp = max(0, -n.y), max(0, n.y)
        d = .27 * N3(p, .52, fro) + .13 * N3(p, 1.5, fro + 3)
        d += ner * (.45 * N3(p, .62, fro + 6) + .18 * N3(p, 1.5, fro + 7) - .50 * math.exp(-(p.x / 1.1) ** 2)) + upp * (.30 * N3(p, .55, fro + 9) + .14 * N3(p, 1.7, fro + 8))
        return p + n * d, n
    sidor = [(k, s, 4 * a * b) for k, s, a, b in [(0, s, HY, HZ) for s in (-1, 1)] + [(1, s, HX, HZ) for s in (-1, 1)] + [(2, s, HX, HY) for s in (-1, 1)]]

    def slump(k, s):
        q = [rng.uniform(-1, 1), rng.uniform(-1, 1)]
        q.insert(k, s)
        return punkt(q)
    for l, (n, h0, h1) in ((0, (27, .40, .64)), (1, (11, .62, .92)), (2, (5.4, .98, 1.35))):
        for k, s, area in sidor:
            glest = .40 if k == 0 else .48 if (k, s) == (1, -1) else 1.     # mot grannen och undertill är det tunnare: grenarna skymtar
            for _ in range(round(area * n * glest)):
                p, no = slump(k, s)
                t = no.cross(Vector((0, 1, 0)))
                t = t.normalized() if t.length > .15 else Vector((1, 0, 0))
                u = t.cross(no)
                u = u if u.y >= 0 else -u
                a = rng.gauss(0, 1.0) if abs(no.y) < .8 else rng.uniform(0, 6.28)
                langs = (u * cos(a) + t * sin(a) + no * rng.uniform(.10, .75)).normalized()
                h = rng.uniform(h0, h1)
                ut = (no + Vector((rng.uniform(-.5, .5), rng.uniform(-.1, .7), rng.uniform(-.5, .5)))).normalized()
                in_ = rng.uniform(.0, .30) if l == 0 else .10
                kort(m, p - langs * h * .6 - no * in_, langs, ut, h, rng.choice(LOV[:12] if l < 2 else LOV[:8]), (.06, .30), (l,), None, .12 if l == 0 else 0, 1, 0, .55, no)
        if l == 0:                                                          # skott som växt ut sedan klippningen
            for k, s, area in sidor:
                for _ in range(round(area * (4.5 if k else 1.5))):
                    p, no = slump(k, s)
                    d = (no + Vector((rng.uniform(-.6, .6), rng.uniform(.0, .8), rng.uniform(-.6, .6)))).normalized()
                    kort(m, p - no * .12, d, Vector((rng.uniform(-1, 1), .7, rng.uniform(-1, 1))), rng.uniform(.24, .46), rng.choice(LOV[12:]), (.12, .5), (0,), None, .15, 1, 0, .5, no)
        for _ in range((210, 110, 50)[l]):                                  # mörka löv inuti, så att himlen inte lyser igenom överallt
            q = [rng.uniform(-.80, .80), rng.uniform(-.28, .74), rng.uniform(-.70, .70)]
            p = Vector((q[0] * HX, CY + q[1] * HY, q[2] * HZ))
            d = Vector([rng.gauss(0, 1) for _ in range(3)]).normalized()
            h = rng.uniform(.8, 1.15) * (1, 1.25, 1.6)[l]
            kort(m, p - d * h * .5, d, Vector([rng.gauss(0, 1) for _ in range(3)]), h, rng.choice(INNE), (.03, .12), (l,), None, 0, 1, 0, .5)
    # stammen: olika grov och krokig, med rothals, och knotor där grenarna sågats av
    R0, bx, bz = rng.uniform(.125, .175), rng.uniform(-.07, .07), rng.uniform(-.06, .06)
    W = [(bx * sin(t * 2.6), -.35 + 2.95 * t, bz * sin(t * 3.3 + 1)) for t in (i / 14 for i in range(15))]
    n0 = len(m.f)
    ror(m, W, lambda t: R0 * (1 + .75 * math.exp(-((t - .09) / .055)) * (t > .09) + .75 * (t <= .09)) * (1 - .18 * t) * (1 + .05 * sin(t * 23 + fro)) + .055 * math.exp(-((t - .93) / .05) ** 2), "LindBark", ALL, (14, 9, 6))
    for i in range(n0, len(m.f)):                                           # inte helt rund
        P, U, n, mat, l, S = m.f[i]
        m.f[i] = ([tuple(Vector(p) * 1 + Vector((p[0] - 0, 0, p[2])) * (.10 * sin(3 * math.atan2(p[2], p[0]) + 2.2 * p[1] + fro) + .05 * sin(5 * math.atan2(p[2], p[0]) - 3 * p[1]))) for p in P], U, n, mat, l, S)
    topp = Vector(W[-1])
    for i in range(7):                                                      # bärande grenar, mest längs raden
        s = -1 if i % 2 else 1
        a = rng.uniform(-.75, .75)
        d = Vector((s * cos(a), 0, sin(a)))
        L, h = rng.uniform(1.7, 2.9) * (1 - .35 * abs(sin(a))), rng.uniform(.25, 1.7)
        if i == 6:
            d, L, h = Vector((.1, 0, .05)), .6, 2.3
        fot = topp - Vector((0, rng.uniform(.0, .32), 0))
        G = [fot + d * L * t + Vector((0, h * (t ** .75) + .10 * sin(t * 7 + i), 0)) + Vector((0, 0, .08 * sin(t * 6 + 2 * i))) for t in (j / 7 for j in range(8))]
        r0 = rng.uniform(.050, .074)
        ror(m, [tuple(p) for p in G], lambda t: r0 * (1 - .62 * t) * (1 + .10 * sin(t * 31 + i)), "LindBark", ALL if i < 4 else L01, (8, 5, 3))
        for j in range(5):
            b = G[2 + j]
            e = (d * rng.uniform(-.2, .8) + Vector((rng.uniform(-.7, .7), rng.uniform(.2, 1.1), rng.uniform(-1, 1)))).normalized()
            l_ = rng.uniform(.5, .95)
            ror(m, [tuple(b + e * l_ * t + Vector((0, .10 * sin(t * 4), .05 * sin(t * 9 + j)))) for t in (0, .33, .66, 1)], lambda t: .022 * (1 - .6 * t), "LindBark", L01 if j % 2 else L0, (5, 4, 3))
    cylkol(m, R0 * 1.5, R0 * 1.05, -.35, .35, 8, "wood")
    cylkol(m, R0 * 1.05, R0 * .95, .35, 2.8, 8, "wood")
    m.build()


DELAR = {"lind": lambda: [lind(i) for i in (1, 2, 3)]}
if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in DELAR.items():
        if not VAL or n in VAL:
            f()
    mo.spara()
