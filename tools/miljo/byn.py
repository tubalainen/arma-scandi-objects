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
from vaxtbas import gras, stjalk, prastkrage, smorblomma  # noqa: E402
from stadspark import lodrat, kluven, kloss  # noqa: E402
from torg2 import flytta  # noqa: E402
from kyrkogard import ny  # noqa: E402
FONT = {}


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
def tallrik(m, x, y, z, r=.115):
    svarv_vid(m, x, z, [[(r * .60, y), (r * .66, y + .003), (r, y + .018)], [(r, y + .018), (r * .995, y + .0215), (r * .97, y + .022)], [(r * .97, y + .022), (r * .70, y + .009), (r * .62, y + .006)], [(r * .62, y + .006), (.001, y + .0055)]], "Porslin", L01)


def mugg(m, x, y, z, rng, mat):
    svarv_vid(m, x, z, [[(.031, y), (.036, y + .006), (.038, y + .078)], [(.038, y + .078), (.035, y + .079), (.033, y + .030), (.001, y + .028)]], mat, L01)
    a = rng.uniform(0, 6.28)
    ror(m, [(x + (.036 + d) * sin(a), y + h, z + (.036 + d) * cos(a)) for d, h in ((0, .062), (.020, .058), (.024, .040), (.016, .022), (0, .018))], lambda t: .004, mat, L0, (5, 4, 3))


def langbord():
    F.VARV = (14, 8, 5)
    m = ny("Langbord")
    rng = random.Random(24)
    TR, L, BH = "BroTra", 2.40, .74
    n0 = len(m.f)
    for i in range(4):                                                      # skivan: fyra plankor
        z = -.33 + .22 * i
        m.box(-L + rng.uniform(0, .03), L - rng.uniform(0, .03), BH - .036, BH + rng.uniform(-.002, .002), z - .107, z + .107, TR, col=None)
    m.box(-L, L, BH - .036, BH, -.44, .44, {"*": None}, col="wood")
    for x in (-1.85, 0, 1.85):                                              # bockar
        m.box(x - .045, x + .045, BH - .115, BH - .036, -.36, .36, TR, col=None)
        for sz in (-1, 1):
            for sx in (-1, 1):
                m.beam((x + sx * .03, BH - .08, sz * .26), (x + sx * .15, -.45, sz * .41), .052, .040, TR, ALL, "wood" if sx > 0 else None)
        m.box(x - .022, x + .022, .27, .34, -.36, .36, TR, L01, None)
    for sz in (-1, 1):                                                      # bänkar
        for k in (0, 1):
            c = sz * (.80 + .135 * (k - .5))
            m.box(-L + .05 + rng.uniform(0, .03), L - .05 - rng.uniform(0, .03), .415, .450, c - .064, c + .064, TR, col=None)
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
            for d, b in ((-.150, .008), (.148, .006)):
                m.box(x + sz * d - b, x + sz * d + b, y, y + .003, sz * .285 - .09, sz * .285 + .09, "BestickMatt", L0, None)
    for x, z in ((-1.18, .02), (1.20, -.03)):                               # potatis med dill i skål
        svarv_vid(m, x, z, [kurva([(.06, y), (.115, y + .035), (.150, y + .085)], 3), [(.150, y + .085), (.143, y + .087)], [(.143, y + .087), (.10, y + .045), (.001, y + .040)]], "MuggBla", L01)
        for k in range(15):
            a, r = k * 2.4, .098 * (k / 15) ** .5
            knol(m, (x + r * sin(a), y + .088 + .030 * (1 - k / 15), z + r * cos(a)), (.027, .021, .023), rng, rng.choice(("Potatis", "Potatis", "PotatisMork")), L01, ((7, 5), (5, 3), (4, 3)), .10, a)
    for x, z in ((.42, .04), (-2.02, -.02)):                                # kannor med saft
        svarv_vid(m, x, z, [kurva([(.058, y), (.074, y + .05), (.068, y + .13), (.044, y + .18), (.050, y + .215)], 3), [(.050, y + .215), (.044, y + .214), (.040, y + .17), (.001, y + .165)]], "MuggVit", L01)
        ror(m, kurva([(x + .046, y + .20, z), (x + .098, y + .185, z), (x + .104, y + .11, z), (x + .070, y + .07, z)], 3), lambda t: .0065, "MuggVit", L01, (6, 4, 3))
    for x in (-.40, 2.02):                                                  # björklöv och ängsblommor i glasburk
        svarv_vid(m, x, 0, [[(.040, y), (.043, y + .008), (.043, y + .105), (.036, y + .125)], [(.036, y + .125), (.033, y + .124), (.001, y + .100)]], "MuggBla", L01)
        for k in range(9):
            a, h, r = k * 2.4, rng.uniform(.13, .24), rng.uniform(.03, .11)
            p1 = (x + r * sin(a), y + .11 + h, r * cos(a))
            stjalk(m, (x + .012 * sin(a), y + .10, .012 * cos(a)), p1, .004, (0., .10))
            ax_ = Vector((.5 * sin(a) * r / .11, 1, .5 * cos(a) * r / .11)).normalized()
            (prastkrage if k % 3 else smorblomma)(m, p1, ax_, rng, .10)
        for k in range(6):
            a = k * 1.05 + .4
            gras(m, (x + .015 * sin(a), y + .10, .015 * cos(a)), rng.uniform(.11, .17), rng)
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
        m.box(x - .080, x + .080, H + .028, H + .062, -d + rng.uniform(-.008, .008), d + rng.uniform(-.008, .008), TR, ALL, None)
    for z in (-.36, .36):
        m.box(-.66, .66, H + .062, H + .092, z - .05, z + .05, TR, L01, None)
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
