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


# ---------------------------------------------------------------- huggen sten
def kontur(b, d, rad, l, steg=.22, inn=0.):
    """Rundad rektangel (x, z) runt mitten, med punkter längs sidorna så att ytan kan göras ojämn."""
    k = (4, 2, 1)[l]
    H = mo.rund(b, d, rad, k=k)
    if l == 2:
        return H
    ut = []
    for a, c in zip(H, H[1:] + H[:1]):
        L = math.dist(a, c) + 2 * inn                                       # lika många punkter i varje varv
        n = max(1, int(L / (steg * (1 + l)))) if L > .12 else 1
        ut += [(a[0] + (c[0] - a[0]) * i / n, a[1] + (c[1] - a[1]) * i / n) for i in range(n)]
    return ut


def block(m, x, z, b, d, y0, y1, rad, mat, fro=0, vrid=0., lods=ALL, grov=.004, horn=None, lut=0.):
    """Stenblock med rundade kanter och lite ojämn yta. Botten är öppen (syns aldrig)."""
    co, si = cos(vrid), sin(vrid)
    vr = lambda px, y, pz: (x + px * co + pz * si, y, z - px * si + pz * co)
    for l in lods:
        n = (3, 2, 1)[l]
        prof = [(0, y0), (0, (y0 + y1) / 2), (0, y1 - rad)] if l == 0 else [(0, y0), (0, y1 - rad)]
        prof += [(rad * (1 - cos(pi / 2 * i / n)), y1 - rad + rad * sin(pi / 2 * i / n)) for i in range(1, n + 1)]
        G = []
        for inn, y in prof:
            hr = max(.004, (horn or rad) - inn * .6)
            K = kontur(b - 2 * inn, d - 2 * inn, hr, l, inn=inn - (horn or rad) + hr)
            rad_ = []
            for px, pz in K:
                e = grov * (N3((px + fro, y, pz), 5, fro) + .6 * N3((px, y + fro, pz), 17, fro)) if l < 2 else 0
                q = max(1e-6, math.hypot(px, pz))
                rad_.append(vr(px + px / q * e, y + (e * .5 if y > y0 else 0) + lut * px, pz + pz / q * e))
            G.append(rad_)
        J = min(len(g) for g in G)
        assert all(len(g) == J for g in G), [len(g) for g in G]
        yta(m, G, mat, l, 1)
        P = G[-1]                                                           # ovansidan
        m.face(P, [((p[0] + fro * .37) / TILE, (p[2] + fro * .21) / TILE) for p in P], (0, 1, 0), mat, (l,))


def kollada(m, x, z, b, d, y0, y1, gm="concrete", vrid=0.):
    co, si = cos(vrid), sin(vrid)
    P = [[(x + px * co + pz * si, y, z - px * si + pz * co) for px, pz in ((-b / 2, -d / 2), (b / 2, -d / 2), (b / 2, d / 2), (-b / 2, d / 2))] for y in (y0, y1)]
    m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], mid(P[0] + P[1]), GM[gm]))


def steg():
    """Två låga granitsteg av lösa stenar, 4,6 m i fyrkant, med öppna fogar. Statyn står i mitten på 0,34 m."""
    m, rng = ny("Residens_Steg"), random.Random(3)
    fog = .010
    for y0, y1, S, inre in ((-.25, .17, 4.6, 3.30), (-.05, .34, 3.4, 0)):
        B_ = (S - inre) / 2 if inre else S / 3
        if inre:                                                            # nedre varvet: en ram av tolv stenar
            for sida in range(4):
                v = sida * pi / 2
                L = S - B_
                del_ = [0, L * rng.uniform(.30, .38), L * rng.uniform(.62, .70), L]
                for a, c in zip(del_, del_[1:]):
                    u = -S / 2 + (a + c) / 2
                    w = S / 2 - B_ / 2
                    block(m, u * cos(v) + w * sin(v), -u * sin(v) + w * cos(v), c - a - fog, B_ - fog, y0, y1 + rng.uniform(-.004, .003), .020, "ResGranit" if rng.random() < .75 else "ResGranitMork" if rng.random() < .3 else "ResGranit", sida * 5 + a, v)
        else:                                                               # övre: nio hällar
            for i in range(3):
                for j in range(3):
                    block(m, (i - 1) * B_, (j - 1) * B_, B_ - fog, B_ - fog, y0, y1 + rng.uniform(-.004, .003), .020, "ResGranit", i * 3 + j + 2, 0, ALL if (i, j) != (1, 1) else L01)
        m.box(-S / 2 + .03, S / 2 - .03, -.24, y1 - .03, -S / 2 + .03, S / 2 - .03, "ResGranitMork", col=None) if inre else m.box(-S / 2 + .03, S / 2 - .03, .10, y1 - .03, -S / 2 + .03, S / 2 - .03, "ResGranitMork", col=None)
        kollada(m, 0, 0, S, S, -.25, y1)
    m.build()


def stenbank():
    """Låg bänk av rödbrun granit: en tjock häll på två klossar."""
    m = ny("Stenbank")
    for s in (-1, 1):
        block(m, s * .74, .01 * s, .30, .40, -.25, .315, .018, "ResGranitRod", 3 + s, .02 * s)
        kollada(m, s * .74, 0, .30, .40, -.25, .32)
    block(m, 0, 0, 2.2, .54, .315, .465, .026, "ResGranitRod", 9, 0, grov=.005, horn=.035)
    m.box(-1.07, 1.07, .312, .33, -.24, .24, {"*": "ResGranitRod", "+y": None, "-x": None, "+x": None, "-z": None, "+z": None}, col=None)      # undersidan
    kollada(m, 0, 0, 2.2, .54, .32, .465)
    m.build()


def vagbank():
    """Egen bänk: ett band av gjuten betong som böljar i sidled och i höjd, gjutet i fem delar."""
    m = ny("Vagbank")
    LX = 6.8
    mitt = lambda s: Vector((-LX / 2 + LX * s, 0, .46 * sin(s * 5.6 - .5)))
    hojd = lambda s: .455 + .135 * sin(s * 10.2 + .5)
    bredd = lambda s: .50 + .07 * sin(s * 7.5 + 1)
    for l in ALL:
        n, k = (76, 38, 18)[l], (5, 3, 1)[l]
        S_ = [i / n for i in range(n + 1)]
        if l == 0:                                                          # en smal springa mellan delarna
            for f in (.2, .4, .6, .8):
                S_ += [f - .0042, f - .0020, f + .0020, f + .0042]
            S_ = sorted({round(x, 5) for x in S_ if min(abs(x - f) for f in (.2, .4, .6, .8)) > .0045 or min(abs(abs(x - f) - q) for f in (.2, .4, .6, .8) for q in (.0042, .0020)) < 1e-5})
        G = []
        for s in [0, *S_, 1]:
            p, d = mitt(s), (mitt(min(1, s + .01)) - mitt(max(0, s - .01))).normalized()
            sid = Vector((-d.z, 0, d.x))
            fg = .016 if l == 0 and any(abs(s - f) < .003 for f in (.2, .4, .6, .8)) else 0
            H, B_, R_ = hojd(s) - fg, bredd(s) - 2 * fg, .055
            hor = [(-B_ / 2 + .035, -.15), (-B_ / 2 + .035, .10), (-B_ / 2, .22)] + [(-B_ / 2 + R_ - R_ * cos(pi / 2 * i / k), H - R_ + R_ * sin(pi / 2 * i / k)) for i in range(k + 1)]
            tvar = [(-a, y) for a, y in hor[::-1]]
            C_ = hor + ([(0, H - .010)] if l < 2 else []) + tvar            # svagt skålad sits
            G.append([tuple(p + sid * a + Vector((0, y + (.0035 * N3((p.x, y, a), 6, 2) if l < 2 and y > 0 else 0), 0)) + d * (0 if 0 < s < 1 else (-.03 if s == 0 else .03) * 1)) for a, y in C_])
        kant = lambda g, t: [tuple(Vector(g[0]).lerp(Vector(q), 1)) for q in g]
        G = G[1:-1]
        yta(m, G, "ResBetong", l, -1, sluten=False)
        for g, sg in ((G[0], -1), (G[-1], 1)):
            d = (mitt(.01) - mitt(0)).normalized() if sg < 0 else (mitt(1) - mitt(.99)).normalized()
            j = len(g) // 2
            for a, c in zip(range(j), range(len(g) - 1, j - 1, -1)):         # änden delas i konvexa bitar
                Q = [g[a], g[a + 1], g[c - 1], g[c]] if a + 1 < c - 1 else [g[a], g[a + 1], g[c]]
                m.face(Q, [(q[2] / TILE, q[1] / TILE) for q in Q], tuple(d * sg), "ResBetong", (l,))
    for i in range(10):
        a, c = i / 10, (i + 1) / 10
        P = []
        for y in (0, 1):
            for s, sg in ((a, -1), (c, -1), (c, 1), (a, 1)):
                d = (mitt(min(1, s + .01)) - mitt(max(0, s - .01))).normalized()
                P.append(tuple(mitt(s) + Vector((-d.z, 0, d.x)) * (sg * bredd(s) / 2) + Vector((0, hojd(s) if y else -.15, 0))))
        A_, B_ = P[:4], P[4:]
        m.col.append(([A_, B_] + [[A_[j], A_[(j + 1) % 4], B_[(j + 1) % 4], B_[j]] for j in range(4)], mid(P), GM["concrete"]))
    m.build()


def kiosk():
    """Åttkantig torgkiosk i trä med plåtkupol. Gammalvit färg som gulnat, ingen reklam."""
    m = ny("Torgkiosk")
    n, v8 = 8, pi / 8
    VI, RU, PL = "ResVit", "ResRuta", "ResPlat"
    kantig(m, 0, 0, [(2.00, -.30), (2.00, .20), (1.97, .235), (1.90, .24)], n, "ResGranit", vrid=v8)
    kantig(m, 0, 0, [(1.90, .24), (1.90, .40), (1.885, .415)], n, VI, vrid=v8)                          # sockelbräda
    kantig(m, 0, 0, [(1.85, .40), (1.85, 1.02)], n, VI, vrid=v8)
    kantig(m, 0, 0, [(1.85, 1.02), (1.93, 1.035), (1.945, 1.05), (1.945, 1.085), (1.93, 1.095), (1.84, 1.10)], n, VI, vrid=v8)      # fönsterbänk
    kantig(m, 0, 0, [(1.80, 1.09), (1.80, 2.26)], n, RU, vrid=v8)
    kantig(m, 0, 0, [(1.86, 2.22), (1.86, 2.40), (1.93, 2.43), (1.95, 2.50), (2.06, 2.54)], n, VI, vrid=v8)
    for i in range(24):                                                    # konsoler under takfoten
        a = 2 * pi * i / 24 + pi / 24
        ap = 1.95 * cos(v8) / cos((a + v8) % (pi / 4) - v8)
        mo_ = Vector((ap * sin(a), 0, ap * cos(a)))
        d = Vector((sin(a), 0, cos(a)))
        m.beam(tuple(mo_ * .97 + Vector((0, 2.53, 0))), tuple(mo_ + d * .26 + Vector((0, 2.575, 0))), .05, .07, VI, L01, None)
    kantig(m, 0, 0, [(1.90, 2.535), (2.30, 2.585), (2.315, 2.60), (2.315, 2.665), (2.33, 2.675)], n, VI, vrid=v8)
    TAK = [(2.34, 2.675), (2.34, 2.695), (2.05, 2.80), (1.78, 2.93), (1.50, 3.10), (1.18, 3.27), (.80, 3.41), (.42, 3.50), (.16, 3.54)]
    kantig(m, 0, 0, TAK, n, PL, vrid=v8)
    for i in range(n):                                                     # falsar i nocken och mitt på varje fall
        for a, f in ((pi / 4 * i + v8, 1.), (pi / 4 * i, cos(v8))):
            W = [(r_ * f * sin(a), y + .012, r_ * f * cos(a)) for r_, y in TAK[1:]]
            ror(m, W, lambda t: .013, PL, L01, (6, 4, 3))
    svarv(m, [kurva([(.17, 3.52), (.15, 3.60), (.06, 3.66), (.05, 3.72), (.085, 3.79), (.06, 3.86), (.012, 3.90), (.008, 4.02), (.001, 4.06)], 3)], PL)
    for i in range(n):
        a = pi / 4 * i
        d, t = Vector((sin(a), 0, cos(a))), Vector((cos(a), 0, -sin(a)))
        ap, half = 1.85 * cos(v8), 1.85 * sin(v8)
        h = lambda u, y, w: tuple(d * (ap + w) + t * u + Vector((0, y, 0)))
        L_ = lambda u0, u1, y0, y1, w0, w1, mat=VI, lods=ALL: m.solid([[h(u0, y0, w0), h(u1, y0, w0), h(u1, y1, w0), h(u0, y1, w0)], [h(u0, y0, w1), h(u1, y0, w1), h(u1, y1, w1), h(u0, y1, w1)],
                                                                      [h(u0, y0, w0), h(u1, y0, w0), h(u1, y0, w1), h(u0, y0, w1)], [h(u0, y1, w0), h(u1, y1, w0), h(u1, y1, w1), h(u0, y1, w1)],
                                                                      [h(u0, y0, w0), h(u0, y1, w0), h(u0, y1, w1), h(u0, y0, w1)], [h(u1, y0, w0), h(u1, y1, w0), h(u1, y1, w1), h(u1, y0, w1)]], mat, lods, None)
        L_(-half + .005, -half + .085, .41, 2.24, -.06, .022), L_(half - .085, half - .005, .41, 2.24, -.06, .022)      # hörnstolpar
        if i == 4:                                                         # dörren baktill
            L_(-.46, .46, .25, 2.16, -.05, .030)
            for y0, y1 in ((.42, .98), (1.10, 1.98)):
                L_(-.33, .33, y0, y1, .028, .042, VI, L01), L_(-.27, .27, y0 + .06, y1 - .06, .041, .050, VI, L0)
            m.lathe([(.022, 0), (.022, .05), (.012, .055)], "TorgJarn", (10, 6, 4), "x", h(.37, 1.05, .055), L01)
            continue
        L_(-half + .13, half - .13, .50, .94, .0, .014, VI, L01), L_(-half + .20, half - .20, .56, .88, .013, .026, VI, L0)      # spegel
        if i in (0, 1, 7):                                                 # luckor mot torget: öppen disk och uppfälld lucka
            L_(-half + .06, half - .06, 1.095, 1.13, -.02, .30)
            for u in (-.42, .42):
                m.beam(h(u, .92, .03), h(u, 1.09, .26), .035, .035, VI, L01, None)
            L_(-half + .10, half - .10, 1.72, 1.75, -.05, .0, VI, L01)
        else:                                                              # spröjs
            for u in (-.23, .23):
                L_(u - .014, u + .014, 1.10, 2.24, -.046, -.015, VI, L01)
            L_(-half + .08, half - .08, 1.66, 1.69, -.042, -.019, VI, L01)
        L_(-half + .08, half - .08, 2.12, 2.24, -.05, .012)
    kantig_kol = [(1.95, -.30, .24), (1.88, .24, 2.45), (2.30, 2.45, 2.70)]
    for r_, y0, y1 in kantig_kol:
        P = [[(r_ * sin(pi / 4 * i + v8), y, r_ * cos(pi / 4 * i + v8)) for i in range(8)] for y in (y0, y1)]
        m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 8], P[1][(i + 1) % 8], P[1][i]] for i in range(8)], mid(P[0] + P[1]), GM["wood" if y1 > 1 else "concrete"]))
    cylkol(m, 2.2, .3, 2.70, 3.55, 8, "metal")
    m.build()


# ---------------------------------------------------------------- fontänen: låg avlång bassäng med tre huggna stenar
FL, FB, FK, FH, FY = 11.9, 3.4, .46, .46, .355                             # längd, bredd, kantens bredd och höjd, vattenytan
KALLOR = ((-3.7, .10, .40, .80), (.25, -.12, .47, 1.18), (4.0, .14, .37, .62))      # x, z, radie, höjd


def fontan():
    F.VARV = (40, 24, 12)
    m, rng = ny("Torgfontan"), random.Random(6)
    n = 7
    L_ = (FL) / n
    for s in (-1, 1):
        for i in range(n):
            block(m, -FL / 2 + L_ * (i + .5), s * (FB / 2 - FK / 2), L_ - .008, FK, -.35, FH + rng.uniform(-.003, .003), .022, "ResGranit", i + 9 * s, 0)
        for i in range(2):
            B_ = (FB - 2 * FK) / 2
            block(m, s * (FL / 2 - FK / 2), (i - .5) * B_, FK, B_ - .008, -.35, FH, .022, "ResGranit", 30 + i + s, 0)
        kollada(m, 0, s * (FB / 2 - FK / 2), FL, FK, -.35, FH), kollada(m, s * (FL / 2 - FK / 2), 0, FK, FB - 2 * FK, -.35, FH)
    x1, z1 = FL / 2 - FK - .009, FB / 2 - FK - .009                         # insidan: mörk och våt
    for l in ALL:
        for P, N_ in (([(-x1, .04, -z1), (x1, .04, -z1), (x1, .04, z1), (-x1, .04, z1)], (0, 1, 0)), ([(-x1, .04, -z1), (x1, .04, -z1), (x1, .40, -z1), (-x1, .40, -z1)], (0, 0, 1)), ([(-x1, .04, z1), (x1, .04, z1), (x1, .40, z1), (-x1, .40, z1)], (0, 0, -1)),
                      ([(-x1, .04, -z1), (-x1, .04, z1), (-x1, .40, z1), (-x1, .40, -z1)], (1, 0, 0)), ([(x1, .04, -z1), (x1, .04, z1), (x1, .40, z1), (x1, .40, -z1)], (-1, 0, 0))):
            k = max(range(3), key=lambda q: abs(N_[q]))
            m.face(P, [tuple(p[q] / TILE for q in range(3) if q != k) for p in P], N_, "ResGranitVat", (l,))
    kollada(m, 0, 0, FL - 2 * FK, FB - 2 * FK, -.35, .04)
    for q, (x, z, R_, h) in enumerate(KALLOR):
        svarv_vid(m, x, z, [sten_prof(R_, h)], "ResGranitRod", ALL, sten_form(q))
        P = [[(x + r_ * sin(2 * pi * i / 10), y, z + r_ * cos(2 * pi * i / 10)) for i in range(10)] for r_, y in ((R_ * 1.05, .04), (R_ * .85, h))]
        m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 10], P[1][(i + 1) % 10], P[1][i]] for i in range(10)], mid(P[0] + P[1]), GM["concrete"]))
    m.build()
    vatten_()


def sten_prof(R_, h, d=0.):
    return kurva([(R_ * 1.02 + d, .04), (R_ * 1.06 + d, h * .30), (R_ * 1.0 + d, h * .70), (R_ * .88 + d, h * .93), (R_ * .62, h + d), (R_ * .30, h - .012 + d), (.001, h - .02 + d)], 4)


def sten_form(q):
    return lambda a, r_, y, t: (r_ * (1 + .055 * sin(2 * a + q) + .035 * sin(3 * a + 2 * q + y * 2) + .018 * sin(7 * a + 5 * y + q) + .008 * sin(17 * a + 9 * y)), y)


def vatten_():
    m = ny("Torgfontan_Vatten")
    m.usage = ()
    x1, z1 = FL / 2 - FK, FB / 2 - FK
    for l in ALL:
        nx = (12, 6, 2)[l]
        for i in range(nx):
            a, c = -x1 + 2 * x1 * i / nx, -x1 + 2 * x1 * (i + 1) / nx
            P = [(a, FY, -z1), (c, FY, -z1), (c, FY, z1), (a, FY, z1)]
            m.face(P, [(p[0] / TILE, p[2] / TILE) for p in P], (0, 1, 0), "FontVatten", (l,))
    LAG = []
    for q, (x, z, R_, h) in enumerate(KALLOR):
        f = sten_form(q)
        P = [p for p in sten_prof(R_, h, .006) if p[1] > FY - .02]
        svarv_vid(m, x, z, [P], "FontFilm", ALL, lambda a, r_, y, t, f=f: (lambda k: (k[0] + .002 * sin(23 * a + 40 * y) * (r_ > R_ * .5), k[1] + .0025 * sin(r_ * 90 + 3 * sin(2 * a)) * (r_ < R_ * .7)))(f(a, r_, y, t)))
        svarv_vid(m, x, z, [kurva([(.17, h - .008), (.11, h + .006), (.075, h + .022), (.04, h + .034), (.001, h + .038)], 3)], "FontFilm", L01, lambda a, r_, y, t: (r_ * (1 + .12 * sin(3 * a + 30 * y)), y))
        rng = random.Random(q)
        for k in range(26):                                                # rännilar som följer stenen ned i bassängen
            a0 = 2 * pi * k / 26 + rng.uniform(-.12, .12)
            W = []
            for r_, y in [p for p in sten_prof(R_, h, .002)][::-1]:
                if r_ < R_ * .55 or y < FY - .05:
                    continue
                a = a0 + .05 * sin(y * 14 + k)
                rr, _ = f(a, r_, y, 0)
                W.append((x + rr * sin(a), y, z + rr * cos(a)))
            if len(W) > 3:
                ror(m, W, lambda t, k=k: (.0042 + .0022 * (k % 3)) * (1 + .5 * sin(21 * t + k * 2)), "FontStrale", ALL if k % 4 == 0 else L0 if k % 2 else L01, (5, 4, 3))
                LAG.append((W[-1][0], W[-1][2], k % 2))
    m.build()
    import json
    Path(mo.INFO).with_name("torgfontan_lage.json").write_text(json.dumps({"yta": FY, "rann": LAG, "kallor": KALLOR}), encoding="utf-8")


# ---------------------------------------------------------------- lykta, blomträd, papperskorg
LG = (0, 4.27, 0)                                                           # glasets mitt i lyktan


def lykta():
    """Rak stolplykta med kägla av glas under en flat hatt. Glaset är ett eget föremål som tänds och går sönder för sig."""
    F.VARV = (28, 16, 9)
    m = ny("Torglykta")
    J, K = "TorgJarn", "TorgJarnKant"
    svarv(m, [[(.135, -.60), (.135, .012)], kurva([(.135, .012), (.128, .022), (.095, .026)], 2)], J)      # fotplåt
    svarv(m, [kurva([(.095, .024), (.088, .05), (.084, .10), (.084, .60), (.080, .66), (.060, .70)], 3)], J)
    svarv(m, [rund_ring(.058, .690, .030, .014)], K)
    svarv(m, [[(.057, .72), (.046, 3.98)]], J)
    svarv(m, [rund_ring(.045, 3.96, .034, .018)], K)
    svarv(m, [kurva([(.045, 3.99), (.052, 4.02), (.075, 4.045), (.082, 4.062)], 3), [(.082, 4.062), (.03, 4.064)]], J)
    for k in range(3):                                                      # tre smala stag håller hatten
        a = 2 * pi * k / 3 + .5
        ror(m, [(r_ * sin(a), y, r_ * cos(a)) for r_, y in ((.078, 4.055), (.165, 4.27), (.248, 4.485))], lambda t: .0065, K, ALL if k == 0 else L01, (6, 4, 3))
    svarv(m, [[(.05, 4.482), (.272, 4.478)], kurva([(.272, 4.478), (.283, 4.486), (.278, 4.498)], 2), kurva([(.278, 4.498), (.20, 4.528), (.09, 4.552), (.001, 4.560)], 3)], J)
    ror(m, [(0, .30, .082), (0, .30, .0865)], lambda t: .010, K, L0, (8, 5, 3))      # låsskruv på luckan
    for y0, y1 in ((.16, .162), (.52, .522)):
        svarv(m, [[(.0848, y0), (.0848, y1)]], K, lods=L0)
    cylkol(m, .135, .12, -.60, .02, 8, "metal"), cylkol(m, .09, .085, .02, .70, 8, "metal"), cylkol(m, .06, .05, .70, 4.05, 8, "metal"), cylkol(m, .28, .10, 4.47, 4.56, 8, "metal")
    m.build()
    m = ny("Torglykta_Glas")
    svarv(m, [[(.070, -.205), (.236, .203)]], "TorgGlas")
    cylkol(m, .070, .236, -.205, .203, 8, "glass")
    m.build()


def blomtrad():
    """Svart stolpe med tre korgar i olika höjd, planterade med pelargon, tagetes och hängande grönt."""
    from vaxtbas import pelargon, tagetes, begonia, UPP, T_BLAD
    J, K = "TorgJarn", "TorgJarnKant"
    KOR = ((0, 0, 2.42, .36), (-.50, .06, 1.62, .31), (.47, -.08, 1.16, .31))
    m = ny("Blomtrad")
    F.VARV = (24, 14, 8)
    svarv(m, [[(.30, -.30), (.30, .03)], kurva([(.30, .03), (.29, .045), (.10, .06)], 2)], J)
    svarv(m, [kurva([(.10, .055), (.075, .09), (.058, .16), (.052, .30)], 3), [(.052, .30), (.040, 2.28)]], J)
    for y in (.30, 1.02, 1.48, 2.22):
        svarv(m, [rund_ring(.044 + .008 * (y < .5), y, .030, .012)], K)
    for x, z, y, R_ in KOR:
        svarv_vid(m, x, z, [kurva([(.02, y - .24), (R_ * .45, y - .225), (R_ * .80, y - .13), (R_ * .96, y)], 3)], "KorgVidja")
        svarv_vid(m, x, z, [[(R_ * .95, y - .012), (.001, y - .012)]], "RabattJord")
        svarv_vid(m, x, z, [rund_ring(R_ * .955, y - .012, .024, .012)], K)
        svarv_vid(m, x, z, [rund_ring(R_ * .79, y - .14, .018, .010)], K, L01)
        for k in range(12):
            a = 2 * pi * k / 12
            ror(m, [(x + r_ * sin(a), h, z + r_ * cos(a)) for r_, h in kurva([(.02, y - .248), (R_ * .46, y - .234), (R_ * .82, y - .135), (R_ * .985, y + .005)], 2)], lambda t: .0055, K, L01 if k % 2 == 0 else L0, (5, 4, 3))
        if x:
            s = 1 if x > 0 else -1
            ror(m, kurva([(s * .03, y - .56, 0), (x * .45, y - .50, z * .4), (x * .92, y - .40, z * .9), (x, y - .235, z)], 5), lambda t: .020 - .005 * t, J, ALL, (8, 6, 4))
        P = [[(x + r_ * sin(2 * pi * i / 8), h, z + r_ * cos(2 * pi * i / 8)) for i in range(8)] for r_, h in ((R_ * .35, y - .24), (R_, y + .02))]
        m.col.append(([P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 8], P[1][(i + 1) % 8], P[1][i]] for i in range(8)], mid(P[0] + P[1]), GM["metal"]))
    cylkol(m, .30, .28, -.30, .05, 10, "metal"), cylkol(m, .055, .04, .05, 2.25, 8, "metal")
    m.build()
    m, rng = ny("Blomtrad_Blom"), random.Random(5)
    m.usage = ()
    for q, (x, z, y, R_) in enumerate(KOR):
        n = 12 if q == 0 else 9
        for j in range(n):
            a, r_ = j * 2.39996, R_ * .86 * math.sqrt((j + .4) / n)
            p = (x + r_ * sin(a), y - .03, z + r_ * cos(a))
            (pelargon(m, p, rng.uniform(.95, 1.15), rng, ("rosa", "rod", "rosa")[q], blad=10, klot=2) if j % 3 != 2 else tagetes(m, p, 1.1, rng))
        for j in range(26 if q == 0 else 20):                               # hängande grönt runt kanten
            a = 2 * pi * j / (26 if q == 0 else 20) + rng.uniform(-.1, .1)
            d = Vector((sin(a), 0, cos(a)))
            f = Vector((x, y + .01, z)) + d * R_ * .93
            for i in range(rng.choice((2, 3, 4))):
                kort(m, f + d * (.03 + .012 * i) - UPP * (.075 * i), d * (.55 if i == 0 else .15) - UPP * (.35 if i == 0 else 1), d + UPP * .3, rng.uniform(.11, .16), rng.choice(T_BLAD), (.2 + .15 * i, .5 + .15 * i), ALL if i == 0 else L01 if i < 3 else L0, None, .2, 1, 0, .4)
    m.build()


def papperskorg():
    """Rund papperskorg av målad plåt med ribbor, välvt lock och två inkast."""
    F.VARV = (28, 16, 9)
    m = ny("Papperskorg")
    G_, K = "VagGron", "TorgJarnKant"
    svarv(m, [[(.10, -.20), (.10, .06)]], "TorgJarn")
    svarv(m, [kurva([(.10, .055), (.17, .06), (.198, .075), (.200, .10)], 3), [(.200, .10), (.205, .70)]], G_)
    svarv(m, [rund_ring(.200, .085, .026, .010)], K), svarv(m, [rund_ring(.204, .690, .030, .013)], K)
    for k in range(20):
        a = 2 * pi * k / 20
        ror(m, [(r_ * sin(a), y, r_ * cos(a)) for r_, y in ((.2045, .115), (.2095, .688))], lambda t: .0065, G_, L0 if k % 2 else L01, (5, 3, 3))
    svarv(m, [[(.185, .70), (.185, .86)]], "ResRuta")                       # mörkt innanför inkasten
    for l in ALL:                                                           # manteln med två öppningar, fram och bak
        n = (32, 20, 12)[l]
        for s in (0, 1):
            A_ = [pi * s + pi / 2 - .62 + 1.24 * i / (n // 4) for i in range(n // 4 + 1)]
            yta(m, [[(.205 * sin(a), y, .205 * cos(a)) for a in A_] for y in (.715, .865)], G_, l, -1, sluten=False)
    svarv(m, [rund_ring(.203, .858, .026, .012)], K)
    svarv(m, [kurva([(.212, .880), (.200, .925), (.150, .968), (.075, .990), (.001, .996)], 4)], G_)
    svarv(m, [kurva([(.018, .99), (.020, 1.008), (.012, 1.018), (.001, 1.020)], 2)], K, lods=L01)
    cylkol(m, .10, .10, -.20, .06, 8, "metal"), cylkol(m, .20, .215, .06, .88, 10, "metal"), cylkol(m, .21, .07, .88, 1.0, 10, "metal")
    m.build()


# ---------------------------------------------------------------- stenläggningen: ett plant golv, 128 x 52 m, 10 cm högt med kantsten
class Golv(V):
    def mesh(s, name, faces, mats):
        ob = super().mesh(name, faces, mats)
        me = ob.data
        if me.uv_layers:                                                    # UV set 2: hela torget en gång, för fläckarna i SO_Miljo_ResTorg_MCR
            u2 = me.uv_layers.new(name="UVMap2")
            for q in me.loops:
                c = me.vertices[q.vertex_index].co
                u2.data[q.index].uv = (min(1, max(0, (c.x + 26) / 52)), min(1, max(0, (c.y + 64) / 128)))
            me.uv_layers.active_index = 0
        return ob


def golv():
    import residens as R
    X, Z, ZS, H = R.BRED / 2, R.LANG / 2, -R.MITT, .10
    m = Golv("Residens_Golv")
    m.usage = M.usage
    RY, RI, RM = 8.3, 7.95, 4.4
    N_ = 96
    ring = lambda r_, y=H: [(r_ * sin(2 * pi * i / N_), y, ZS + r_ * cos(2 * pi * i / N_)) for i in range(N_)]

    def plan(P, mat, vrid=0):
        c, s = cos(vrid), sin(vrid)
        m.face(P, [((p[0] * c + p[2] * s) / 2.8, (-p[0] * s + p[2] * c) / 2.8) for p in P], (0, 1, 0), mat, ALL)

    def rut(x0, z0, x1, z1, mat):
        plan([(x0, H, z0), (x1, H, z0), (x1, H, z1), (x0, H, z1)], mat)
    B1, M1 = 1.35, 1.0                                                      # mittbandets halva bredd med och utan mörk kant
    TV = (-12.0, 12.0)
    zr = [-Z, ZS - 9.0, ZS + 9.0, TV[0] - 1.1, TV[0] - .75, TV[0] + .75, TV[0] + 1.1, TV[1] - 1.1, TV[1] - .75, TV[1] + .75, TV[1] + 1.1, 26.0, 40.5, Z]
    xr = [-X, -9.0, -B1, -M1, M1, B1, 9.0, X]
    for z0, z1 in zip(zr, zr[1:]):
        tv = next((("ResRod" if abs((z0 + z1) / 2 - t) < .7 else "ResMork") for t in TV if t - 1.1 <= (z0 + z1) / 2 <= t + 1.1), None)
        for x0, x1 in zip(xr, xr[1:]):
            mx = (x0 + x1) / 2
            if abs(z0 - (ZS - 9.0)) < 1e-6 and abs(mx) < 9:
                continue                                                    # fältet runt statyn, nedan
            band = abs(mx) < B1 and not (26.0 <= (z0 + z1) / 2 <= 40.5)
            mat = "ResRod" if band and abs(mx) < M1 else tv if tv and not band else "ResMork" if band else "ResBage"
            for a in range(max(1, round((z1 - z0) / 16))):                  # långa fält delas så att ljuset räknas rätt
                k = max(1, round((z1 - z0) / 16))
                rut(x0, z0 + (z1 - z0) * a / k, x1, z0 + (z1 - z0) * (a + 1) / k, mat)
    for l in ALL:
        for (ra, rb, mat) in ((RI, RY, "ResMork"), (RM, RI, "ResBage"), (RM - .35, RM, "ResMork"), (0, RM - .35, "ResRod")):
            A_, B_ = ring(ra), ring(rb)
            for i in range(N_):
                j = (i + 1) % N_
                P = [A_[i], B_[i], B_[j], A_[j]] if ra else [(0, H, ZS), B_[i], B_[j]]
                plan(P, mat) if l == 0 else None
        break
    # mellan ringen och rutan runt den: bågar, och mittbandet som går in till ringen
    kant = []
    for i in range(N_):
        a = 2 * pi * i / N_
        q = 9.0 / max(abs(sin(a)), abs(cos(a)))
        kant.append((q * sin(a), H, ZS + q * cos(a)))
    Y_ = ring(RY)
    for i in range(N_):
        j = (i + 1) % N_
        a = 2 * pi * (i + .5) / N_
        mx = 8.6 * sin(a)
        plan([Y_[i], kant[i], kant[j], Y_[j]], "ResRod" if abs(mx) < M1 else "ResMork" if abs(mx) < B1 else "ResBage")
    # kantsten: 30 cm bred granit i 1,6 m långa bitar, bara fogen mot nästa syns
    for sida, L_, O_ in ((0, R.LANG, X), (1, R.LANG, X), (2, R.BRED + .6, Z), (3, R.BRED + .6, Z)):
        n = round(L_ / 16)
        for i in range(n):
            a, c = -L_ / 2 + L_ * i / n, -L_ / 2 + L_ * (i + 1) / n
            s = 1 if sida % 2 else -1
            pr = [(0, H), (0, H + .006), (.27, H + .006), (.30, H - .02), (.32, -.60)]
            for (o0, y0), (o1, y1) in zip(pr, pr[1:]):
                P = [(s * (O_ + o), y, t) if sida < 2 else (t, y, s * (O_ + o)) for o, y, t in ((o0, y0, a), (o1, y1, a), (o1, y1, c), (o0, y0, c))]
                L2_ = math.hypot(o1 - o0, y1 - y0)
                no = ((y0 - y1) / L2_ * s, (o1 - o0) / L2_, 0) if sida < 2 else (0, (o1 - o0) / L2_, (y0 - y1) / L2_ * s)
                if no[1] == 0 and o0 == o1 == 0:
                    no = tuple(-q for q in ((s, 0, 0) if sida < 2 else (0, 0, s)))
                m.face(P, [(t / TILE, (o + y) / TILE) for o, y, t in ((o0, y0, a), (o1, y1, a), (o1, y1, c), (o0, y0, c))], no, "ResGranit", ALL)
    for i in range(8):                                                     # kollision: åtta flata lådor
        kollada(m, 0, -Z + 16 * (i + .5), 2 * X + (.6), 16, -.60, H)
    m.build()


def stralkastare():
    """Liten markstrålkastare vid statyns trappsteg: rund kåpa på en låg fot, vinklad 42 grader uppåt mot +Z. Glaset är en egen del med ljuset (som torglyktan)."""
    K, J = "TorgJarnKant", "TorgJarn"
    V, Y0 = math.radians(42), .115
    ax = (0, sin(V), cos(V))
    p = lambda t: (0, Y0 + ax[1] * t, ax[2] * t)
    vin = (0, cos(V), -sin(V))                                              # tvärs mot axeln, uppåt

    def sned(m, prof, mat):
        """Svarvad form runt den lutande axeln: prof = (läge längs axeln, radie), utsidan till vänster om riktningen framåt."""
        for l, N in enumerate((20, 12, 8)):
            ring = lambda t, r: [tuple(p(t)[k] + r * (cos(a) * (1, 0, 0)[k] + sin(a) * vin[k]) for k in range(3)) for a in (2 * pi * i / N for i in range(N))]
            for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
                A_, B_, L_ = ring(t0, r0), ring(t1, r1), math.hypot(t1 - t0, r1 - r0)
                for i in range(N):
                    j, a = (i + 1) % N, 2 * pi * (i + .5) / N
                    no = tuple((t1 - t0) / L_ * (cos(a) * (1, 0, 0)[k] + sin(a) * vin[k]) - (r1 - r0) / L_ * ax[k] for k in range(3))
                    P = [A_[i], B_[i], B_[j], A_[j]] if r0 > 0 and r1 > 0 else [A_[i], B_[i], B_[j]] if r1 > 0 else [A_[i], B_[i], A_[j]]
                    u = lambda q: (sum(q[k] * (1, 0, 0)[k] for k in range(3)) / TILE, sum(q[k] * vin[k] for k in range(3)) / TILE)
                    m.face(P, [u(q) for q in P], no, mat, (l,))

    m = ny("Stralkastare")
    F.VARV = (20, 12, 8)
    svarv(m, [[(.075, -.12), (.075, .012)], [(.075, .012), (.066, .020)], [(.066, .020), (.001, .021)]], J)
    for s in (-1, 1):                                                       # bygeln
        ror(m, [(s * .030, .015, 0), (s * .072, .045, 0), (s * .072, Y0 + .012, 0)], lambda t: .007, K, L01, (6, 4, 3))
    sned(m, [(-.088, 0), (-.088, .026), (-.080, .036), (-.052, .050), (.062, .060)], K)
    sned(m, [(.062, .060), (.062, .067), (.094, .067), (.097, .064), (.097, .058), (.090, .057)], J)      # ringen runt glaset
    cylkol(m, .09, .09, -.12, .19, 8, "metal")
    m.build()
    m = ny("Stralkastare_Glas")
    sned(m, [(.090, .058), (.0925, .030), (.0935, 0)], "TorgGlas")
    a = p(.092)
    kollada(m, 0, a[2], .08, .03, a[1] - .04, a[1] + .04, "glass")
    m.build()


DELAR = {"stralk": stralkastare, "lind": lambda: [lind(i) for i in (1, 2, 3)], "steg": steg, "stenbank": stenbank, "vagbank": vagbank, "kiosk": kiosk, "fontan": fontan, "lykta": lykta, "blomtrad": blomtrad, "korg": papperskorg, "golv": golv}
if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in DELAR.items():
        if not VAL or n in VAL:
            f()
    mo.spara()
