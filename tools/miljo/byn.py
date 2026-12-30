r"""Etapp 2, omgång 3: byn och forntiden. Milsten, bautastenar, domarstenar, långbord och brunn med pump.

    blender.exe -b --factory-startup --python tools\miljo\byn.py -- <fbx-mapp> <mats.json> <ut_byn.json> [namn...]
Origo i marknivå, framsidan mot +Z, +X åt vänster framifrån. Allt går djupt ned så att det täcker lutande mark."""
import bpy, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, GM, sin, cos, pi, Vector, mid, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
from torget import kula, svarv_vid, lada, rund_ring  # noqa: E402
from vaxter import knol  # noqa: E402
from vaxtbas import gras, stjalk, prastkrage, smorblomma, blaklint, kort, r as ruta_  # noqa: E402
from stadspark import lodrat, langs, kluven, kloss  # noqa: E402
from torg2 import flytta, nat, kropp  # noqa: E402
from kyrkogard import ny  # noqa: E402
FONT = {}
TI = lambda *a: ruta_("VxSyren", *a, 512, 256)
LOV = (TI(178, 14, 365, 195), TI(374, 0, 512, 150), TI(374, 100, 512, 215))      # blad till buketterna


def skrift(m, s, stl, c, mat, font="georgiab.ttf", lods=L01):
    """Text som plan yta mot +Z med mitten i c."""
    if font not in FONT:
        FONT[font] = bpy.data.fonts.load("C:/Windows/Fonts/" + font)
    bpy.ops.object.text_add()
    o = bpy.context.object
    o.data.font = FONT[font]
    o.data.body, o.data.size, o.data.align_x, o.data.align_y, o.data.resolution_u = s, stl, "CENTER", "CENTER", 2
    bpy.ops.object.convert(target="MESH")
    o, n0 = bpy.context.object, len(m.f)
    for p in o.data.polygons:
        P = [tuple(o.data.vertices[i].co) for i in p.vertices]
        if p.normal.z < 0:
            P = P[::-1]
        m.face([(-x, y, 0) for x, y, _ in P][::-1], [(x / TILE, y / TILE) for x, y, _ in P][::-1], (0, 0, 1), mat, lods)
    bpy.data.objects.remove(o)
    flytta(m, n0, c)


def rest(m, h, bx, bz, rng, mat, smal=.55, lut=(0, 0), djup=.95, varv=((26, 20), (15, 11), (8, 5)), x=0., z=0., vrid=0.):
    """Rest sten: ojämn kropp som smalnar av uppåt, med sned topp och slipade kanter. Kollisionen är fyra konvexa bitar på höjden."""
    f = [(rng.uniform(1.2, 3.8), rng.randint(1, 5), rng.uniform(0, 6), rng.uniform(.25, 1.)) for _ in range(9)]
    kant, sned = rng.uniform(2.6, 3.6), rng.uniform(-.22, .22)
    boj = [rng.uniform(-.07, .07) for _ in range(4)]

    def P(a, t):                                                            # t: 0 = foten under marken, 1 = toppen
        y = -djup + (h + djup) * t
        s = max(0., y / h)
        k = (1 - (1 - smal) * s ** 1.25) * (1.04 if y < 0 else 1)
        topp = max(0., (t - .90) / .10)
        k *= max(1e-3, (1 - topp ** 2.4)) ** .5
        c, d = cos(a), sin(a)
        r = (abs(c) ** kant + abs(d) ** kant) ** (-1 / kant)
        n = 1 + .045 * sum(w * sin(q * y * 2.1 + g * a + e) for q, g, e, w in f) / 2.2
        px, pz = bx * k * r * d * n, bz * k * r * c * n
        return (px + boj[0] * s + boj[1] * sin(3 * s) + lut[0] * y, y + sned * px * min(1, s * 1.4) * (1 if t > .6 else 0), pz + boj[2] * s + lut[1] * y)
    ca, sa = cos(vrid), sin(vrid)
    V = lambda p: (p[0] * ca + p[2] * sa + x, p[1], -p[0] * sa + p[2] * ca + z)
    n0 = len(m.f)                                                           # ytan: en kluven sten med plana brott, som smalnar av och lutar
    kluven(m, (0, 0, 0), (1, 1, 1), rng, mat, ALL, varv, hog=16, lut=.13, tapp=.90)
    for i in range(n0, len(m.f)):
        Q, uv, nn, mt, l, sm = m.f[i]

        def W(p):
            y = (p[1] + 1) / 2 * (h + djup) - djup
            s_ = max(0., y / h)
            k = 1 - (1 - smal) * s_ ** 1.25
            return V((p[0] * bx * k * 1.08 + boj[0] * s_ + boj[1] * sin(3 * s_) + lut[0] * y, y + sned * p[0] * bx * k * max(0, s_ - .5) * 2, p[2] * bz * k * 1.08 + boj[2] * s_ + lut[1] * y))
        R_ = [W(p) for p in Q]
        nv_ = lambda q: tuple(Vector(V((q[0] / bx, q[1] / (h + djup) * 2 + (1 - smal) * .12, q[2] / bz))) - Vector(V((0, 0, 0))))
        N_ = (Vector(R_[1]) - Vector(R_[0])).cross(Vector(R_[2]) - Vector(R_[0]))
        N_ = N_ if N_.dot(Vector(nv_(nn))) > 0 else -N_
        U = max(range(3), key=lambda j: abs(N_[j]))
        T_ = lambda p: (p[(U + 1) % 3 if U != 1 else 0] / 1.15, p[1 if U != 1 else 2] / 1.15) if U != 0 else (p[2] / 1.15, p[1] / 1.15)
        m.f[i] = (R_, [T_(p) if U != 2 else (p[0] / 1.15, p[1] / 1.15) for p in R_], tuple(N_.normalized()), mt, l, [tuple(Vector(nv_(q)).normalized()) for q in sm] if sm else sm)
    TT = [0, djup / (h + djup), (djup + h * .45) / (h + djup), .97]
    for t0, t1 in zip(TT, TT[1:]):
        R = [[V(P(2 * pi * i / 8, t)) for i in range(8)] for t in (t0, t1)]
        m.col.append(([R[0], R[1]] + [[R[0][i], R[0][(i + 1) % 8], R[1][(i + 1) % 8], R[1][i]] for i in range(8)], mid(R[0] + R[1]), GM["concrete"]))


def fot(m, rng, r, n, strack=(.13, .30)):
    """Gräs runt foten."""
    for i in range(n):
        a = 2 * pi * i / n + rng.uniform(-.2, .2)
        gras(m, (r[0] * sin(a) * rng.uniform(.98, 1.12), -.01, r[1] * cos(a) * rng.uniform(.98, 1.12)), rng.uniform(*strack), rng, ax=rng.random() < .3)


# ---------------------------------------------------------------- forntiden
def stenar():
    for namn, fro, h, bx, bz, smal, lut, mat in (("Bautasten_01", 3, 2.55, .44, .24, .50, (.03, -.02), "RestSten"), ("Bautasten_02", 8, 1.75, .52, .21, .62, (-.06, .035), "RestStenRod"),
                                                ("Domarsten_01", 5, 1.15, .40, .30, .62, (.02, .03), "RestSten"), ("Domarsten_02", 14, .92, .47, .34, .70, (-.03, -.02), "RestStenRod"), ("Domarsten_03", 21, 1.32, .34, .27, .55, (.05, 0), "RestStenLjus")):
        rng = random.Random(fro)
        m = ny(namn)
        rest(m, h, bx, bz, rng, mat, smal, lut)
        for _ in range(4):                                                  # skoningsstenar vid foten
            a = rng.uniform(0, 2 * pi)
            kluven(m, ((bx + .06) * sin(a), .015, (bz + .07) * cos(a)), (rng.uniform(.09, .16), rng.uniform(.06, .10), rng.uniform(.08, .13)), rng, "RestSten", L01, vrid=a)
        fot(m, rng, (bx * 1.18, bz * 1.3), 11)
        m.build()


# ---------------------------------------------------------------- milstenen
def krona(m, c, b, mat, lods=L01):
    """Kunglig krona av enkla plana former."""
    x0, y0, z = c
    T = [(0, .02), (.02, .30), (.11, .42), (.18, .26)]
    pl = lambda P: m.face([(x0 + x * b, y0 + y * b, z) for x, y in P], [((x * b) / TILE, y * b / TILE) for x, y in P], (0, 0, 1), mat, lods)
    pl([(-.42, 0), (.42, 0), (.42, .10), (-.42, .10)])
    for i in range(5):
        x = -.40 + .20 * i
        k = 1 + .16 * (1 - abs(i - 2) / 2)
        pl([(x - .075, .14), (x + .075, .14), (x + .045, .36 * k), (x, .47 * k), (x - .045, .36 * k)])
    pl([(-.045, .60), (.045, .60), (.045, .78), (-.045, .78)]), pl([(-.10, .66), (.10, .66), (.10, .72), (-.10, .72)])


def milsten():
    rng = random.Random(17)
    m = ny("Milsten")
    B, H, T, Y0 = .235, 1.02, .085, .34                                     # halva bredden, höjden över sockeln, halva tjockleken, sockelns höjd
    for lag, (y, r, n, s) in enumerate(((-.16, .47, 9, .20), (.10, .40, 8, .17), (.28, .27, 6, .13))):           # sockel av gråsten i kallmur
        for i in range(n):
            a = 2 * pi * (i + .5 * (lag % 2)) / n
            kluven(m, (r * sin(a), y, r * .86 * cos(a)), (s * rng.uniform(.85, 1.2), s * rng.uniform(.62, .85), s * rng.uniform(.8, 1.05)), rng, rng.choice(("RestSten", "RestStenRod", "RestStenLjus")), ALL, vrid=a)
    knol(m, (0, -.05, 0), (.40, .40, .34), rng, "RestSten", L01)
    P0 = [(-.50, -.8), (.50, -.8), (.50, .22), (.36, .40), (-.36, .40), (-.50, .22)]
    A = [[(x, y, z) for x, y in P0] for z in (-.44, .44)]
    m.col.append(([A[0], A[1]] + [[A[0][i], A[0][(i + 1) % 6], A[1][(i + 1) % 6], A[1][i]] for i in range(6)], mid(A[0] + A[1]), GM["concrete"]))

    def form(n):                                                            # rundad topp med axlar
        hoger = [(B, -.10), (B * 1.01, .30), (B, .70), (B * .985, .775), (B * .90, .800), (B * .845, .815)]
        bage = [(B * .845 * cos(t), .815 + (H - .815) * sin(t)) for t in (pi / 2 * i / n for i in range(1, n + 1))]
        h = hoger + bage
        return h + [(-x, y) for x, y in h[-2::-1]]
    for l, n in ((0, 9), (1, 5), (2, 3)):
        O = form(n)
        k = len(O)
        rr = [.0035 * sin(11 * i + 1.3) for i in range(k)]
        lager = []
        for z, q in ((T, .028), (T - .010, .009), (T - .024, 0), (-T + .024, 0), (-T + .010, .009), (-T, .028)):
            lager.append([(x * (1 - q / B) * (1 + rr[i]), Y0 + (y - .4) * (1 - q / .62) + .4, z + .004 * sin(9 * y + 4 * x)) for i, (x, y) in enumerate(O)])
        yta(m, lager, "MilSten", l, 1, True)
        for s, lg in ((1, lager[0]), (-1, lager[-1])):                       # sidorna som solfjäder av fyrhörningar: spegelpar på varje höjd
            for i in range(k // 2):
                Q = [lg[i], lg[i + 1], lg[k - 2 - i], lg[k - 1 - i]]
                Q = [q for j, q in enumerate(Q) if q not in Q[:j]]
                if len(Q) < 3:
                    continue
                n_ = (Vector(Q[1]) - Vector(Q[0])).cross(Vector(Q[2]) - Vector(Q[0]))
                if n_.z * s < 0:
                    Q = Q[::-1]
                m.face(Q, [(x / 1.2, y / 1.2) for x, y, z in Q], (0, 0, s), "MilSten", (l,))
    z = T + .0065
    krona(m, (0, Y0 + .765, z), .235, "MilText")
    skrift(m, "1", .135, (.118, Y0 + .645, z), "MilText"), skrift(m, "4", .135, (.118, Y0 + .515, z), "MilText")
    m.face([(x, y, z) for x, y in ((.070, Y0 + .575), (.166, Y0 + .575), (.166, Y0 + .584), (.070, Y0 + .584))], [(0, 0), (.1, 0), (.1, .01), (0, .01)], (0, 0, 1), "MilText", L01)
    skrift(m, "MIL", .118, (-.076, Y0 + .578, z), "MilText")
    skrift(m, "1787", .125, (0, Y0 + .375, z), "MilText")
    m.box(-B, B, Y0 - .10, Y0 + .80, -T, T, {"*": None}, col="concrete")
    m.box(-B * .7, B * .7, Y0 + .80, Y0 + H - .03, -T, T, {"*": None}, col="concrete")
    fot(m, rng, (.62, .54), 14, (.12, .26))
    m.build()


# ---------------------------------------------------------------- långbordet
SG = 1                                                                      # nat: normalen utåt när profilen går nedifrån och upp


def rund(m, x, z, prof, ruta, lods=L01, nu=(28, 14, 8), V=None, vrid=0.):
    """Slät svarvad kropp i den egna texturen. prof = [(radie, höjd)], V = v i rutan för varje punkt."""
    for l in lods:
        n = nu[l]
        G = [[(x + r * sin(2 * pi * i / n + vrid), y, z + r * cos(2 * pi * i / n + vrid)) for i in range(n + 1)] for r, y in prof]
        L = [0.]
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            L.append(L[-1] + math.hypot(r1 - r0, y1 - y0))
        W = V or [q / L[-1] for q in L]
        nat(m, G, ruta, l, SG, None, lambda j, i, n=n, W=W: (i / n, W[j]), True)


def skal_(m, x, z, y, r, h, ruta, tj=.004):
    """Skål eller mugg: utsida nedifrån och upp, rundad kant, insida ned till botten."""
    ut = [(r * .52, y), (r * .60, y + .004), (r * .86, y + h * .45), (r, y + h)]
    rund(m, x, z, ut, ruta, V=[0, .05, .5, .97])
    rund(m, x, z, [(r, y + h), (r - tj * .5, y + h + .0015), (r - tj, y + h)], ruta, V=[.97, 1, .97])
    rund(m, x, z, [(r - tj, y + h), (r * .82, y + h * .48), (r * .52, y + .010), (.0004, y + .008)], ruta, V=[.94, .6, .3, .05])


def tallrik(m, x, y, z, r=.118):
    rund(m, x, z, [(r * .58, y), (r * .62, y + .003), (r, y + .017)], "Porslin")
    rund(m, x, z, [(r, y + .017), (r * .995, y + .0195), (r * .97, y + .019), (r * .70, y + .009), (r * .60, y + .0055), (.0004, y + .005)], "Tallrik", V=[1, .99, .96, .69, .58, 0])


def mugg(m, x, y, z, rng, mat):
    r, h = .038, .078
    rund(m, x, z, [(r * .86, y), (r * .95, y + .004), (r, y + .012), (r, y + h)], mat, nu=(18, 10, 6), V=[0, .05, .15, .97])
    rund(m, x, z, [(r, y + h), (r - .0010, y + h + .0012), (r - .0022, y + h)], mat, nu=(18, 10, 6), V=[.97, 1, .97])
    rund(m, x, z, [(r - .0022, y + h), (r - .003, y + .052)], mat, nu=(18, 10, 6), V=[.94, .5])
    rund(m, x, z, [(r - .003, y + .052), (.0004, y + .052)], "Saft", nu=(18, 10, 6))
    a = rng.uniform(0, 6.28)
    P = kurva([(x + (r - .001 + d) * sin(a), y + q, z + (r - .001 + d) * cos(a)) for d, q in ((0, .064), (.018, .062), (.026, .046), (.018, .026), (0, .020))], 3)
    n = 7
    for l in L0:                                                            # örat: ett slätt band i samma emalj
        G = []
        for j, p in enumerate(P):
            d = (Vector(P[min(j + 1, len(P) - 1)]) - Vector(P[max(j - 1, 0)])).normalized()
            s = Vector((cos(a), 0, -sin(a)))
            u = d.cross(s)
            G.append([Vector(p) + s * (.0055 * cos(2 * pi * i / n)) + u * (.0022 * sin(2 * pi * i / n)) for i in range(n + 1)])
        nat(m, G, mat, l, 1, None, lambda j, i: (.3 + .2 * i / n, .3 + .4 * j / len(P)), True)


def platt(m, P, y, t, lods=L0):
    """Platt metallbit: P = [(x, z)] konvex kontur, t = tjocklek."""
    A, B = [(x, y + t, z) for x, z in P], [(x, y, z) for x, z in P]
    k = len(P)
    m.solid([A, B] + [[A[i], A[(i + 1) % k], B[(i + 1) % k], B[i]] for i in range(k)], "BestickMatt", lods, None)


def bestick(m, x, y, z, slag, rng, s=1):
    """Kniv eller gaffel, 20 cm, skaftet mot bordskanten (s * +z) och lite snett lagd."""
    n0, w = len(m.f), .0032
    skaft = [(-.0042, -.004), (.0042, -.004), (.0085, .070), (.0075, .098), (.0025, .104), (-.0025, .104), (-.0075, .098), (-.0085, .070)]
    platt(m, skaft, 0, w)
    if slag == "kniv":
        platt(m, [(-.0045, -.004), (.0045, -.004), (.0095, -.020), (.0105, -.070), (.0075, -.092), (.001, -.103), (-.0060, -.098), (-.0062, -.020)], .0008, .0014)
    else:
        platt(m, [(-.0040, -.004), (.0040, -.004), (.0050, -.030), (-.0050, -.030)], .0004, w * .8)
        platt(m, [(-.0050, -.030), (.0050, -.030), (.0115, -.044), (.0120, -.054), (-.0120, -.054), (-.0115, -.044)], .0010, .0018)
        for k in range(4):
            c = -.0098 + .00653 * k
            platt(m, [(c - .0020, -.053), (c + .0020, -.053), (c + .0011, -.098), (c - .0011, -.098)], .0014 + .0006 * (k % 2), .0016)
    flytta(m, n0, (x, y, z), 0, (0 if s > 0 else pi) + rng.uniform(-.07, .07))


def buketten(m, x, y, z, rng):
    """Midsommarbukett: mest blommor, sedan blad, bara några strån."""
    rund(m, x, z, [(.040, y), (.043, y + .008), (.043, y + .105), (.036, y + .125), (.033, y + .125), (.033, y + .10), (.0004, y + .10)], "MuggBla", nu=(20, 10, 6))
    for k in range(24):
        a, r, h = k * 2.4 + rng.uniform(-.2, .2), .125 * ((k + .6) / 24) ** .55, 0.
        h = .205 - .085 * (r / .125) ** 2 + rng.uniform(-.025, .025)
        p1 = (x + r * sin(a), y + .10 + h, z + r * cos(a))
        stjalk(m, (x + .014 * sin(a), y + .09, z + .014 * cos(a)), p1, .0035, (0., .10))
        ax_ = Vector((.8 * sin(a) * r / .11, 1, .8 * cos(a) * r / .11)).normalized()
        (prastkrage, blaklint, prastkrage, smorblomma)[k % 4](m, p1, ax_, rng, .10)
    for k in range(20):                                                     # blad mellan blommorna och över burkens kant
        a, r = k * 2.4 + 1, rng.uniform(.02, .06)
        d = Vector((sin(a) * rng.uniform(.6, 1.3), rng.uniform(.25, 1.1), cos(a) * rng.uniform(.6, 1.3)))
        kort(m, (x + r * .5 * sin(a), y + .115, z + r * .5 * cos(a)), d, Vector((-d.x * .6, 1, -d.z * .6)), rng.uniform(.10, .16), LOV[k % len(LOV)], (.02, .10), L01, None, .15)
    for k in range(3):
        a = k * 2.1 + .4
        gras(m, (x + .015 * sin(a), y + .10, z + .015 * cos(a)), rng.uniform(.13, .19), rng)


def sillfat(m, x, y, z, rng):
    """Avlångt fat med inlagd sill i bitar, lökringar och dill."""
    n0 = len(m.f)
    rund(m, 0, 0, [(.070, 0), (.078, .004), (.125, .020), (.125, .022), (.120, .021), (.085, .009), (.0004, .008)], "Tallrik", V=[.3, .4, 1, .99, .95, .7, 0])
    for q in range(n0, len(m.f)):                                           # runt fat blir ovalt
        P, uv, n, mt, l, sm_ = m.f[q]
        k = lambda p: (p[0] * 1.5, p[1], p[2] * .86)
        kn = lambda p: tuple(Vector((p[0] / 1.5, p[1], p[2] / .86)).normalized())
        m.f[q] = ([k(p) for p in P], uv, kn(n), mt, l, [kn(p) for p in sm_])
    for rad in range(2):
        for i in range(9):
            cx, cz, a = -.104 + .026 * i + rng.uniform(-.002, .002), (-.030, .030)[rad] + rng.uniform(-.004, .004), .25 + rng.uniform(-.12, .12)
            n1 = len(m.f)
            for l in L01:
                nx, nz = ((4, 6), (2, 3))[l]
                hj = lambda u, v: .010 + .013 * (1 - (2 * v - 1) ** 2 * .55) * (1 - .15 * u)
                G = [[(-.013 + .026 * u, hj(u, v), -.026 + .052 * v) for v in (j / nz for j in range(nz + 1))] for u in (i_ / nx for i_ in range(nx + 1))]
                nat(m, G, "Sill", l, 1, None, lambda j, i_, nx=nx, nz=nz: (.1 + .3 * j / nx + .5 * (i % 2), i_ / nz))
                for s, u in ((-1, 0), (1, 1)):                              # snittytorna
                    G = [[(-.013 + .026 * u, q * hj(u, v) + (1 - q) * .008, -.026 + .052 * v) for v in (j / nz for j in range(nz + 1))] for q in (0, 1)]
                    nat(m, G, "SillKott", l, 0, (-s, .01, 0) if s > 0 else (1, .01, 0), lambda j, i_, nz=nz: (i_ / nz, j))
                for s, v in ((-1, 0), (1, 1)):
                    G = [[(-.013 + .026 * u, q * hj(u, v) + (1 - q) * .008, -.026 + .052 * v) for u in (0, 1)] for q in (0, 1)]
                    nat(m, G, "Sill", l, 0, (0, .01, -s), lambda j, i_, v=v: (i_ * .2, .02 + .96 * v))
            flytta(m, n1, (cx, 0, cz), 0, a)
    for i in range(9):                                                      # lökringar
        cx, cz, r, l_ = rng.uniform(-.11, .11), rng.uniform(-.045, .045), rng.uniform(.009, .017), rng.uniform(-.25, .25)
        n1 = len(m.f)
        G = [[((r + .0022 * cos(b)) * sin(a), .0022 * sin(b), (r + .0022 * cos(b)) * cos(a)) for a in (2 * pi * q / 12 for q in range(13))] for b in (2 * pi * w / 4 for w in range(5))]
        nat(m, G, "Lokring", 0, 1, None, lambda j, i_: (i_ / 12, abs(j / 2 - 1)))
        flytta(m, n1, (cx, .0265, cz), l_, rng.uniform(0, 6))
    dill(m, 0, .024, 0, rng, 9, (.10, .045))
    flytta(m, n0, (x, y, z), 0, rng.uniform(-.12, .12))


def dill(m, x, y, z, rng, antal, R):
    """Hackad dill: små trådfina kvistar."""
    for _ in range(antal):
        p, a = Vector((x + rng.uniform(-R[0], R[0]), y, z + rng.uniform(-R[1], R[1]))), rng.uniform(0, 6)
        for k in range(5):
            b = a + (k - 2) * .55
            kropp(m, p, [(.0009, 0), (.0008, .009), (.0003, rng.uniform(.014, .022))], "Dill", (sin(b), rng.uniform(.05, .35), cos(b)), (3, 3, 3), L0)


def knackebrod(m, x, y, z, rng):
    """Brödkorg av trä med rutor av knäckebröd på högkant och en trave."""
    for k in range(5):                                                      # traven
        a, s, h = rng.uniform(-.25, .25), .062, y + .004 + .0085 * k
        n0 = len(m.f)
        for l in L01:
            nat(m, [[(-s, .0075, -s), (s, .0075, -s)], [(-s, .0075, s), (s, .0075, s)]], "Knacke", l, -1)
            for ax_ in range(4):
                c, d = cos(ax_ * pi / 2), sin(ax_ * pi / 2)
                nat(m, [[(s * c - s * d, q, s * d + s * c), (s * c + s * d, q, s * d - s * c)] for q in (0, .0075)], "KnackeKant", l, 0, (0, .004, 0))
        flytta(m, n0, (x + rng.uniform(-.006, .006), h, z + rng.uniform(-.006, .006)), 0, a)


def jordgubbar(m, x, y, z, rng):
    """Skål med jordgubbar, foder kvar på en del."""
    skal_(m, x, z, y, .115, .062, "Tallrik")
    PR = [(.0006, -1.15), (.34, -1.02), (.66, -.66), (.92, -.10), (1., .28), (.86, .62), (.45, .80), (.0006, .82)]
    for lag, (n, R, h) in enumerate(((12, .082, .046), (8, .055, .066), (3, .022, .084))):
        for i in range(n):
            a, r = 2 * pi * i / n + lag + rng.uniform(-.15, .15), .0165 * rng.uniform(.85, 1.15)
            c = Vector((x + R * sin(a), y + h + rng.uniform(-.003, .003), z + R * cos(a)))
            A = Vector((rng.uniform(-1, 1), rng.uniform(-.5, 1), rng.uniform(-1, 1))).normalized()
            kropp(m, c, [(q * r, v * r) for q, v in PR], "Jordg", A, (9, 6, 4), vrid=rng.uniform(0, 6))
            if rng.random() < .6:
                t, u = c + A * (r * .82), A.orthogonal().normalized()
                w = A.cross(u)
                for k in range(6):
                    b = 2 * pi * k / 6
                    d, e = u * cos(b) + w * sin(b), w * cos(b) - u * sin(b)
                    nat(m, [[t - e * .0018, t + e * .0018], [t + d * r * .5 - e * .0026 + A * .001, t + d * r * .5 + e * .0026 + A * .001], [t + d * r - A * .001 - e * .0003, t + d * r - A * .001 + e * .0003]], "Dill", 0, 0, tuple(c))


def langbord():
    F.VARV = (22, 12, 6)
    m = ny("Langbord")
    rng = random.Random(24)
    TR, L, BH = "BroTra", 2.40, .74
    n0 = len(m.f)
    for i in range(4):                                                      # skivan: fyra plankor
        z = -.33 + .22 * i
        m.box(-L + rng.uniform(0, .03), L - rng.uniform(0, .03), BH - .036, BH + rng.uniform(-.002, .002), z - .107, z + .107, TR, col=None)
        langs(m, len(m.f) - 6, (1, 0, 0), rng)
    m.box(-L, L, BH - .036, BH, -.44, .44, {"*": None}, col="wood")
    for x in (-1.85, 0, 1.85):                                              # bockar
        m.box(x - .045, x + .045, BH - .115, BH - .036, -.36, .36, TR, col=None)
        for sz in (-1, 1):
            for sx in (-1, 1):
                n1 = len(m.f)
                m.beam((x + sx * .03, BH - .08, sz * .26), (x + sx * .15, -.45, sz * .41), .052, .040, TR, ALL, "wood" if sx > 0 else None)
                langs(m, n1, (sx * .12, -1.11, sz * .15), rng)
        m.box(x - .022, x + .022, .27, .34, -.36, .36, TR, L01, None)
    for sz in (-1, 1):                                                      # bänkar
        for k in (0, 1):
            c = sz * (.80 + .135 * (k - .5))
            m.box(-L + .05 + rng.uniform(0, .03), L - .05 - rng.uniform(0, .03), .415, .450, c - .064, c + .064, TR, col=None)
            langs(m, len(m.f) - 6, (1, 0, 0), rng)
        m.box(-L + .05, L - .05, .415, .45, sz * .80 - .132, sz * .80 + .132, {"*": None}, col="wood")
        for x in (-1.9, -.02, 1.9):
            n1 = len(m.f)
            m.box(x - .020, x + .020, -.45, .415, sz * .80 - .115, sz * .80 + .115, TR, col="wood")
            lodrat(m, n1, (TR,))
            m.beam((x + .02, .17, sz * .80), (x + .22, .41, sz * .80), .045, .030, TR, L01, None)
    # duken: lång linneduk som hänger ned runt om, mjuka veck
    DX, DZ, FALL = L - .10, .425, .20
    for l, (nx, nf) in ((0, (72, 4)), (1, (30, 2)), (2, (8, 1))):
        for sz in (-1, 1):
            veck = lambda x, t: .020 * t * (sin(9.1 * x + sz) + .6 * sin(17.3 * x + 2 * sz)) * (1 if l < 2 else 0)
            X = [-DX + 2 * DX * i / nx for i in range(nx + 1)]
            G = [[(x, BH + .006, 0) for x in X], [(x, BH + .006, sz * DZ) for x in X], [(x, BH + .001, sz * (DZ + .018)) for x in X]]
            G += [[(x, BH - FALL * t * (1 + .05 * sin(2.2 * x + sz)), sz * (DZ + .024 + .012 * t + veck(x, t))) for x in X] for t in ((i + 1) / nf for i in range(nf))]
            yta(m, G, "Linne", l, sz, False)
            yta(m, [[(x, y, z - sz * .003) for x, y, z in r] for r in G[2:]], "Linne", l, -sz, False)      # insidan
    # porslin, mat och blommor
    y = BH + .007
    for i in range(6):
        for sz in (-1, 1):
            x = -1.95 + .78 * i + rng.uniform(-.03, .03)
            tallrik(m, x, y, sz * .285 + rng.uniform(-.012, .012))
            mugg(m, x - sz * .165 + rng.uniform(-.02, .02), y, sz * (.215 + rng.uniform(-.03, .03)), rng, rng.choice(("MuggVit", "MuggBla", "MuggVit")))
            for d, slag in ((-.146, "gaffel"), (.146, "kniv")):              # gaffeln till vänster för den som sitter där
                bestick(m, x + d * -sz, y, sz * .285, slag, rng, sz)
    for x, z in ((-1.18, .02), (1.20, -.03)):                               # potatis med dill i skål
        skal_(m, x, z, y, .150, .085, "MuggBla")
        for lag, (n, R, h) in enumerate(((13, .108, .070), (9, .070, .092), (4, .030, .112))):      # små runda färskpotatisar
            for k in range(n):
                a, q, s = 2 * pi * k / n + lag * .4 + rng.uniform(-.12, .12), .0235 * rng.uniform(.82, 1.14), rng.uniform(1.02, 1.28)
                b = rng.uniform(0, 6)
                kropp(m, (x + R * sin(a), y + h + rng.uniform(-.004, .004), z + R * cos(a)), [(u * q, v * q * s) for u, v in ((.0006, -1.), (.55, -.84), (.90, -.44), (1., .0), (.92, .40), (.58, .82), (.0006, 1.))], "Farsk", (cos(b), rng.uniform(-.4, .4), sin(b)), (9, 6, 4), vrid=b)
        dill(m, x, y + .128, z, rng, 6, (.05, .05)), dill(m, x, y + .108, z, rng, 6, (.10, .10))
    for x, z in ((.42, .04), (-2.02, -.02)):                                # kannor med saft
        rund(m, x, z, kurva([(.058, y), (.074, y + .05), (.068, y + .13), (.044, y + .18), (.050, y + .215)], 4), "MuggVit")
        rund(m, x, z, [(.050, y + .215), (.047, y + .2165), (.044, y + .215), (.040, y + .17)], "MuggVit", V=[.97, 1, .97, .6]), rund(m, x, z, [(.040, y + .17), (.0004, y + .168)], "Saft")
        kn = kurva([(x + .046, y + .20, z), (x + .098, y + .185, z), (x + .104, y + .11, z), (x + .070, y + .07, z)], 4)
        for l in L01:
            G = []
            for j, p in enumerate(kn):
                d = (Vector(kn[min(j + 1, len(kn) - 1)]) - Vector(kn[max(j - 1, 0)])).normalized()
                s = Vector((0, 0, -1))
                u = d.cross(s)
                G.append([Vector(p) + s * (.0085 * cos(2 * pi * i / 9)) + u * (.0060 * sin(2 * pi * i / 9)) for i in range(10)])
            nat(m, G, "MuggVit", l, 1, None, lambda j, i: (.3 + .05 * i, .2 + .03 * j), True)
    buketten(m, -.40, y, 0, rng), buketten(m, 2.02, y, 0, rng)
    sillfat(m, -.80, y, .01, rng), sillfat(m, 1.62, y, -.02, rng)
    knackebrod(m, -1.55, y, .03, rng), knackebrod(m, .78, y, -.02, rng)
    jordgubbar(m, .05, y, -.01, rng)
    m.build()


# ---------------------------------------------------------------- brunnen
def brunn():
    F.VARV = (24, 14, 8)
    m = ny("Brunn")
    rng = random.Random(31)
    R, H = .62, .62
    for lag in range(4):                                                    # brunnskar av huggen gråsten
        y0, y1, n = -.30 + .23 * lag, -.30 + .23 * (lag + 1), 9
        for i in range(n):
            a = 2 * pi * (i + .5 * (lag % 2)) / n
            kluven(m, ((R - .02) * sin(a), (y0 + y1) / 2, (R - .02) * cos(a)), (.226, .122, .150), rng, rng.choice(("RestSten", "RestSten", "RestStenRod", "RestStenLjus")), ALL, vrid=a, lut=.07, tapp=.97)
    cylkol(m, R + .12, R + .12, -.9, H, 10, "concrete")
    m.lathe([(R - .02, -.9), (R - .02, H - .02)], "RabattJord", (18, 12, 8), lods=ALL, caps=True)
    TR = "BroTra"                                                           # trälock i två halvor med handtag
    b, br = .150, .80
    for i in range(10):
        x = -br * .93 + .1645 * i + .01
        d = math.sqrt(max(.02, br * br - x * x))
        n1 = len(m.f)
        m.box(x - .080, x + .080, H + .028, H + .062, -d + rng.uniform(-.008, .008), d + rng.uniform(-.008, .008), TR, ALL, None)
        langs(m, n1, (0, 0, 1), rng)
    for z in (-.36, .36):
        n1 = len(m.f)
        m.box(-.66, .66, H + .062, H + .092, z - .05, z + .05, TR, L01, None)
        langs(m, n1, (1, 0, 0), rng)
    m.box(-.68, .68, H, H + .062, -.68, .68, {"*": None}, col="wood")
    for sx in (-1, 1):
        ror(m, [(sx * .22, H + .064, .0), (sx * .22, H + .10, .02), (sx * .22, H + .10, .13), (sx * .22, H + .064, .15)], lambda t: .009, "TorgJarn", L01, (6, 4, 3))
    # pumpen: gjutjärnspelare med svängd handtagsarm och pip framåt
    G, z0, y0 = "KannGronJarn", -.12, H + .062
    svarv_vid(m, 0, z0, [[(.118, y0), (.118, y0 + .022)], [(.118, y0 + .022), (.070, y0 + .045)], [(.060, y0 + .045), (.054, y0 + .62)], rund_ring(.055, y0 + .62, .035, .014), [(.056, y0 + .655), (.066, y0 + .70), (.066, y0 + .86)],
                         rund_ring(.066, y0 + .86, .030, .012), kurva([(.070, y0 + .89), (.058, y0 + .93), (.026, y0 + .955), (.018, y0 + .985), (.001, y0 + .995)], 3)], G)
    ror(m, kurva([(0, y0 + .72, z0 + .05), (0, y0 + .735, z0 + .17), (0, y0 + .725, z0 + .28), (0, y0 + .66, z0 + .335), (0, y0 + .60, z0 + .34)], 4), lambda t: .034 - .007 * t, G, ALL, (10, 7, 4))
    svarv_vid(m, 0, z0 + .34, [rund_ring(.028, y0 + .592, .022, .008)], G, L0)
    ror(m, [(0, y0 + .93, z0), (0, y0 + 1.06, z0)], lambda t: .010, "TorgJarn", L01, (6, 4, 3))
    for sx in (-1, 1):
        m.box(sx * .017 - .005, sx * .017 + .005, y0 + .86, y0 + 1.08, z0 - .10, z0 - .062, G, L01, None)
    ror(m, kurva([(0, y0 + 1.05, z0 + .03), (0, y0 + 1.055, z0 - .09), (0, y0 + .99, z0 - .25), (0, y0 + .74, z0 - .40), (0, y0 + .46, z0 - .47), (0, y0 + .37, z0 - .53)], 4), lambda t: .017 - .004 * t, "TorgJarn", ALL, (8, 6, 4))
    kula(m, 0, y0 + .365, z0 - .535, .024, "TorgJarn", L01)
    lada(m, -.08, .08, y0, y0 + 1.0, z0 - .08, z0 + .08, "metal")
    # hink på locket framför pipen
    x, z = 0, z0 + .345
    svarv_vid(m, x, z, [[(.098, y0 + .032), (.100, y0 + .034), (.128, y0 + .27)], rund_ring(.128, y0 + .27, .012, .005), [(.126, y0 + .282), (.100, y0 + .06), (.001, y0 + .055)]], "HinkZink")
    ror(m, [(x + .130 * cos(t), y0 + .262 - .02 * sin(t), z + .130 * sin(t)) for t in (pi * i / 10 for i in range(11))], lambda t: .004, "TorgJarn", L01, (5, 4, 3))
    for i in range(5):                                                      # flata stenar att stå på
        a = (-.62 + .31 * i)
        kluven(m, (1.08 * sin(a), -.045, 1.08 * cos(a)), (.20 * rng.uniform(.85, 1.1), .075, .20 * rng.uniform(.8, 1.1)), rng, rng.choice(("RestSten", "RestStenLjus")), ALL, vrid=a, lut=.05)
    for i in range(13):
        a = .8 + (2 * pi - 1.6) * i / 12
        gras(m, ((R + .17) * sin(a), -.01, (R + .17) * cos(a)), rng.uniform(.14, .32), rng, ax=rng.random() < .3)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("stenar", stenar), ("milsten", milsten), ("langbord", langbord), ("brunn", brunn)):
        if not VAL or n in VAL:
            f()
    mo.spara()
