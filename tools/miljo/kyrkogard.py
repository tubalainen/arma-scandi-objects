r"""Kyrkogården i etapp 2: gravstenar, bogårdsmur med grind, minneslund, järnkors med gravstaket och vattenpost med kannor.

    blender.exe -b --factory-startup --python tools\miljo\kyrkogard.py -- <fbx-mapp> <mats.json> <ut_kyrkogard.json> [namn...]
Origo i marknivå, framsidan mot +Z. Alla namn på stenarna är påhittade."""
import math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, mo  # noqa: E402
from torget import kula, svarv_vid, kantig, lada, rund_ring  # noqa: E402
from vaxter import knol  # noqa: E402
from vaxtbas import V, L1, L2, L12, begonia, pelargon, ljung, pense, tagetes, gras  # noqa: E402
from grav_tex import RUTA, uv  # noqa: E402
from stadspark import lodrat, kluven  # noqa: E402
JARN, STEN, STENM = "TorgJarn", "DammSten", "DammStenMork"


def ny(namn):
    m = V(namn)
    m.usage = M.usage
    return m


# ---------------------------------------------------------------- gravstenar
def hall(m, form, t, ruta, z=0., y0=0., fas=.010, lut=0., lods=ALL, mat="Grav"):
    """Stående skiva: form(l) = kontur (x, y) motsols framifrån för LOD l. Framsidan bär rutans text, resten är ren sten."""
    a, b, c, d = RUTA[ruta]
    B_, H_ = (c - a) / 1000, (d - b) / 1000
    ren = {"minne": "natur", "platta": "svart"}.get(ruta, ruta) + "_ren"
    vik = lambda s: abs((s / .5) % 2 - 1)
    L = lambda x, y, zz: (-x, y0 + y * cos(lut) - zz * sin(lut), z + zz * cos(lut) + y * sin(lut))     # +X ligger till vänster framifrån
    R = lambda x, y, zz: (-x, y * cos(lut) - zz * sin(lut), zz * cos(lut) + y * sin(lut))
    B_, H_ = max(B_, 2 * max(abs(p[0]) for p in form(0))), max(H_, max(p[1] for p in form(0)))
    for l in lods:
        P = form(l)
        n = len(P)
        cx, cy = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n
        def inn(i):
            (xa, ya), (x, y), (xb, yb) = P[i - 1], P[i], P[(i + 1) % n]
            e = Vector((yb - ya, -(xb - xa))).normalized()
            return x - e.x * fas, y - e.y * fas
        I = [inn(i) for i in range(n)] if l < 2 else P
        ft = lambda x, y: uv(ruta, min(1, max(0, x / B_ + .5)), min(1, max(0, y / H_)))
        m.face([L(x, y, t / 2) for x, y in I], [ft(x, y) for x, y in I], R(0, 0, 1), mat, (l,))
        m.face([L(x, y, -t / 2) for x, y in I], [uv(ren, min(1, max(0, .5 + x / 1.25)), min(1, max(0, y / 1.25))) for x, y in I], R(0, 0, -1), mat, (l,))
        s = 0.
        for i in range(n):
            j = (i + 1) % n
            dl = math.dist(P[i], P[j])
            nn = Vector((P[j][1] - P[i][1], -(P[j][0] - P[i][0]))).normalized()
            k = max(1, math.ceil(dl / .24))
            for q in range(k):
                u0, u1 = q / k, (q + 1) / k
                pa, pb = [(P[i][0] + (P[j][0] - P[i][0]) * u, P[i][1] + (P[j][1] - P[i][1]) * u) for u in (u0, u1)]
                w0 = vik(s + dl * u0)
                w1 = min(1, max(0, w0 + (dl / k / .5) * (1 if w0 < .5 else -1)))
                m.face([L(*pa, -t / 2 + (fas if l < 2 else 0)), L(*pb, -t / 2 + (fas if l < 2 else 0)), L(*pb, t / 2 - (fas if l < 2 else 0)), L(*pa, t / 2 - (fas if l < 2 else 0))], [uv(ren, *c_) for c_ in ((0, w0), (0, w1), (min(1, t / .5), w1), (min(1, t / .5), w0))], R(nn.x, nn.y, 0), mat, (l,))
            if l < 2:                                                       # fasad kant
                for sg in (1, -1):
                    Q = [L(*P[i], sg * (t / 2 - fas)), L(*P[j], sg * (t / 2 - fas)), L(*I[j], sg * t / 2), L(*I[i], sg * t / 2)]
                    m.face(Q, [ft(*p) if sg > 0 else uv(ren, .5, .5) for p in (P[i], P[j], I[j], I[i])], tuple(Vector(R(nn.x, nn.y, sg)).normalized()), mat, (l,))
            s += dl
    P = form(2)
    Q = [[L(x, y, zz) for x, y in P] for zz in (-t / 2, t / 2)]
    n = len(P)
    m.col.append(([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % n], Q[1][(i + 1) % n], Q[1][i]] for i in range(n)], mid(Q[0] + Q[1]), GM["concrete"]))


def bage(b, h, pil, n=(14, 8, 4)):
    """Rak sten med välvd överkant: pil = bågens höjd."""
    def f(l):
        k = n[l]
        r = (b * b / 4 + pil * pil) / (2 * pil)
        v = math.asin(min(1, b / 2 / r))
        return [(-b / 2, 0), (b / 2, 0)] + [(r * sin(v - 2 * v * i / k), h - r + r * cos(v - 2 * v * i / k)) for i in range(k + 1)]
    return f


def gotisk(b, h, topp):
    """Skuldror och spetsig topp."""
    def f(l):
        k = (6, 4, 2)[l]
        hog = [(b / 2 * (1 - (i / k)) , h - topp + topp * sin(pi / 2 * (i / k)) ** 1.25) for i in range(k + 1)]
        return [(-b / 2, 0), (b / 2, 0)] + hog + [(-x, y) for x, y in hog[-2::-1]]
    return f


def rast(b, h, fro):
    """Naturlig kontur."""
    rng = random.Random(fro)
    v = [rng.uniform(0, 6) for _ in range(4)]

    def f(l):
        n = (22, 14, 8)[l]
        ut = []
        for i in range(n + 1):
            a = -.12 + (pi + .24) * i / n
            g = 1 + .055 * sin(2 * a + v[0]) + .035 * sin(3 * a + v[1]) + .022 * sin(5 * a + v[2])
            x, y = b / 2 * g * math.copysign(abs(cos(a)) ** .62, cos(a)), h * (.10 + .90 * max(0, sin(a)) ** .60 * (g if .3 < a < 2.8 else 1) / 1.06)
            ut.append((x, y))
        return [(-b * .46, 0), (b * .46, 0)] + ut
    return f


def sockel(m, b, h, d, mat=STEN, z=0., djup=-.75):
    m.box(-b / 2, b / 2, djup, h - .02, z - d / 2, z + d / 2, mat, col="concrete")
    kantig_ram(m, b, h, d, mat, z)


def kantig_ram(m, b, h, d, mat, z):
    """Fasad överkant på sockeln."""
    A = [(sx * b / 2, h - .02, z + sz * d / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    C = [(sx * (b / 2 - .02), h, z + sz * (d / 2 - .02)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    m.solid([A, C] + [[A[i], A[(i + 1) % 4], C[(i + 1) % 4], C[i]] for i in range(4)], mat, ALL, None)


def rabatt(m, b, z0, z1, rng, plant, mat=STEN, n=(4, 2)):
    """Stenram med jord och blommor framför stenen."""
    k = .075
    for x0, x1, a, c in ((-b / 2, -b / 2 + k, z0, z1), (b / 2 - k, b / 2, z0, z1), (-b / 2 + k + .003, b / 2 - k - .003, z1 - k, z1)):
        m.box(x0, x1, -.45, .085, a, c, mat, col="concrete")
    y = .055
    G = [[(x, y + .022 * sin(pi * i / 6) * sin(pi * min(1, j / 4 + .15)) + rng.uniform(-.004, .004), z) for i, x in enumerate(-b / 2 + k + (b - 2 * k) * q / 6 for q in range(7))] for j, z in enumerate(z0 + (z1 - k - z0) * q / 4 for q in range(5))]
    for j in range(4):
        for i in range(6):
            for q in ((0, 1, 2), (0, 2, 3)):
                P = [(G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i])[t] for t in q]
                m.face(P, [(p[0] / TILE, p[2] / TILE) for p in P], (0, 1, 0), "RabattJord", L01)
    P = [G[0][0], G[0][-1], G[-1][-1], G[-1][0]]
    m.face([(p[0], y + .012, p[2]) for p in P], [(p[0] / TILE, p[2] / TILE) for p in P], (0, 1, 0), "RabattJord", L2)
    for j in range(n[1]):
        for i in range(n[0]):
            x = (-.5 + (i + .5) / n[0]) * (b - 2 * k - .08) + rng.uniform(-.02, .02)
            z = z0 + .06 + (j + .5) / n[1] * (z1 - z0 - k - .10) + rng.uniform(-.02, .02)
            plant(m, (x, y + .012, z), rng.uniform(.85, 1.05), rng, i + j)


beg = lambda f: lambda m, p, s, rng, i: begonia(m, p, s, rng, f)
pel = lambda m, p, s, rng, i: pelargon(m, p, s * .9, rng, "rosa")
lju = lambda m, p, s, rng, i: ljung(m, p, s, rng)
pen = lambda m, p, s, rng, i: pense(m, p, s, rng, ("pense_bla", "pense_gul", "pense_vit")[i % 3])


def luta(m, n0, c0, grad):
    """Stenen har satt sig: vrid allt från yta n0 och kropp c0 några grader i sidled kring marken."""
    a = math.radians(grad)
    v = lambda p: (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2])
    for i in range(n0, len(m.f)):
        P, u, n, *rest = m.f[i]
        if len(rest) > 2 and rest[2]:
            rest[2] = [v(q) for q in rest[2]]
        m.f[i] = ([v(p) for p in P], u, v(n), *rest)
    for i in range(c0, len(m.col)):
        P, c, g = m.col[i]
        m.col[i] = ([[v(p) for p in f] for f in P], v(c), g)


def tuvor(m, rng, L):
    """Gräs som inte klippts intill stenen: (x, z, höjd)."""
    for x, z, s in L:
        gras(m, (x + rng.uniform(-.02, .02), 0, z), s, rng, ax=rng.random() < .3)


def gravstenar():
    m, rng = ny("Gravsten_01"), random.Random(1)                            # hög svart sten på huggen sockel
    sockel(m, .84, .30, .42, "GravSockel")
    sockel(m, .74, .40, .32, "GravSockel", djup=.29)
    hall(m, gotisk(.62, 1.16, .16), .15, "svart", y0=.40)
    tuvor(m, rng, ((-.46, -.10, .14), (.47, .4, .10), (.2, -.26, .18)))
    rabatt(m, .84, .215, .95, rng, beg("rod"))
    m.build()
    m, rng = ny("Gravsten_02"), random.Random(2)                            # bred familjegrav
    sockel(m, 1.16, .16, .34, "GravSockel")
    hall(m, bage(.98, .84, .12), .16, "gra", y0=.16)
    luta(m, 0, 0, 1.1)
    tuvor(m, rng, ((-.62, -.05, .16), (-.60, .5, .11), (.61, .10, .13), (.35, -.22, .20), (-.2, -.23, .15)))
    rabatt(m, 1.16, .175, .85, rng, pel, n=(4, 1))
    m.build()
    m, rng = ny("Gravsten_03"), random.Random(3)                            # låg röd sten
    sockel(m, 1.10, .09, .30, "GravSockel")
    hall(m, bage(.96, .74, .05), .14, "rod", y0=.09)
    tuvor(m, rng, ((-.57, .02, .10), (.30, -.20, .14), (-.35, -.19, .11)))
    rabatt(m, .90, .155, .66, rng, pen, n=(5, 2))
    m.build()
    m = ny("Gravsten_04")                                                   # gammal kalksten, lutar lite och står direkt i marken
    hall(m, bage(.66, 1.12, .20), .10, "kalk", lut=-.045)
    m.box(-.33, .33, -.60, .004, -.052, .050, "DammSten", col="concrete")
    luta(m, 0, 0, -3.2)
    rng = random.Random(4)
    tuvor(m, rng, ((-.30, .07, .20), (-.05, .08, .13), (.24, .075, .24), (.37, .0, .17), (-.36, -.02, .15), (.1, -.10, .25)))
    m.build()
    m, rng = ny("Gravsten_05"), random.Random(5)                            # naturform
    sockel(m, .86, .08, .36, "GravSockel")
    hall(m, rast(.80, .82, 12), .17, "natur", y0=.06, fas=.022)
    luta(m, 0, 0, 1.9)
    tuvor(m, rng, ((-.46, .05, .20), (.47, -.08, .16), (.42, .45, .12), (-.1, -.22, .22)))
    rabatt(m, .80, .185, .62, rng, lju, n=(4, 1))
    m.build()
    m = ny("Gravsten_06")                                                   # liten sten i gräset, lutar mot den som läser
    F_ = lambda l: [(-.36, 0), (.36, 0), (.36, .52), (-.36, .52)]
    n0, c0 = len(m.f), len(m.col)
    hall(m, F_, .11, "platta", fas=.012)
    v = Vector((1, 0, 0))
    a = -pi / 2 + .20                                                       # lägg ned den
    def vr(p):
        y, z = p[1] - .26, p[2]
        return (p[0], .085 + y * cos(a) - z * sin(a), y * sin(a) + z * cos(a))
    for i in range(n0, len(m.f)):
        P, u, n, *rest = m.f[i]
        m.f[i] = ([vr(p) for p in P], u, (n[0], n[1] * cos(a) - n[2] * sin(a), n[1] * sin(a) + n[2] * cos(a)), *rest)
    for i in range(c0, len(m.col)):
        P, c, g = m.col[i]
        m.col[i] = ([[vr(p) for p in f] for f in P], vr(c), g)
    m.box(-.33, .33, -.5, .02, -.23, .23, "GravSockel", col="concrete")
    tuvor(m, random.Random(6), ((-.38, .1, .12), (.39, -.1, .14), (.1, .29, .09), (-.2, -.29, .13)))
    m.build()


# ---------------------------------------------------------------- bogårdsmuren
MH, MB = 1.08, .34                                                          # höjd till krönet, halva tjockleken


def mur(m, p0, p1, rng, ande=(True, True)):
    """Kallmur av kluven gråsten mellan två punkter (x, z): ojämna skift på båda sidor, stora stenar nere, småsten i hålen, krönstenar av olika storlek."""
    a, b = Vector((p0[0], 0, p0[1])), Vector((p1[0], 0, p1[1]))
    d, L = (b - a).normalized(), (b - a).length
    s = Vector((-d.z, 0, d.x))
    vr = math.atan2(-d.z, d.x)
    ton = lambda: rng.choice((STEN, STEN, STENM, "MurRod", "MurLjus"))

    def sten(t, o, y, bx, by, bz, lods, **k):
        mat, c = ton(), tuple(a + d * t + s * o + Vector((0, y, 0)))
        kluven(m, c, (bx, by, bz), rng, mat, tuple(l for l in lods if l < 2), vrid=vr + rng.uniform(-.06, .06), **k)
        if 2 in lods:
            kluven(m, c, (bx * 1.06, by * 1.10, bz * 1.05), rng, mat, L2, vrid=vr, **k)
    hor = [[tuple(a + d * t + s * o + Vector((0, y, 0))) for t, o in ((.05, -MB + .09), (L - .05, -MB + .09), (L - .05, MB - .09), (.05, MB - .09))] for y in (-1.0, MH - .08)]
    m.solid([hor[0], hor[1]] + [[hor[0][i], hor[0][(i + 1) % 4], hor[1][(i + 1) % 4], hor[1][i]] for i in range(4)], "RabattJord", ALL, None)
    Q = [[tuple(a + d * t + s * o + Vector((0, y, 0))) for t, o in ((0, -MB), (L, -MB), (L, MB), (0, MB))] for y in (-1.0, MH + .10)]
    m.col.append(([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 4], Q[1][(i + 1) % 4], Q[1][i]] for i in range(4)], mid(Q[0] + Q[1]), GM["concrete"]))
    SK = [(-.45, .02), (.02, .42), (.42, .74), (.74, MH - .02)]              # skiftens ungefärliga gränser; varje sten avviker
    for sg in (-1, 1):
        fas = [rng.uniform(0, 6) for _ in SK] + [0]
        grans = lambda k, t: (SK[k][0] if k < len(SK) else MH - .02) + (.055 * sin(t * 2.3 + fas[k]) + .03 * sin(t * 5.1 + 2 * fas[k])) * (0 < k < len(SK))
        for k in range(len(SK)):
            t = -.02
            while t < L - .02:
                w = rng.uniform(*((.45, .85), (.36, .80), (.26, .66), (.22, .56))[k])
                w = L + .02 - t if L + .02 - t - w < .22 else w
                tm = t + w / 2
                y0, y1 = grans(k, tm), grans(k + 1, tm)
                y0, y1 = max(y0, SK[k][0] - .06), y1
                o = sg * (MB - .165 - .02 * max(0, y0) + rng.uniform(-.012, .012))
                ld = ALL if y1 > .05 else L0
                if k and rng.random() < .26 and y1 - y0 > .26:                # två mindre stenar ovanpå varandra
                    ym = y0 + (y1 - y0) * rng.uniform(.38, .62)
                    sten(tm, o, (y0 + ym) / 2, w * .53, (ym - y0) * .55, .165, ld), sten(tm, o, (ym + y1) / 2, w * .53, (y1 - ym) * .55, .165, ld)
                else:
                    sten(tm, o, (y0 + y1) / 2, w * .53, (y1 - y0) * .55, .175, ld)
                if k and rng.random() < .55:                                # skolsten i hålet mellan fyra stenar
                    sten(t + rng.uniform(-.02, .02), sg * (MB - .085), y0 + rng.uniform(-.02, .02), rng.uniform(.045, .085), rng.uniform(.028, .05), .06, L01, varv=((8, 5), (6, 4), (4, 3)))
                t += w
        for k in range(1, len(SK)):                                         # småsten och grus i fogarna, så att jorden bryts upp
            t = rng.uniform(.02, .10)
            while t < L - .02:
                bx = rng.uniform(.018, .050)
                kluven(m, tuple(a + d * t + s * sg * (MB - .085 + rng.uniform(-.015, .015)) + Vector((0, grans(k, t) + rng.uniform(-.045, .045), 0))), (bx, bx * rng.uniform(.5, .9), .045), rng, ton(), L01, varv=((6, 4), (4, 3), (4, 3)), vrid=vr)
                t += rng.uniform(.07, .20)
        y0 = .0
    for e, t in zip(ande, (.10, L - .10)):
        if e:
            y = -.4
            while y < MH - .06:
                h = rng.uniform(.24, .42)
                h = MH - .03 - y if MH - .03 - y - h < .16 else h
                sten(t, rng.uniform(-.03, .03), y + h / 2, .14, h * .52, MB * .60, ALL if y + h > .05 else L0)
                y += h
    t = -.02
    while t < L - .02:                                                      # krönet: flata stenar, olika tjocka
        w = rng.uniform(.30, .80)
        w = L + .02 - t if L + .02 - t - w < .28 else w
        h = rng.uniform(.065, .105)
        sten(t + w / 2, rng.uniform(-.025, .025), MH - .03 + h, w * .505, h, MB * rng.uniform(.98, 1.10), ALL, lut=.07)
        t += w
    for sg in (-1, 1):                                                      # gräs vid foten och i några fogar
        t = rng.uniform(.05, .4)
        while t < L:
            gras(m, tuple(a + d * t + s * sg * (MB + rng.uniform(.0, .05))), rng.uniform(.13, .30), rng, ax=rng.random() < .35)
            t += rng.uniform(.16, .62)
        for _ in range(int(L * 4)):
            gras(m, tuple(a + d * rng.uniform(.1, L - .1) + s * sg * (MB - .06) + Vector((0, rng.choice(SK)[1] + .02, 0))), rng.uniform(.07, .14), rng)


def murar():
    m = ny("Kyrkogardsmur_Rak")
    mur(m, (-1.5, 0), (1.5, 0), random.Random(3))
    m.build()
    m = ny("Kyrkogardsmur_Horn")
    rng = random.Random(8)
    mur(m, (-1.5, 0), (MB, 0), rng, (True, True)), mur(m, (0, MB - .06), (0, 1.5), rng, (False, True))
    m.build()


def staket_topp(m, x, y, z, s=1., lods=L01):
    """Liten smidd liljeknopp."""
    kantig(m, x, z, [(.006 * s, y), (.017 * s, y + .022 * s), (.009 * s, y + .040 * s), (.013 * s, y + .055 * s), (.0008, y + .115 * s)], 6 if s >= 1 else 4, JARN, lods, vrid=pi / 4)


def snirkel(m, c, r, start, varv, sx=1, rad=.006, lods=L0, ax="xy"):
    P = []
    for i in range(15):
        t = i / 14
        a, q = start + varv * 2 * pi * t, r * (1 - .74 * t)
        P.append((c[0] + sx * q * cos(a), c[1] + q * sin(a), c[2]))
    ror(m, P, lambda t: rad, JARN, lods, (5, 4, 3))


OPP = 1.30                                                                  # halva öppningen mellan grindstolparna


def grind():
    F.VARV = (12, 8, 5)
    m = M("Kyrkogrind")                                                     # två huggna granitstolpar
    for sx in (-1, 1):
        x = sx * (OPP + .27)
        kantig(m, x, 0, [(.42, -1.1), (.42, .16), (.395, .18)], 4, "GravSockel", vrid=pi / 4)
        kantig(m, x, 0, [(.372, .18), (.372, 1.72), (.36, 1.735)], 4, "GravSockel", vrid=pi / 4)
        kantig(m, x, 0, [(.36, 1.735), (.43, 1.77), (.43, 1.87), (.415, 1.885), (.001, 2.09)], 4, "GravSockel", vrid=pi / 4)
        for y in (.34, 1.30):                                               # gångjärnshakar
            m.box(*sorted((sx * (OPP + .01), sx * (OPP - .045))), y - .02, y + .02, -.02, .02, JARN, L01, None)
            kula(m, sx * (OPP - .04), y + .03, 0, .017, JARN, L0)
        lada(m, x - .27, x + .27, -1.1, 1.95, -.27, .27, "concrete")
    m.build()
    m = M("Kyrkogrind_Blad")                                                # origo vid gångjärnet, bladet åt +X
    B_ = OPP - .055
    x0, x1 = .025, B_ - .012
    krona = lambda x: 1.28 + .30 * ((x - x0) / (x1 - x0)) ** 1.6             # stiger mot mitten
    for x, h in ((x0, 1.42), (x1, 1.66)):
        m.box(x - .019, x + .019, .10, h, -.019, .019, JARN, col=None)
        staket_topp(m, x, h, 0, 1.3, ALL)
    for y in (.13, .52):
        m.box(x0, x1, y, y + .034, -.010, .010, JARN, col=None)
    P = [(x0 + (x1 - x0) * i / 10, krona(x0 + (x1 - x0) * i / 10), 0) for i in range(11)]
    ror(m, P, lambda t: .015, JARN, ALL, (6, 5, 3))
    n = 9
    for i in range(1, n + 1):
        x = x0 + (x1 - x0) * i / (n + 1)
        m.box(x - .008, x + .008, .15, krona(x) + .05, -.008, .008, JARN, ALL if i % 2 else L01, None)
        staket_topp(m, x, krona(x) + .05, 0, 1.)
        if i <= n:
            for sg in (-1, 1):
                snirkel(m, (x + sg * .026, .60, 0), .024, 0 if sg < 0 else pi, .9, 1, .0045)
    for i in range(n + 1):                                                  # ringar i nederdelen
        x = x0 + (x1 - x0) * (i + .5) / (n + 1)
        ror(m, [(x + .042 * cos(w), .34 + .042 * sin(w), 0) for w in (2 * pi * k / 12 for k in range(13))], lambda t: .006, JARN, L01, (5, 4, 3))
        m.box(x - .004, x + .004, .384, .52, -.004, .004, JARN, L0, None), m.box(x - .004, x + .004, .16, .296, -.004, .004, JARN, L0, None)
    m.beam((x0, .16, -.014), (x1, 1.22, -.014), .010, .026, JARN, L01, None)
    m.box(x1 - .10, x1 + .015, .98, 1.10, -.022, .022, JARN, L01, None)      # låset
    ror(m, [(x1 - .05, 1.05, .02), (x1 - .05, 1.05, .055), (x1 - .15, 1.05, .055)], lambda t: .008, JARN, L01, (6, 4, 3))
    for y in (.34, 1.30):
        m.box(-.03, .12, y - .016, y + .016, -.014, .014, JARN, L01, None)
    lada(m, 0, B_, .10, 1.45, -.025, .025, "metal")
    m.build()


# ---------------------------------------------------------------- järnkors och gravstaket
def kors(m, y0, h, z=0.):
    """Gjutet kors med klöverblad i ändarna, strålar i mitten och oval namnplåt."""
    cy = y0 + h * .70
    b = .040
    m.box(-b, b, y0, y0 + h - .06, z - .016, z + .016, JARN, col=None)
    m.box(-h * .29, h * .29, cy - b, cy + b, z - .0165, z + .0165, JARN, col=None)
    for dx, dy, ex, ey in ((0, h * .30 - .04, 0, 1), (-h * .29, 0, -1, 0), (h * .29, 0, 1, 0)):
        for u, v, r_ in ((.044, 0, .050), (.002, .042, .044), (.002, -.042, .044)):
            c = (dx + ex * u - ey * v, cy + dy + ey * u + ex * v)
            for l, n in enumerate((14, 9, 6)):
                K = [(c[0] + r_ * cos(2 * pi * i / n), c[1] + r_ * sin(2 * pi * i / n)) for i in range(n)]
                t = .0175 + .0004 * (v > 0) + .0008 * (v < 0)
                m.prism(K, z - t, z + t, JARN, (l,), None, "z")
            if r_ == .050:
                kula(m, c[0], c[1], z + .018, .018, JARN, L0, 1.)
    for q in range(4):                                                      # strålar
        for k in (-1, 0, 1):
            a = pi / 4 + q * pi / 2 + k * .30
            L = .20 if k == 0 else .165
            m.beam((.05 * cos(a), cy + .05 * sin(a), z), (L * cos(a), cy + L * sin(a), z), .010, .013, JARN, L01, None)
    ror(m, [(.150 * cos(w), cy + .150 * sin(w), z) for w in (2 * pi * i / 24 for i in range(25))], lambda t: .009, JARN, L01, (6, 4, 3))
    for l, n in enumerate((22, 14, 8)):                                      # ovalen med namnet, nedanför korsmitten
        E = [(.135 * cos(2 * pi * i / n), .168 * sin(2 * pi * i / n)) for i in range(n)]
        yy = y0 + h * .34
        m.prism([(x, yy + y) for x, y in E], z + .016, z + .028, JARN, (l,), None, "z")
        m.face([(-x * .94, yy + y * .94, z + .0287) for x, y in E], [uv("plat", .5 + x / .32, .5 + y / .40) for x, y in E], (0, 0, 1), "Grav", (l,))
    lada(m, -.05, .05, y0, y0 + h, z - .03, z + .03, "metal"), lada(m, -h * .33, h * .33, cy - .06, cy + .06, z - .03, z + .03, "metal")


def jarn():
    F.VARV = (12, 8, 5)
    m = M("Jarnkors")
    kantig(m, 0, 0, [(.36, -.75), (.36, .10), (.34, .12), (.001, .121)], 4, "GravSockel", vrid=pi / 4)
    kantig(m, 0, 0, [(.27, .12), (.255, .30), (.235, .32), (.001, .325)], 4, "GravSockel", vrid=pi / 4)
    lada(m, -.25, .25, -.75, .32, -.25, .25, "concrete")
    kors(m, .315, 1.28)
    m.build()
    m, rng = ny("Gravstaket"), random.Random(7)                             # hel gravplats: stenram, smitt staket, kors och ljung
    X, Z0, Z1 = 1.05, -1.25, 1.25
    kant = ((-X, Z0, X, Z0), (X, Z0, X, Z1), (X, Z1, -X, Z1), (-X, Z1, -X, Z0))
    for x0, x1, z0, z1 in ((-X - .09, X + .09, Z0 - .09, Z0 + .09), (-X - .09, X + .09, Z1 - .09, Z1 + .09), (-X - .09, -X + .09, Z0 + .093, Z1 - .093), (X - .09, X + .09, Z0 + .093, Z1 - .093)):
        m.box(x0, x1, -.80, .13, z0, z1, "GravSockel", col="concrete")
    for sida, (xa, za, xb, zb) in enumerate(kant):
        a, b = Vector((xa, 0, za)), Vector((xb, 0, zb))
        d, L = (b - a).normalized(), (b - a).length
        m.box(xa - .021, xa + .021, .13, .88, za - .021, za + .021, JARN, col=None)
        svarv_vid(m, xa, za, [kurva([(.021, .88), (.036, .90), (.036, .92), (.018, .94), (.030, .975), (.020, 1.01), (.001, 1.07)], 2)], JARN)
        n = round(L / .125)
        for y in (.24, .70):
            p, q = a + d * .021 + Vector((0, y, 0)), b - d * .021 + Vector((0, y, 0))
            m.beam(tuple(p), tuple(q), .011, .028, JARN, ALL, None)
        for i in range(1, n):
            c = a + d * (L * i / n)
            h = .80 if i % 2 else .76
            m.box(c.x - .0065, c.x + .0065, .13, h, c.z - .0065, c.z + .0065, JARN, ALL if i % 2 else L01, None)
            staket_topp(m, c.x, h, c.z, .85, L0) if i % 2 else kula(m, c.x, h + .012, c.z, .014, JARN, L0)
        for i in range(n):                                                  # bågar mellan stängerna
            c0, c1 = L * i / n, L * (i + 1) / n
            ror(m, [tuple(a + d * ((c0 + c1) / 2 + (c1 - c0) / 2 * cos(w)) + Vector((0, .60 + .055 * sin(w), 0))) for w in (pi * k / 6 for k in range(7))], lambda t: .005, JARN, L0, (4, 4, 3))
        m.col.append(tunn(a, b))
    y = .075
    G = [[(-X + .09 + (2 * X - .18) * i / 8, y + .03 * sin(pi * i / 8) * sin(pi * j / 9) + rng.uniform(-.006, .006), Z0 + .09 + (Z1 - Z0 - .18) * j / 9) for i in range(9)] for j in range(10)]
    for j in range(9):
        for i in range(8):
            for q in ((0, 1, 2), (0, 2, 3)):
                P = [(G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i])[t] for t in q]
                m.face(P, [(p[0] / TILE, p[2] / TILE) for p in P], (0, 1, 0), "GravGrus", L01)
    P = [G[0][0], G[0][-1], G[-1][-1], G[-1][0]]
    m.face([(p[0], y + .015, p[2]) for p in P], [(p[0] / TILE, p[2] / TILE) for p in P], (0, 1, 0), "GravGrus", L2)
    lada(m, -X, X, -.8, y, Z0, Z1, "concrete")
    m.box(-.24, .24, -.1, .28, -1.02, -.62, "GravSockel", col="concrete")
    kors(m, .275, 1.28, -.82)
    for i in range(7):
        a = pi * i / 6
        ljung(m, (.42 * cos(a), y + .015, -.35 + .30 * sin(a)), rng.uniform(.85, 1.1), rng)
    m.build()


def tunn(a, b, y0=.13, y1=.86, t=.02):
    d = (b - a).normalized()
    s = Vector((-d.z, 0, d.x)) * t
    Q = [[tuple(p + q + Vector((0, y, 0))) for p, q in ((a, -s), (b, -s), (b, s), (a, s))] for y in (y0, y1)]
    return [Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 4], Q[1][(i + 1) % 4], Q[1][i]] for i in range(4)], mid(Q[0] + Q[1]), GM["metal"]


# ---------------------------------------------------------------- minneslunden
def minneslund():
    F.VARV = (56, 36, 20)
    m, rng = ny("Minneslund"), random.Random(14)
    R = 1.95
    svarv(m, [[(R, -1.1), (R, .06)]], STENM)
    svarv(m, [[(R, .06), (R - .2, .065), (.9, .085), (.001, .09)]], "GravGrus")
    n = 40
    for i in range(n):                                                      # kantsten
        a = 2 * pi * (i + rng.uniform(-.06, .06)) / n
        knol(m, ((R + .01) * sin(a), .055, (R + .01) * cos(a)), (.185, .095, .13), rng, STEN if i % 3 else STENM, ALL, varv=((8, 5), (6, 4), (4, 3)), ojamn=.12, vrid=a, kantig=.7)
    Q = [[(R * sin(2 * pi * i / 12), y, R * cos(2 * pi * i / 12)) for i in range(12)] for y in (-1.1, .085)]
    m.col.append(([Q[0], Q[1]] + [[Q[0][i], Q[0][(i + 1) % 12], Q[1][(i + 1) % 12], Q[1][i]] for i in range(12)], mid(Q[0] + Q[1]), GM["concrete"]))
    hall(m, rast(1.24, 1.02, 21), .34, "minne", z=-.85, y0=.02, fas=.05)
    for x, z, r_ in ((-.86, -.95, .27), (.84, -.80, .22), (1.06, -.50, .14)):
        knol(m, (x, .10, z), (r_ * 1.2, r_, r_), rng, STENM, ALL, ojamn=.18, vrid=rng.uniform(0, 3), kantig=.35)
    for i in range(15):                                                     # blommor i en båge framför stenen
        a = pi * (i + .5) / 15
        r_ = .92 + (.13 if i % 2 else 0)
        x, z = r_ * cos(a), -.72 + .42 * sin(a)
        (begonia if i % 3 else ljung)(m, (x, .075, z), rng.uniform(.9, 1.1), rng, *(("vit" if i % 2 else "rosa",) if i % 3 else ()))
    # ljusbäraren: smidd båge med sju lyktor
    y0, z = .07, .80
    for sx in (-1, 1):
        ror(m, [(sx * .62, y0 - .05, z), (sx * .62, y0 + .33, z)], lambda t: .013, JARN, kant=(8, 5, 3))
        kantig(m, sx * .62, z, [(.075, y0), (.075, y0 + .02), (.02, y0 + .035)], 8, "GravSockel", L01)
    for q in (0, 1):
        yy, zz = y0 + (.15, .33)[q], z
        ror(m, [(-.62, yy, zz), (.62, yy, zz)], lambda t: .011, JARN, kant=(6, 4, 3))
        k = (4, 3)[q]
        for i in range(k):
            x = (-.5 + (i + .5) / k) * 1.18
            svarv_vid(m, x, zz, [[(.001, yy + .012), (.055, yy + .013), (.058, yy + .020), (.050, yy + .022)]], JARN, L01)
            lykta(m, x, yy + .022, zz, tand=(i + q) % 3 != 2)
    lada(m, -.64, .64, .06, .55, z - .05, z + .05, "metal")
    m.build()


def lykta(m, x, y, z, tand=True):
    """Gravlykta: glascylinder med plåtlock och ett stearinljus."""
    kantig(m, x, z, [(.038, y), (.040, y + .012), (.034, y + .014)], 8, JARN, L01)
    kantig(m, x, z, [(.0325, y + .013), (.0325, y + .098)], 8, "TorgGlas" if tand else "KannVit", ALL)
    kantig(m, x, z, [(.040, y + .097), (.040, y + .106), (.024, y + .122), (.010, y + .126), (.001, y + .138)], 8, JARN, ALL)


# ---------------------------------------------------------------- vattenposten
def kanna(m, x, y, z, vrid=0., mat="KannGron", lut=0.):
    """Vattenkanna i grön plast. (x, y, z) = bottnens mitt."""
    n0 = len(m.f)
    G = [(.088, .000), (.098, .012), (.102, .10), (.096, .20), (.086, .235), (.080, .238), (.076, .225)]
    svarv_vid(m, 0, 0, [G[:2], kurva(G[1:5], 3), G[4:]], mat, ALL, lambda a, r, y_, t: (r * (1 + .16 * abs(sin(a)) ** 2), y_))
    svarv_vid(m, 0, 0, [[(.080, .21), (.001, .211)]], "RabattJord", L01)
    ror(m, kurva([(.090, .045, 0), (.17, .10, 0), (.245, .215, 0), (.285, .275, 0)], 4), lambda t: .022 - .009 * t, mat, ALL, (8, 6, 4))
    svarv_sil(m, (.285, .275, 0), mat)
    ror(m, kurva([(.072, .222, 0), (.045, .30, 0), (-.03, .325, 0), (-.105, .27, 0), (-.125, .16, 0), (-.095, .075, 0)], 4), lambda t: .011, mat, ALL, (7, 5, 3))
    c, s, cl, sl = cos(vrid), sin(vrid), cos(lut), sin(lut)

    def vr(p, o=(0, 0, 0)):
        q = (p[0] * cl - p[1] * sl, p[0] * sl + p[1] * cl, p[2])
        return (q[0] * c + q[2] * s + o[0], q[1] + o[1], -q[0] * s + q[2] * c + o[2])
    for i in range(n0, len(m.f)):
        P, u, n, ma, l, sm = m.f[i]
        m.f[i] = ([vr(p, (x, y, z)) for p in P], u, vr(n), ma, l, [vr(k) for k in sm] if sm else sm)


def svarv_sil(m, p, mat):
    """Strilen."""
    d = Vector((.55, .83, 0)).normalized()
    u, v = Vector((0, 0, 1)), d.cross(Vector((0, 0, 1)))
    c = Vector(p)
    for l, n in enumerate((12, 8, 5)):
        R = [[c + d * h + (u * cos(2 * pi * i / n) + v * sin(2 * pi * i / n)) * r for i in range(n)] for h, r in ((-.004, .013), (.035, .034), (.042, .034))]
        for a, b in zip(R, R[1:]):
            for i in range(n):
                P = [a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]
                g = (P[1] - P[0]).cross(P[3] - P[0])
                g = g if g.dot(mid_(P) - c - d * .02) > 0 else -g
                m.face([tuple(q) for q in P], [(0, 0), (.02, 0), (.02, .02), (0, .02)], tuple(g.normalized()), mat, (l,))
        m.face([tuple(q) for q in R[-1]], [(.01 * i, 0) for i in range(n)], tuple(d), mat, (l,))


mid_ = lambda P: sum(P, Vector((0, 0, 0))) / len(P)


def vattenpost():
    F.VARV = (20, 12, 7)
    m = M("Vattenpost")
    HO = "GravSockel"
    x0, x1, z0, z1, t = -.42, .42, -.02, .62, .085                           # hon: huggen ur ett stycke
    for a, b, c, d in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1), (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
        m.box(a, b, -.80, .40, c, d, HO, col="concrete")
    m.box(x0 + t - .001, x1 - t + .001, -.80, .20, z0 + t - .001, z1 - t + .001, STENM, col="concrete")
    m.face([(x, .325, z) for x, z in ((x0 + t, z0 + t), (x1 - t, z0 + t), (x1 - t, z1 - t), (x0 + t, z1 - t))], [(0, 0), (.4, 0), (.4, .3), (0, .3)], (0, 1, 0), "FontVatten", ALL)
    m.box(-.62, .62, -.60, .05, -.36, -.04, HO, col="concrete")               # trampsten bakom och runt posten
    m.box(-.62, .62, -.60, .045, .64, 1.06, HO, col="concrete")
    P = [[(.105, .05), (.105, .09)], [(.105, .09), (.075, .12)], [(.062, .12), (.055, .60)], rund_ring(.056, .60, .035, .012), [(.052, .635), (.046, 1.02)], rund_ring(.050, 1.02, .04, .014), kurva([(.056, 1.06), (.060, 1.10), (.045, 1.15), (.020, 1.175), (.022, 1.20), (.001, 1.225)], 3)]
    svarv_vid(m, 0, -.18, P, "KannGronJarn", ALL, lambda a, r, y, t: (r * (1 + (.05 * cos(10 * a) if .12 < y < 1.02 and r < .063 else 0)), y))
    ror(m, kurva([(0, .90, -.14), (0, .915, .04), (0, .905, .15), (0, .845, .20), (0, .79, .20)], 4), lambda t: .020, "TorgJarn", ALL, (10, 7, 4))
    kula(m, 0, .915, .02, .032, "TorgJarn", L01, 1.)
    ror(m, [(0, .93, .02), (0, .985, .02)], lambda t: .009, "TorgJarn", L01, (6, 4, 3))
    ror(m, [(-.055, .985, .02), (.055, .985, .02)], lambda t: .010, "TorgJarn", L01, (6, 4, 3))
    kula(m, .055, .985, .02, .014, "TorgJarn", L0), kula(m, -.055, .985, .02, .014, "TorgJarn", L0)
    lada(m, -.10, .10, .05, 1.2, -.28, -.08, "metal")
    kanna(m, .10, .322, .28, vrid=.5)                                       # en kanna står kvar i hon
    m.build()
    m = M("Kannstall")                                                      # ställ med hängande kannor och en liten skylt
    TR, TA = "BroTra", "PavTak"
    for sx in (-1, 1):
        m.box(sx * .92 - .045, sx * .92 + .045, -.85, 1.62, -.045, .045, TR, col="wood")
    lodrat(m, 0, (TR,))
    m.box(-.99, .99, 1.18, 1.30, .046, .078, TR, col="wood")
    m.box(-.99, .99, .62, .71, .046, .070, TR, col="wood")
    for z0_, z1_, y0_, y1_ in ((-.30, .015, 1.60, 1.735), (.015, .33, 1.735, 1.60)):      # litet tak
        A = [[(x, y, z) for z, y in ((z0_, y0_), (z1_, y1_), (z1_, y1_ + .022), (z0_, y0_ + .022))] for x in (-1.08, 1.08)]
        m.solid([A[0], A[1]] + [[A[0][i], A[0][(i + 1) % 4], A[1][(i + 1) % 4], A[1][i]] for i in range(4)], TA, ALL, "metal")
    for sx in (-1, 1):
        m.box(sx * .92 - .030, sx * .92 + .030, 1.535, 1.60, -.26, .28, TR, L01, None)
        m.beam((sx * .92, 1.32, .03), (sx * .92, 1.55, .24), .045, .045, TR, L01, None)
    for i in range(5):
        x = -.68 + .34 * i
        ror(m, [(x, 1.235, .07), (x, 1.225, .135), (x, 1.245, .165), (x, 1.275, .165)], lambda t: .007, "TorgJarn", L01, (6, 4, 3))
        if i != 2:
            kanna(m, x + (.0), .915, .168, vrid=(pi / 2 * .12) * (-1) ** i, mat="KannGron" if i != 4 else "KannVit", lut=0)
    X = .125
    P = [(X, .93, .0845), (-X, .93, .0845), (-X, 1.11, .0845), (X, 1.11, .0845)]
    m.box(-X, X, .93, 1.11, .072, .0838, "KannVit", ALL, None)
    m.face(P, [uv("skylt", *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], (0, 0, 1), "Grav", ALL)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("sten", gravstenar), ("mur", murar), ("grind", grind), ("jarn", jarn), ("minne", minneslund), ("post", vattenpost)):
        if not VAL or n in VAL:
            f()
    mo.spara()
