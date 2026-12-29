r"""Torget i etapp 2: torgstånd med varor, torgklocka på stolpe, cykelställ med cyklar.

    blender.exe -b --factory-startup --python tools\miljo\torg2.py -- <fbx-mapp> <mats.json> <ut_torg2.json> [namn...]
Origo i marknivå, framsidan mot +Z. Ben och stolpar går djupt så att de täcker lutande mark."""
import bpy, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fontan as F  # noqa: E402
from fontan import M, ALL, L0, L01, TILE, sin, cos, pi, Vector, kurva, ror, svarv, yta, cylkol, mo  # noqa: E402
from torget import kula, svarv_vid, kantig, lada, rund_ring  # noqa: E402
from vaxter import knol  # noqa: E402
from stadspark import lodrat, kloss  # noqa: E402
L12, L2 = (1, 2), (2,)
TR, TRL, ST = "TorgTra", "LadTra", "TorgZink"


def flytta(m, n0, c, lut=0., vrid=0.):
    """Ytorna från n0 lutas kring x (framkanten ned) och flyttas till c."""
    a, b = (cos(lut), sin(lut)), (cos(vrid), sin(vrid))

    def T(p, o=(0, 0, 0)):
        x, y, z = p
        y, z = y * a[0] - z * a[1], y * a[1] + z * a[0]
        x, z = x * b[0] + z * b[1], -x * b[1] + z * b[0]
        return x + o[0], y + o[1], z + o[2]
    for i in range(n0, len(m.f)):
        P, uv, n, mat, lods, sm = m.f[i]
        m.f[i] = ([T(p, c) for p in P], uv, T(n), mat, lods, [T(q) for q in sm] if sm else sm)


def delat(m, n0):
    """Delar fyrhörningar i trianglar längs samma diagonal på båda sidor av tunn väv. Annars delar motorn dem olika och insidan sticker ut genom utsidan."""
    ut = []
    for f in m.f[n0:]:
        P, uv, n, mat, lods, sm = f
        if len(P) != 4:
            ut.append(f)
            continue
        k = min(range(4), key=lambda i: P[i])
        for t in ((k, (k + 1) % 4, (k + 2) % 4), (k, (k + 2) % 4, (k + 3) % 4)):
            ut.append(([P[i] for i in t], [uv[i] for i in t], n, mat, lods, [sm[i] for i in t] if sm else sm))
    m.f[n0:] = ut


def text(m, s, stl, c, mat, lods=L0, lut=0.):
    """Text som plan yta, rakt mot +Z, mitten i c."""
    bpy.ops.object.text_add()
    o = bpy.context.object
    o.data.body, o.data.size, o.data.align_x, o.data.align_y, o.data.resolution_u = s, stl, "CENTER", "CENTER", 1
    bpy.ops.object.convert(target="MESH")
    o, n0 = bpy.context.object, len(m.f)
    for p in o.data.polygons:
        P = [tuple(o.data.vertices[i].co) for i in p.vertices]
        if p.normal.z < 0:
            P = P[::-1]
        m.face([(-x, y, 0) for x, y, _ in P][::-1], [(x / TILE, y / TILE) for x, y, _ in P][::-1], (0, 0, 1), mat, lods)      # +x ligger till vänster framifrån i spelet
    bpy.data.objects.remove(o)
    flytta(m, n0, c, lut)


# ---------------------------------------------------------------- torgståndet
B, D, BORD = 2.60, 1.24, .80                                                # bredd, djup, bordets höjd
FRAM, BAK = .62, -.62


def tak(m):
    """Randig väv över ett sadeltak: hänger lite mellan rören, med uddad kappa runt om."""
    rng = random.Random(5)
    XV, YN, ZN, YF, YB, ZF, ZB = B / 2 + .10, 2.62, -.02, 2.16, 2.16, .98, -.86
    fas = [rng.uniform(0, 6) for _ in range(6)]

    def P(x, s):
        """s: -1 bakre takfot, 0 nock, 1 främre takfot."""
        t = abs(s)
        z = ZN + t * ((ZF if s > 0 else ZB) - ZN)
        y = YN + t * ((YF if s > 0 else YB) - YN)
        u = x / XV
        ror_ = 1 - math.exp(-((abs(x) - (B / 2 - .02)) / .16) ** 2)         # väven ligger an mot gavelrören och hänger emellan
        y -= (.052 * sin(pi * t) * (1 - .25 * abs(sin(pi * u))) + .018 * sin(pi * min(1, abs(u))) * (1 - t * .3)) * ror_
        y += .006 * sin(x * 7 + fas[0]) * sin(z * 8 + fas[1]) + .003 * sin(x * 17 + fas[2] + 4 * z)
        return x, y, z
    N, n0 = 14, len(m.f)                                                    # ränder
    for l in ALL:
        nx, nz = ((3, 7), (2, 4), (1, 2))[l]
        for k in range(N):
            a, b = -XV + 2 * XV * k / N, -XV + 2 * XV * (k + 1) / N
            mat = "DukGron" if k % 2 == 0 else "DukVit"
            X = [a + (b - a) * i / nx for i in range(nx + 1)]
            for sg in (1, -1):
                Z = [sg * j / nz for j in range(nz + 1)]
                G = [[P(x, s) for x in X] for s in Z]
                yta(m, G, mat, l, sg, False)
                yta(m, [[(x, y - .004, z) for x, y, z in r] for r in G], mat, l, -sg, False)
            for s, ut in ((1, 1), (-1, -1)):                                # kappan: rundad udde per rand
                nu = (6, 3, 1)[l]
                XK = [a + (b - a) * i / nu for i in range(nu + 1)]
                G = [[(x, P(x, s)[1] - h * (.150 + .050 * sin(pi * i / nu if nu > 1 else pi / 2)), P(x, s)[2] + ut * (.004 + .018 * h * sin(x * 9 + fas[3]))) for i, x in enumerate(XK)] for h in (0, .5, 1)]
                yta(m, G, mat, l, ut, False)
                yta(m, [[(x, y, z - ut * .004) for x, y, z in r] for r in G], mat, l, -ut, False)
        for sx in (-1, 1):                                                  # gavelkappor, helt gröna
            S = [i / (4 * nz) * 2 - 1 for i in range(4 * nz + 1)]
            G = [[(sx * (XV + .003 + .012 * h * sin(s * 9)), P(sx * XV, s)[1] - h * (.150 + .050 * abs(sin(pi * s * 4))), P(sx * XV, s)[2]) for s in S] for h in (0, .5, 1)]
            yta(m, G, "DukGron", l, -sx, False)
            yta(m, [[(x - sx * .004, y, z) for x, y, z in r] for r in G], "DukGron", l, sx, False)
    delat(m, n0)
    m.col.append(tak_kol(XV, YN, YF, ZN, ZF, 1))
    m.col.append(tak_kol(XV, YN, YB, ZN, ZB, -1))


def tak_kol(X, YN, YF, ZN, ZF, sg):
    P = [[(x, y, z) for z, y in ((ZN, YN - .05), (ZF, YF - .05), (ZF, YF), (ZN, YN))] for x in (-X, X)]
    return [P[0], P[1]] + [[P[0][i], P[0][(i + 1) % 4], P[1][(i + 1) % 4], P[1][i]] for i in range(4)], F.mid(P[0] + P[1]), mo.GM["wood"]


def stand_stomme(m):
    F.VARV = (12, 8, 5)
    rng = random.Random(9)
    X = B / 2 - .02
    for sx in (-1, 1):                                                      # rörstolpar med fotplatta
        for z, y in ((.86, 2.17), (-.74, 2.17)):
            svarv_vid(m, sx * X, z, [[(.019, -.55), (.019, y)]], ST)
            kloss(m, (sx * X, z), 0, .055, -.012, .008, .055, ST, L01)
            lada(m, sx * X - .025, sx * X + .025, -.55, y, z - .025, z + .025, "metal")
        ror(m, [(sx * X, 2.155, .90), (sx * X, 2.385, .43), (sx * X, 2.60, -.02)], lambda t: .015, ST, ALL, (8, 6, 4))
        ror(m, [(sx * X, 2.155, -.78), (sx * X, 2.385, -.40), (sx * X, 2.60, -.02)], lambda t: .015, ST, ALL, (8, 6, 4))
        ror(m, [(sx * X, 1.98, .86), (sx * X, 1.98, .06), (sx * X, 1.98, -.74)], lambda t: .012, ST, L01, (8, 6, 4))
    for z, y in ((.86, 2.145), (-.74, 2.145), (-.02, 2.575)):
        ror(m, [(-X, y, z), (0, y - .006, z), (X, y, z)], lambda t: .015, ST, ALL, (8, 6, 4))
    n0 = len(m.f)
    for sx in (-1, 0, 1):                                                   # bockar
        for sz in (-1, 1):
            m.beam((sx * 1.08, -.45, sz * (.50 + .12)), (sx * 1.08, BORD - .10, sz * .30), .045, .070, TR, ALL, None)
        m.beam((sx * 1.08, .30, -.47), (sx * 1.08, .30, .47), .022, .070, TR, L01, None)
        m.box(sx * 1.08 - .03, sx * 1.08 + .03, BORD - .115, BORD - .028, -.56, .56, TR, col=None)
    lodrat(m, n0, (TR,))
    for i in range(8):                                                      # bordsskivan: brädor
        z0 = BAK + i * D / 8
        m.box(-B / 2 + .06 + rng.uniform(-.012, .012), B / 2 - .06 + rng.uniform(-.012, .012), BORD - .028, BORD + rng.uniform(-.0015, .0015), z0 + .003, z0 + D / 8 - .003, TR, L01, None)
    m.box(-B / 2 + .06, B / 2 - .06, BORD - .028, BORD - .002, BAK, FRAM, TR, L2, None)
    lada(m, -B / 2 + .06, B / 2 - .06, BORD - .10, BORD, BAK, FRAM, "wood")
    for sx in (-1, 0, 1):
        lada(m, sx * 1.08 - .035, sx * 1.08 + .035, -.45, BORD - .10, -.52, .52, "wood")


LB, LD, LH = .285, .185, .135                                               # lådans halva bredd, halva djup, höjd


def ladan(m, c, lut, vara, rng):
    """En spjällåda med varor. c = mitt på bottens undersida."""
    n0 = len(m.f)
    for sz in (-1, 1):
        for k in range(2):
            y = .008 + k * .066
            m.box(-LB, LB, y, y + .056, sz * LD - .005, sz * LD + .005, TRL, L01, None)
    for sx in (-1, 1):
        m.box(sx * LB - .005, sx * LB + .005, .004, LH - .004, -LD + .006, LD - .006, TRL, L01, None)
        for sz in (-1, 1):
            m.box(sx * (LB - .018) - .011, sx * (LB - .018) + .011, 0, LH + .012, sz * (LD - .018) - .011, sz * (LD - .018) + .011, TRL, L01, None)
    for sz in (-1, 1):
        m.box(-LB, LB, .004, LH, sz * LD - .005, sz * LD + .005, TRL, L2, None)
    for sx in (-1, 1):
        m.box(sx * LB - .005, sx * LB + .005, .004, LH, -LD + .006, LD - .006, TRL, L2, None)
    m.box(-LB + .006, LB - .006, .002, .010, -LD + .006, LD - .006, TRL, L01, None)
    topp = .098
    m.box(-LB + .007, LB - .007, .012, topp, -LD + .007, LD - .007, vara["botten"], ALL, None)      # fyllning, syns mellan varorna
    vara["f"](m, rng, topp)
    flytta(m, n0, c, lut)


def runda(mats, R, nx, nz, platt=.92, hog=.0, skaft=None, oj=.05):
    def f(m, rng, y):
        for lager in range(2):
            for j in range(nz - lager):
                for i in range(nx - lager):
                    if lager and rng.random() < .35:
                        continue
                    x = -LB + .01 + (2 * LB - .02) * (i + .5 + .5 * lager + rng.uniform(-.10, .10)) / nx
                    z = -LD + .01 + (2 * LD - .02) * (j + .5 + .5 * lager + rng.uniform(-.10, .10)) / nz
                    r = R * rng.uniform(.90, 1.08)
                    yy = y + r * .35 + lager * R * 1.25
                    knol(m, (x, yy, z), (r, r * platt, r), rng, rng.choice(mats), L01, ((9, 6), (6, 4), (5, 3)), oj, rng.uniform(0, 6))
                    if skaft and lager:
                        ror(m, [(x, yy + r * .7, z), (x + .004, yy + r * 1.05, z), (x + .010, yy + r * 1.35, z + .003)], lambda t: .0018, skaft, L0, (4, 3, 3))
        for i in range(4):                                                  # på håll: några större klumpar
            knol(m, (-LB + (2 * LB) * (i + .5) / 4, y + .01, 0), (LB / 4, R * 1.3, LD * .85), rng, mats[i % len(mats)], L2, ((6, 4), (6, 4), (5, 3)), oj, 0)
    return f


def avlanga(mats, R, L, n, blast=None, smal=.25):
    """Morötter och gurkor: ligger tvärs lådan, i två lager."""
    def f(m, rng, y):
        for lager in range(2):
            for i in range(n - lager):
                x = -LB + .02 + (2 * LB - .04) * (i + .5 + .5 * lager) / n + rng.uniform(-.006, .006)
                a, l, r = rng.uniform(-.10, .10), L * rng.uniform(.88, 1.06), R * rng.uniform(.85, 1.1)
                yy = y + r * .3 + lager * R * 1.45
                V = [(x + a * t * l, yy + rng.uniform(-.001, .001), -l / 2 + l * t) for t in (0, .03, .10, .30, .55, .80, .95, 1.)]
                prof = lambda t, r=r: r * min(1, (t / .06 + .02) ** .5 if t < .06 else 1) * (1 - (1 - smal) * max(0, (t - .15) / .85) ** 1.3) * (1 if t < .97 else .4)
                ror(m, V, prof, rng.choice(mats), L01, (8, 5, 3))
                if blast:
                    for _ in range(5):
                        b = rng.uniform(-.5, .5)
                        ror(m, [(x, yy, -l / 2 + .004), (x + b * .03, yy + .014, -l / 2 - .03), (x + b * .07, yy + .010 + .02 * rng.random(), -l / 2 - .065)], lambda t: .0045 * (1 - .5 * t), blast, L01, (4, 3, 3), .4)
        m.box(-LB + .02, LB - .02, y, y + R * 1.6, -L / 2, L / 2, mats[0], L2, None)
    return f


def kalhuvud(m, rng, y):
    for i, (x, z) in enumerate([(-.19, -.08), (0, -.09), (.19, -.075), (-.185, .09), (.005, .085), (.19, .09)]):
        r = .092 * rng.uniform(.92, 1.05)
        knol(m, (x, y + .05, z), (r, r * .86, r), rng, "KalLjus", ALL, ((12, 8), (8, 5), (5, 3)), .05, rng.uniform(0, 6))
        for k in range(5):                                                  # ytterblad
            a0 = 2 * pi * k / 5 + rng.uniform(-.2, .2)
            for l in L01:
                nu, nv = ((6, 4), (4, 2))[l]
                G = []
                for j in range(nv + 1):
                    v = pi * (.80 - .62 * j / nv)
                    rr = r * (1.05 + .13 * (j / nv) ** 2)
                    rad = []
                    for q in range(nu + 1):
                        s = q / nu * 2 - 1
                        a = a0 + s * .80 * (1 - .60 * (j / nv) ** 3)
                        w = rr * (1 + .035 * sin(s * 9 + k) * (j / nv) - .012 * (abs(s) < .12) + .010 * cos(s * 16) * (1 - j / nv))
                        rad.append((x + sin(v) * sin(a) * w, y + .05 + cos(v) * .86 * w, z + sin(v) * cos(a) * w))
                    G.append(rad)
                n1 = len(m.f)
                yta(m, G, "KalBlad", l, -1, False)
                yta(m, [[(x + (px - x) * .985, py, z + (pz - z) * .985) for px, py, pz in rd] for rd in G], "KalBlad", l, 1, False)
                delat(m, n1)


VAROR = {"apple": dict(botten="ApplRod", f=runda(("ApplRod", "ApplRod", "ApplGul"), .037, 7, 5, skaft="GardVidja")),
         "potatis": dict(botten="RabattJord", f=runda(("Potatis", "Potatis", "PotatisMork"), .034, 8, 5, .74, oj=.22)),
         "tomat": dict(botten="Tomat", f=runda(("Tomat",), .032, 8, 5, .82)),
         "paron": dict(botten="ApplGul", f=runda(("ApplGul", "ApplGul", "KalLjus"), .035, 7, 5, 1.15, skaft="GardVidja", oj=.12)),
         "lok": dict(botten="Lok", f=runda(("Lok", "Lok", "LokMork"), .034, 8, 5, .88, skaft="LokMork")),
         "morot": dict(botten="LadTra", f=avlanga(("Morot", "Morot", "MorotLjus"), .0155, .25, 15, "KalMork", .22)),
         "gurka": dict(botten="KalMork", f=avlanga(("KalMork",), .023, .31, 11, None, .85)), "kal": dict(botten="KalMork", f=kalhuvud)}


def pris(m, x, y, z, rubrik, kr):
    """Svart prisskylt på en pinne, lutad lite bakåt."""
    n0 = len(m.f)
    m.box(-.075, .075, 0, .10, -.004, .004, "GriffelSvart", ALL, None)
    for a, b, c, d in ((-.081, .081, .099, .107), (-.081, .081, -.007, .001), (-.081, -.074, 0, .10), (.074, .081, 0, .10)):
        m.box(a, b, c, d, -.006, .006, TRL, L01, None)
    m.box(-.005, .005, -.10, .0, -.003, .003, TRL, L01, None)
    text(m, rubrik, .027, (0, .074, .0047), "KritVit")
    text(m, kr, .050, (0, .032, .0047), "KritVit")
    flytta(m, n0, (x, y, z), -.18)


def torgstand():
    m = M("Torgstand_Tomt")
    stand_stomme(m), tak(m)
    m.build()
    m = M("Torgstand")
    stand_stomme(m), tak(m)
    rng = random.Random(31)
    RAD = [("potatis", "Potatis", "15:-"), ("morot", "Morötter", "20:-"), ("lok", "Gul lök", "18:-"), ("kal", "Vitkål", "25:-")], [("apple", "Äpplen", "30:-"), ("tomat", "Tomater", "35:-"), ("gurka", "Gurka", "15:-"), ("paron", "Päron", "32:-")]
    for rad, (zc, yc, lut) in enumerate(((.375, BORD + .004, .16), (-.045, BORD + .13, .20))):
        for i in range(4):
            x = 1.5 * .595 - i * .595 + rng.uniform(-.008, .008)
            v, rub, kr = RAD[rad][i]
            ladan(m, (x, yc + LD * sin(lut), zc), lut, VAROR[v], rng)
            pris(m, x + .10, yc + LD * sin(lut) * 2 + LH + .055, zc - LD + .004, rub, kr)
    for x in (-1.15, -.38, .38, 1.15):                                      # upphöjning under bakre raden
        m.box(x - .02, x + .02, BORD, BORD + .125, -.23, .13, TR, L01, None)
    m.box(-1.19, 1.19, BORD + .105, BORD + .128, -.235, -.165, TR, ALL, None)
    m.box(-1.19, 1.19, BORD + .105, BORD + .128, .065, .135, TR, ALL, None)
    lada(m, -1.18, 1.18, BORD, BORD + .20, .17, .57, "wood")
    lada(m, -1.18, 1.18, BORD, BORD + .34, -.25, .15, "wood")
    # vågen på bordets baksida
    F.VARV = (24, 14, 8)
    vx, vz = -.78, -.43
    m.box(vx - .12, vx + .12, BORD, BORD + .085, vz - .11, vz + .11, "VagGron", ALL, "metal")
    m.box(vx - .10, vx + .10, BORD + .085, BORD + .235, vz - .025, vz + .025, "VagGron", ALL, None)
    svarv_vid(m, vx, vz, [[(.015, BORD + .235), (.015, BORD + .262)], kurva([(1e-5, BORD + .262), (.09, BORD + .264), (.135, BORD + .275), (.145, BORD + .292)], 3)], ST, ALL)
    svarv_vid(m, vx, vz, [kurva([(.145, BORD + .292), (.133, BORD + .279), (.09, BORD + .268), (1e-5, BORD + .266)], 3)], ST, ALL)
    # hopvikta papperskassar och en trave tomlådor bakom ståndet
    for k in range(6):
        m.box(.42 + .003 * (k % 2), .70 + .004 * (k % 3), BORD + .004 * k, BORD + .004 * k + .0032, -.56 + .004 * (k % 2), -.32, "Papper", L01, None)
    for k in range(3):
        n0 = len(m.f)
        for sz in (-1, 1):
            for q in range(2):
                m.box(-LB, LB, .008 + q * .066, .064 + q * .066, sz * LD - .005, sz * LD + .005, TRL, L01, None)
        for sx in (-1, 1):
            m.box(sx * LB - .005, sx * LB + .005, .004, LH - .004, -LD + .006, LD - .006, TRL, L01, None)
            for sz in (-1, 1):
                m.box(sx * (LB - .018) - .011, sx * (LB - .018) + .011, 0, LH, sz * (LD - .018) - .011, sz * (LD - .018) + .011, TRL, L01, None)
        m.box(-LB + .006, LB - .006, .002, .010, -LD + .006, LD - .006, TRL, L01, None)
        m.box(-LB, LB, 0, LH, -LD, LD, TRL, L2, None)
        flytta(m, n0, (.72, .004 + k * (LH + .003), -.98), 0, (.05, -.09, .12)[k])
    lada(m, .42, 1.02, -.10, .42, -1.18, -.78, "wood")
    m.build()


# ---------------------------------------------------------------- torgklockan
def klocka():
    F.VARV = (32, 20, 10)
    m = M("Torgklocka")
    J, K, V = "TorgJarn", "TorgJarnKant", "KlockVit"
    kantig(m, 0, 0, [(.27, -.95), (.27, .05), (.255, .07), (.22, .075)], 8, J, vrid=pi / 8)
    kantig(m, 0, 0, [(.205, .075), (.200, .12), (.170, .15), (.160, .62), (.185, .65), (.185, .69), (.150, .72)], 8, J, vrid=pi / 8)
    for k in range(8):                                                      # infällda speglar på sockelns sidor
        a = pi / 4 * k
        n0 = len(m.f)
        for x0, x1, y0, y1 in ((-.042, -.034, .20, .57), (.034, .042, .20, .57), (-.042, .042, .20, .208), (-.042, .042, .562, .57)):
            m.box(x0, x1, y0, y1, .148, .158, K, L0, None)
        flytta(m, n0, (0, 0, 0), 0, a)
    svarv(m, [rund_ring(.118, .715, .045, .026)], K)
    ra = lambda a, r, y, t: (r * (1 - .10 * abs(sin(6 * a)) ** 2 * min(1, max(0, (y - .82) / .04)) * min(1, max(0, (2.62 - y) / .04))), y)
    svarv(m, [[(.100 - .030 * i / 8, .755 + 1.92 * i / 8) for i in range(9)]], J, ra)
    svarv(m, [rund_ring(.084, 1.62, .034, .012)], K, lods=L01)
    svarv(m, [rund_ring(.068, 2.665, .034, .026)], K)
    svarv(m, [kurva([(.066, 2.70), (.080, 2.76), (.070, 2.84), (.050, 2.90), (.048, 2.97), (.085, 3.02), (.110, 3.045)], 3)], J)
    cylkol(m, .26, .24, -.95, .08, 8, "metal"), cylkol(m, .20, .17, .08, .72, 8, "metal"), cylkol(m, .10, .075, .72, 3.03, 8, "metal")
    YC, R, T = 3.47, .43, .135
    for sg in (-1, 1):                                                      # två tavlor
        for l in ALL:
            n = (48, 28, 14)[l]
            ring = lambda r, z: [(r * sin(2 * pi * i / n), YC + r * cos(2 * pi * i / n), sg * z) for i in range(n)]
            for (r0, z0), (r1, z1) in (((R + .020, 0), (R + .020, T)), ((R + .020, T), (R + .012, T + .022)), ((R + .012, T + .022), (R - .020, T + .022)), ((R - .020, T + .022), (R - .026, T))):
                yta(m, [ring(r0, z0), ring(r1, z1)], J if r1 > R + .015 else K, l, sg)
            P = ring(R - .02, T + .001)
            P = P if sg > 0 else P[::-1]
            m.face(P, [(p[0] / TILE, p[1] / TILE) for p in P], (0, 0, sg), V, (l,))
        n0 = len(m.f)
        for k in range(60):
            tim = k % 5 == 0
            a = -2 * pi * k / 60
            b, r0, r1 = (.013 if k % 15 else .019, .295, .388) if tim else (.0035, .368, .388)
            U, W = Vector((cos(a), -sin(a), 0)), Vector((sin(a), cos(a), 0))
            Q = [W * r0 - U * b, W * r0 + U * b, W * r1 + U * b, W * r1 - U * b]
            m.face([(q.x, YC + q.y, T + .003) for q in Q][::-1], [(q.x, q.y) for q in Q][::-1], (0, 0, 1), J, ALL if tim else L01)
        for v, r0, r1, b0, b1, z in ((-2 * pi * (10 + 9 / 60) / 12, -.06, .235, .017, .011, .010), (-2 * pi * 9 / 60, -.075, .345, .012, .006, .016)):      # nio minuter över tio
            U, W = Vector((cos(v), -sin(v), 0)), Vector((sin(v), cos(v), 0))
            Q = [W * r0 - U * b0, W * r0 + U * b0, W * r1 + U * b1, W * r1 - U * b1]
            A = [[(q.x, YC + q.y, T + z + d) for q in Q] for d in (0, .004)]
            m.solid([A[0], A[1]] + [[A[0][i], A[0][(i + 1) % 4], A[1][(i + 1) % 4], A[1][i]] for i in range(4)], J, ALL, None)
        q = [(.022 * sin(2 * pi * i / 12), YC + .022 * cos(2 * pi * i / 12), T + .021) for i in range(12)]
        m.face(q[::-1], [(p[0], p[1]) for p in q][::-1], (0, 0, 1), K, L01)
        if sg < 0:
            flytta(m, n0, (0, 0, 0), 0, pi)
    m.solid([[(x, y, z) for x, y in [(R * sin(2 * pi * i / 12), YC + R * cos(2 * pi * i / 12)) for i in range(12)]] for z in (-T, T)]
            + [[(R * sin(2 * pi * a / 12), YC + R * cos(2 * pi * a / 12), z) for a, z in ((i, -T), (i + 1, -T), (i + 1, T), (i, T))] for i in range(12)], {"*": None}, col="metal")
    m.box(-.11, .11, 3.035, 3.065, -.10, .10, J, col=None)
    svarv(m, [kurva([(.075, YC + R + .012), (.070, YC + R + .045), (.035, YC + R + .075), (.030, YC + R + .10), (.046, YC + R + .125), (.046, YC + R + .15), (.020, YC + R + .19), (.008, YC + R + .27), (1e-5, YC + R + .30)], 3)], J)
    for sx in (-1, 1):                                                      # snirklar under klockhuset
        for cx, cy, r0, s0, varv, sg in ((.165, 2.965, .070, 1.0, 1.35, -1),):
            W = [(sx * (cx + r0 * (1 - .75 * t) * cos(pi * s0 + sg * 2 * pi * varv * t)), cy + r0 * (1 - .75 * t) * sin(pi * s0 + sg * 2 * pi * varv * t), 0) for t in (k / 24 for k in range(25))]
            ror(m, W, lambda t: .010 - .003 * t, J, L01, (8, 5, 4))
        ror(m, [(sx * .055, 2.80, 0), (sx * .13, 2.86, 0), (sx * .235, 2.96, 0), (sx * .285, 3.10, 0)], lambda t: .012, J, ALL, (8, 5, 4))
    m.build()


# ---------------------------------------------------------------- cykelstället
NC, DELN = 6, .42


def stallet(m):
    F.VARV = (10, 7, 4)
    XH = NC * DELN / 2 + .02
    for z, y in ((.40, .07), (-.12, .07), (-.12, .47)):                     # längsgående rör
        ror(m, [(-XH, y, z), (0, y, z), (XH, y, z)], lambda t: .021, ST, ALL, (10, 7, 4))
        lada(m, -XH, XH, y - .021, y + .021, z - .021, z + .021, "metal")
    for sx in (-1, 1):
        for z, h in ((.40, .07), (-.12, .47)):
            svarv_vid(m, sx * XH, z, [[(.021, -.50), (.021, h)], [(.021, h), (.017, h + .012), (1e-5, h + .016)]], ST)
            svarv_vid(m, sx * XH, z, [[(.060, .002), (.060, .012), (.02, .014)]], ST, L01)
        ror(m, [(sx * XH, .07, .40), (sx * XH, .07, .14), (sx * XH, .07, -.12)], lambda t: .017, ST, L01, (8, 6, 4))
        lada(m, sx * XH - .022, sx * XH + .022, -.50, .47, -.14, -.10, "metal")
    for i in range(NC):
        x = -XH + .02 + DELN * (i + .5)
        for s in (-1, 1):                                                   # två byglar som håller hjulet
            ror(m, kurva([(x + s * .032, .07, .40), (x + s * .032, .22, .36), (x + s * .034, .40, .20), (x + s * .036, .50, .02), (x + s * .036, .47, -.12)], 3), lambda t: .0065, ST, ALL, (6, 5, 3))


def cykel(m, x0, lack, rng, dam=True, korg=False, z0=.80, lut=0.):
    """En vardagscykel med framhjulet i stället (mot -Z). f = framåt, y = upp, s = åt sidan."""
    n0 = len(m.f)
    RH, FA = .335, 1.07
    Q = lambda f, y, s=0.: (s, y, -f)
    KR, GU = "CykelKrom", "CykelGummi"
    ny = (28, 18, 10)
    for fa in (0, FA):
        for l in ALL:
            n, k = ny[l], (7, 5, 3)[l]
            for r, rr, mat in ((RH, .0175, GU), (RH - .024, .0105, KR)):
                G = [[Q(fa + sin(2 * pi * j / n) * (r + rr * cos(2 * pi * i / k)), RH + .0175 + cos(2 * pi * j / n) * (r + rr * cos(2 * pi * i / k)), rr * 1.05 * sin(2 * pi * i / k)) for i in range(k)] for j in range(n + 1)]
                if l < 2 or mat == GU:
                    yta(m, G, mat, l, -1)
        for i in range(28):                                                 # ekrar
            a, s = 2 * pi * i / 28, .026 * (-1) ** i
            b = a + .55 * (-1) ** (i // 2)
            A, B_ = Q(fa + .020 * sin(b), RH + .0175 + .020 * cos(b), s), Q(fa + .305 * sin(a), RH + .0175 + .305 * cos(a), 0)
            ror(m, [A, B_], lambda t: .0014, KR, L0, (3, 3, 3))
        ror(m, [Q(fa, RH + .0175, -.055), Q(fa, RH + .0175, .055)], lambda t: .015, KR, L01, (8, 5, 3))
    NAV = RH + .0175
    ST_, SA, SH, H0, H1 = (.46, .285), (.315, .72), (.275, .86), (.845, .68), (.800, .865)
    BT = lambda p, q, r, mat=lack, lods=ALL, s0=0., s1=0.: ror(m, [Q(*p, s0), Q((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (s0 + s1) / 2), Q(*q, s1)], lambda t: r, mat, lods, (9, 6, 4))
    BT(ST_, SA, .0150), BT(SA, SH, .0125, KR), BT(H0, H1, .0185)
    if dam:                                                                 # låg ram: två rör i mjuk båge
        ror(m, kurva([Q(*ST_), Q(.60, .36), Q(.75, .53), Q(*H0)], 4), lambda t: .0165, lack, ALL, (9, 6, 4))
        ror(m, kurva([Q(.39, .50), Q(.56, .50), Q(.72, .64), Q(.815, .80)], 4), lambda t: .0135, lack, ALL, (9, 6, 4))
    else:
        BT(ST_, H0, .0165), BT((.322, .705), (.812, .80), .0145)
    for s in (-1, 1):
        BT(ST_, (0, NAV), .009, s0=s * .030, s1=s * .058), BT((.325, .69), (0, NAV), .007, s0=s * .018, s1=s * .058)
        ror(m, kurva([Q(.862, .655, s * .030), Q(.905, .52, s * .042), Q(FA, NAV, s * .050)], 3), lambda t: .011 - .003 * t, lack, ALL, (8, 5, 4))
        ror(m, [Q(0, NAV, s * .062), Q(-.10, .60, s * .066), Q(-.14, .742, s * .066)], lambda t: .0045, KR, L01, (5, 4, 3))
    ror(m, [Q(.862, .655, -.034), Q(.862, .655, .034)], lambda t: .013, lack, L01, (7, 5, 4))
    # styret
    BT(H1, (.782, .985), .0110, KR)
    ror(m, kurva([Q(.60, .985, -.285), Q(.70, 1.000, -.265), Q(.80, 1.000, -.12), Q(.785, .985, 0), Q(.80, 1.000, .12), Q(.70, 1.000, .265), Q(.60, .985, .285)], 4), lambda t: .0110, KR, ALL, (8, 5, 4))
    for s in (-1, 1):
        ror(m, [Q(.585, .982, s * .287), Q(.64, .991, s * .278), Q(.70, 1.000, s * .265)], lambda t: .0160, GU, ALL, (8, 5, 4))
    kula(m, *Q(.72, 1.020, -.225), .022, KR, L0, .8)
    m.lathe([(.010, -.985), (.040, -.985), (.043, -.975), (.040, -.935), (.026, -.905), (.008, -.895)], KR, (14, 9, 6), "z", (0, .800, 0), L01, caps=False)      # lyktan
    m.lathe([(.001, -.9865), (.036, -.9862)], "KlockVit", (14, 9, 6), "z", (0, .800, 0), L01, caps=False)
    m.box(-.008, .008, .785, .80, -.905, -.815, KR, L01, None)
    # sadeln
    for l in ALL:
        nf, na = ((10, 10), (7, 8), (4, 6))[l]
        G = []
        for j in range(nf + 1):
            t = j / nf
            w = .014 + (.098 - .014) * (1 / (1 + math.exp((t - .42) * 13)))
            w *= 1 if 0 < j < nf else .55
            h = .034 * (1 if 0 < j < nf else .5)
            G.append([Q(.13 + .285 * t, .905 + .012 * (1 - t) ** 2 + h * sin(2 * pi * i / na) * (1 if sin(2 * pi * i / na) > 0 else .7), w * cos(2 * pi * i / na)) for i in range(na)])
        yta(m, G, "SadelBrun", l, 1)
        for j, sg in ((0, 1), (nf, -1)):
            P = G[j] if sg > 0 else G[j][::-1]
            m.face(P, [(p[0], p[1]) for p in P], (0, 0, sg), "SadelBrun", (l,))
    ror(m, [Q(.17, .885, .035), Q(.26, .868, .020), Q(.36, .895, .010)], lambda t: .004, KR, L0, (5, 4, 3)), ror(m, [Q(.17, .885, -.035), Q(.26, .868, -.020), Q(.36, .895, -.010)], lambda t: .004, KR, L0, (5, 4, 3))
    # skärmar
    for fa, a0, a1 in ((0, -115, 70), (FA, -62, 38)):
        for l in ALL:
            n = (16, 9, 5)[l]
            for sg, r in ((1, .372), (-1, .3695)):
                G = [[Q(fa + sin(a) * (r - .010 * abs(s) ** 2), NAV + cos(a) * (r - .010 * abs(s) ** 2), s * .027) for s in ((-1, -.5, 0, .5, 1) if l == 0 else (-1, 0, 1))] for a in (math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1))]
                yta(m, G, lack, l, -sg, False)
    # pakethållare
    for s in (-1, 1):
        ror(m, [Q(.24, .748, s * .055), Q(.02, .748, s * .066), Q(-.18, .748, s * .066)], lambda t: .0055, KR, ALL, (5, 4, 3))
    for f in (-.18, -.09, .0, .09, .18):
        ror(m, [Q(f, .748, -.066), Q(f, .748, .066)], lambda t: .0045, KR, L01, (5, 4, 3))
    m.box(-.022, .022, .672, .712, .205, .216, "ApplRod", L01, None)         # reflex
    # vevparti och kedjeskydd
    for l in L01:
        n = (14, 8)[l]
        for sg, s in ((1, -.052), (-1, -.034)):
            P = [Q(.46 + .098 * sin(a), .285 + .098 * cos(a), s) for a in (pi * i / n for i in range(n + 1))] + [Q(.02 + .040 * sin(a), NAV + .040 * cos(a), s) for a in (pi + pi * i / 4 for i in range(5))]
            P = P if sg > 0 else P[::-1]
            m.face(P, [(p[2] / TILE, p[1] / TILE) for p in P], (-sg, 0, 0), lack, (l,))
    v = rng.uniform(0, 6)
    for s in (-1, 1):
        e = (.46 + s * .165 * sin(v), .285 + s * .165 * cos(v))
        BT((.46, .285), e, .0085, KR, L01, s * .066, s * .078)
        m.box(*sorted((s * .085, s * .165)), e[1] - .011, e[1] + .011, -e[0] - .040, -e[0] + .040, GU, L01, None)
    ror(m, [Q(.40, .27, .045), Q(.30, .15, .10), Q(.235, .02, .150)], lambda t: .008, KR, L01, (6, 4, 3))      # stöd
    if korg:                                                                # flätad korg på styret
        b0, b1, d0, d1, y0, y1 = .125, .165, .085, .115, .745, .985
        zc = -.965
        for l in ALL:
            n, n1 = (48, 16, 8)[l], len(m.f)
            form = lambda t, i, ut=0.: (lambda a, e=.55: ((b0 + (b1 - b0) * t + ut) * math.copysign(abs(cos(a)) ** e, cos(a)), y0 + (y1 - y0) * t, zc + (d0 + (d1 - d0) * t + ut) * math.copysign(abs(sin(a)) ** e, sin(a))))(2 * pi * i / n)
            rader = (16, 7, 2)[l]
            G = [[form(j / rader, i, (.0032 * (-1) ** (i // 2 + j) if l == 0 else 0)) for i in range(n)] for j in range(rader + 1)]
            yta(m, G, "KorgVidja", l, 1)
            yta(m, [[(x * .955, y, zc + (z - zc) * .955) for x, y, z in r] for r in G], "KorgVidja", l, -1)
            delat(m, n1)
            P = [form(0, i) for i in range(n)]
            m.face([(x, y + .008, z) for x, y, z in P][::-1], [(x, z) for x, y, z in P][::-1], (0, 1, 0), "KorgVidja", (l,))
            m.face(P, [(x, z) for x, y, z in P], (0, -1, 0), "KorgVidja", (l,))
        ror(m, [((b1 + .002) * math.copysign(abs(cos(a)) ** .55, cos(a)), y1, zc + (d1 + .002) * math.copysign(abs(sin(a)) ** .55, sin(a))) for a in (2 * pi * i / 28 for i in range(29))], lambda t: .0095, "KorgVidja", L01, (6, 4, 3))
    for i in range(n0, len(m.f)):                                           # luta lite åt sidan mot byglarna och ställ på plats
        P, uv, n, mat, lods, sm = m.f[i]
        c_, s_ = cos(lut), sin(lut)
        T = lambda p, o=(0, 0, 0): (p[0] * c_ - p[1] * s_ + o[0], p[0] * s_ + p[1] * c_ + o[1], p[2] + o[2])
        o = (x0, -.004, z0)
        m.f[i] = ([T(p, o) for p in P], uv, T(n), mat, lods, [T(q) for q in sm] if sm else sm)
    lada(m, x0 - .04, x0 + .04, .0, .75, z0 - FA - .34, z0 + .34, "metal")
    lada(m, x0 - .10, x0 + .10, .75, .93, z0 - .42, z0 + .20, "metal")
    lada(m, x0 - .28, x0 + .28, .93, 1.02, z0 - .84, z0 - .58, "metal")


def cykelstall():
    m = M("Cykelstall_Tomt")
    stallet(m)
    m.build()
    m = M("Cykelstall")
    stallet(m)
    rng = random.Random(12)
    X = lambda i: -(NC * DELN / 2) + DELN * (i + .5)
    cykel(m, X(5), "CykelGron", rng, True, True, 1.17, .030)
    cykel(m, X(3), "CykelBla", rng, False, False, 1.18, -.035)
    cykel(m, X(0), "CykelRod", rng, True, False, 1.16, .025)
    m.build()


if __name__ == "__main__":
    VAL = sys.argv[sys.argv.index("--") + 4:]
    for n, f in (("stand", torgstand), ("klocka", klocka), ("cykel", cykelstall)):
        if not VAL or n in VAL:
            f()
    mo.spara()
