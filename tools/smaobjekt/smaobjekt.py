r"""Svenska småobjekt: brevlådor, mjölkpall, kakelugnar, telefonkiosk och korvkiosken GLADKORVEN.

    blender.exe -b --factory-startup --python tools\smaobjekt\smaobjekt.py -- <fbx-mapp> <mats.json> <ut.json>

Rekvisita (brevlådor, mjölkpall, kakelugnar) har framsidan mot lokal +Z och origo på marken/golvet; kakelugnens rygg ligger
i z = 0. Byggnader (korvkiosk, telefonkiosk) har framsidan mot -Z (söder) som carporten och bensinstationen.
"""
import json, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from modell import ALL, GM, KAK, L0, L01, M, UVR, Plan, cos, pi, rund, sin, spara  # noqa: E402


# ================================================================== BREVLÅDOR (framsida +Z)
def lada(m, x, y, z, mat, namn, w=.37, d=.23, tack=False):
    """Villabrevlåda med snedtak och lock; (x, y, z) = bakkantens underkant, mitt."""
    h0, h1 = .24, .33
    m.prism([(z, y), (z + d, y), (z + d, y + h0), (z, y + h1)], x - w / 2, x + w / 2, mat)
    k = (h1 - h0) / d
    f = lambda q: y + h1 - k * (q - z)
    b, e = z - .004, z + d + .03
    m.prism([(b, f(b) + .002), (e, f(e) + .002), (e, f(e) + .016), (b, f(b) + .016)], x - w / 2 - .012, x + w / 2 + .012, mat)
    m.box(x - w / 2 - .012, x + w / 2 + .012, f(e) - .035, f(e) + .0015, e - .008, e - .0005, mat, col=None)     # lockets framkant
    m.box(x - .05, x + .05, f(e) - .050, f(e) - .036, e - .010, e + .004, "Metall", L0, None)
    m.bild(x, y + .10, z + d + .003, .17, .06, 0, namn, lods=L01)
    if tack:
        m.bild(x, y + .035, z + d + .003, .11, .039, 0, "reklam", lods=L0)
    m.box(x - .008, x + .008, y + .148, y + .170, z + d + .001, z + d + .008, "Metall", L0, None)               # lås


def stolpe(m, x, z, top, s=.09):
    m.box(x - s / 2, x + s / 2, -.6, top, z - s / 2, z + s / 2, "Tra", col="wood")


m = M("Brevlada")
stolpe(m, 0, -.08, 1.22)
m.box(-.055, .055, 1.221, 1.24, -.135, -.025, "Metall", L01, None)
m.box(-.17, .17, .915, .945, -.034, .20, "Tra", col="wood")
m.beam((0, .70, -.033), (0, .905, .15), .045, .045, "Tra", L01, None)
lada(m, 0, .946, -.03, "Lada", "namn0", tack=True)
m.lathe([(.055, -.01), (.055, .22)], "Lada", (14, 10, 6), "z", (.255, 1.01, 0), L01)                          # tidningsrör
m.lathe([(.047, .2202), (.047, .2230)], "Mork", (14, 10, 6), "z", (.255, 1.01, 0), L0)
m.box(.184, .202, .99, 1.03, .05, .15, "Metall", L0, None)
m.build()


def rad(name, n, tak):
    m = M(name)
    c = .43
    W = n * c + .06
    px = W / 2 - (.09 if n < 5 else .30)
    for sx in (-px, px):
        stolpe(m, sx, -.10, 1.70 if tak else 1.24)
        m.beam((sx, .62, -.054), (sx, .895, .15), .045, .045, "Tra", L01, None)
    m.box(-W / 2, W / 2, .905, .945, -.054, .19, "Tra", col="wood")                                         # hylla
    for y in (.80, 1.10):                                                                                 # ryggbrädor
        m.box(-W / 2, W / 2, y, y + .10, -.0545, -.032, "Tra", col="wood")
    F = ["Svart", "Gron", "Vit", "Rod", "Svart", "Bla"]
    for i in range(n):
        lada(m, (i - (n - 1) / 2) * c, .946, -.03, F[i], f"namn{i}", tack=i in (1, 4))
    if tak:
        for sx in (-px, px):
            m.beam((sx, 1.52, -.05), (sx, 1.755, .22), .040, .06, "Tra", L01, None)
            m.prism([(-.30, 1.655), (.36, 1.80), (.36, 1.86), (-.30, 1.715)], sx - .0225, sx + .0225, "Tra", col=None)
        m.prism([(-.36, 1.703), (.42, 1.874), (.42, 1.896), (-.36, 1.725)], -W / 2 - .15, W / 2 + .15, "Tra", col="wood")
        m.prism([(-.375, 1.7225), (.435, 1.9000), (.435, 1.908), (-.375, 1.7305)], -W / 2 - .165, W / 2 + .165, "Papp", col=None)
    m.build()


rad("Brevlada_Rad3", 3, False)
rad("Brevlada_Rad6", 6, True)

for namn, mat, ruta in (("Postlada_Gul", "PostGul", "post_gul"), ("Postlada_Bla", "PostBla", "post_bla")):
    m = M(namn)
    m.box(-.05, .05, -.5, .70, -.05, .05, "Metall")
    m.box(-.16, .16, -.02, .015, -.16, .16, "Metall", L01, None)
    m.box(-.18, .18, .70, .72, -.12, .12, "Metall", L01)
    n = 8
    m.prism([(-.17, .721), (.17, .721), (.17, 1.30)] + [(.17 * cos(pi * i / n), 1.30 + .13 * sin(pi * i / n)) for i in range(1, n)] + [(-.17, 1.30)],
            -.24, .24, mat)
    hood = [(.185, 1.235), (.185, 1.302)] + [(.185 * cos(pi * i / n), 1.302 + .145 * sin(pi * i / n)) for i in range(1, n)] + [(-.185, 1.302), (-.185, 1.235)]
    for x0, x1 in ((-.252, -.2405), (.2405, .252)):                                                       # gavelkåpor
        m.prism(hood, x0, x1, mat, L01, None)
    m.box(-.19, .19, 1.215, 1.262, .1705, .1745, "Mork", L01, None)                                         # inkast
    m.prism([(.171, 1.264), (.215, 1.232), (.215, 1.240), (.171, 1.292)], -.205, .205, mat, L01, None)
    m.bild(0, .985, .1725, .42, .42, 0, ruta)
    m.box(-.235, .235, .735, .7415, .1705, .176, "Metall", L0, None)
    m.build()

# ================================================================== MJÖLKPALL (vägen åt +Z, trappa på västra kortsidan)
m = M("Mjolkpall")
X, Z, H = .95, .58, .95
for sx in (-X + .10, 0, X - .10):
    for sz in (-Z + .09, Z - .09):
        m.box(sx - .055, sx + .055, -.5, H - .176, sz - .055, sz + .055, "Tra", col="wood")
for sz in (-Z + .09, Z - .09):
    m.box(-X + .02, X - .02, H - .175, H - .036, sz - .035, sz + .035, "Tra", col="wood")
n = 9
b = 2 * Z / n
for i in range(n):                                                             # golvplankor, lite olika långa
    e = (.012, .0, .02, .006, .016, .003, .018, .008, .0)[i]
    top = H - (.0, .004, .001, .003, .0, .005, .002, .004, .001)[i]
    m.box(-X + e, X - e * .7, H - .035, top, -Z + i * b + .005, -Z + (i + 1) * b - .005, "Tra", col="wood")
for sz, sg in ((-Z + .09, -1), (Z - .09, 1)):                                  # snedsträvor utanpå benen
    z = sz + sg * .0675
    m.beam((-X + .10, .12, z), (-.04, H - .20, z), .024, .08, "Tra", L01)
    m.beam((X - .10, .12, z), (.04, H - .20, z), .024, .08, "Tra", L01)
for sz in (-.30, .30):                                                         # trappvangar
    m.prism([(-X - 1.0, -.25), (-X - .80, -.25), (-X - .004, H - .22), (-X - .004, H - .04)], sz - .022, sz + .022, "Tra", col="wood", axis="z")
for i in range(3):
    y = .235 * (i + 1)
    x = -X - 1.0 + (y + .25) / 1.165 - .01
    m.box(x - .12, x + .12, y - .032, y, -.36, .36, "Tra", col="wood")
m.box(-X + .02, X - .02, 1.32, 1.42, -Z - .024, -Z - .0005, "Tra", col="wood")    # ryggbräda på två stolpar
for sx in (-X + .10, X - .10):
    m.box(sx - .045, sx + .045, -.5, 1.46, -Z - .100, -Z - .0245, "Tra", col="wood")
m.build()


# ================================================================== KAKELUGNAR (rygg z = 0, front +Z)
def luckor(m, y, z, w=.40, h=.36):
    """Dubbla mässingsluckor med karm, strax utanför kaklet."""
    m.box(-w / 2 - .035, w / 2 + .035, y - .035, y + h + .035, z - .12, z + .012, "Massing", col=None)
    for sg in (-1, 1):
        a, b = sorted((sg * .003, sg * w / 2))
        m.box(a, b, y, y + h, z + .0125, z + .024, "Massing", L01, None)
        a, b = sorted((sg * .035, sg * (w / 2 - .035)))
        m.box(a, b, y + .04, y + h - .04, z + .0245, z + .030, "Massing", L0, None)
        m.lathe([(.011, z + .0242), (.015, z + .045), (.0, z + .054)], "Massing", (10, 8, 6), "z", (sg * .020, y + h / 2, 0), L0, caps=False)
    for i in range(5):                                                         # dragspjäll
        m.box(-.09 + i * .04, -.07 + i * .04, y - .022, y - .012, z + .0125, z + .015, "Mork", L0, None)


def luckor_rund(m, y, cz, r, w=.40, h=.36):
    """Som luckor men svängda efter den runda ugnen (axel i z = cz, radie r)."""
    f = lambda b0, b1, y0, y1, ut, inn, mat, lods, n: m.valvd(0, cz, [(r + ut, y0), (r + ut, y1)], 0, b0, b1, inn, mat, None, lods, n)
    f(-w / 2 - .035, w / 2 + .035, y - .035, y + h + .035, .012, .030, "Massing", ALL, 12)
    for sg in (-1, 1):
        f(*sorted((sg * .003, sg * w / 2)), y, y + h, .024, .0115, "Massing", L01, 6)
        f(*sorted((sg * .035, sg * (w / 2 - .035))), y + .04, y + h - .04, .030, .0055, "Massing", L0, 5)
        m.lathe([(.011, cz + r + .0235), (.015, cz + r + .045), (.0, cz + r + .054)], "Massing", (10, 8, 6), "z", (sg * .020, y + h / 2, 0), L0, caps=False)
    for i in range(5):                                                         # dragspjäll
        f(-.09 + i * .04, -.07 + i * .04, y - .022, y - .012, .015, .0025, "Mork", L0, 1)


T = .22
m = M("Kakelugn_Rund")
cz, r = .43, .35                    # 10 plattor runt om: 2 * pi * .35 = 2.2 m
ring = lambda prof, mat="Kakel", **k: m.lathe(prof, mat, (40, 24, 14), "y", (0, 0, cz), **k)
m.box(-.42, .42, 0, .09, .008, .85, "Kakel", col="tiles")
ring([(.405, .0905), (.405, .125), (.385, .150), (.385, .175), (.352, .20)])
ring([(r, .20), (r, .20 + 4 * T)], uv=(10, .20, T), caps=False, col="tiles")
y = .20 + 4 * T
ring([(r, y), (.372, y + .012), (.380, y + .035), (.372, y + .058), (r, y + .070)], caps=False)
ring([(r, y + .070), (r, y + .070 + T)], "KakelBand", uv=(10, y + .070, T), caps=False)
y += .070 + T
ring([(r, y), (.366, y + .010), (.366, y + .030), (r, y + .040)], caps=False)
ring([(r, y + .040), (r, y + .040 + 3 * T)], uv=(10, y + .040, T), caps=False, col="tiles")
y += .040 + 3 * T
ring([(r, y), (.362, y + .015), (.366, y + .045), (.395, y + .075), (.418, y + .095), (.418, y + .125), (.395, y + .140), (.37, y + .165), (.30, y + .185)],
     col="tiles")
topp = y + .185
luckor_rund(m, .42, cz, r)
m.box(-.14, .14, topp - .42, topp - .20, .0, cz - .28, "Kakel", col=None)                                  # rökkanal in i väggen
m.box(-.45, .45, .0, .006, .851, 1.30, "Massing", col=None)                                               # eldstadsplåt
m.build()

m = M("Kakelugn_Rak")
hw, D = .44, .55                    # 4 plattor bred, 2.5 djup


def ram(y0, y1, u):
    m.box(-hw - u, hw + u, y0, y1, .002, D + u, "Kakel", col="tiles")


def kropp(y0, rader, mat, nisch=None):
    """Kakelfält med plattorna centrerade; nisch = (halv bredd, y0, y1, djup)."""
    y1 = y0 + rader * T
    fr = lambda x0, x1, a, b, z: m.face([(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)],
                                        [((hw - x) / KAK, (q - y0) / KAK) for x, q in ((x0, a), (x1, a), (x1, b), (x0, b))], (0, 0, 1), mat)
    if nisch:
        w, a, b, d = nisch
        fr(-hw, hw, y0, a, D), fr(-hw, hw, b, y1, D), fr(-hw, -w, a, b, D), fr(w, hw, a, b, D), fr(-w, w, a, b, D - d)
        for P, n in (([(-w, a, D - d), (w, a, D - d), (w, a, D), (-w, a, D)], (0, 1, 0)), ([(-w, b, D - d), (w, b, D - d), (w, b, D), (-w, b, D)], (0, -1, 0)),
                     ([(-w, a, D - d), (-w, b, D - d), (-w, b, D), (-w, a, D)], (1, 0, 0)), ([(w, a, D - d), (w, b, D - d), (w, b, D), (w, a, D)], (-1, 0, 0))):
            m.face(P, [((p[2] - p[0]) / KAK, (p[1] + p[2] - y0) / KAK) for p in P], n, "Kakel")
    else:
        fr(-hw, hw, y0, y1, D)
    for sx in (-1, 1):
        P = [(sx * hw, y0, 0), (sx * hw, y0, D), (sx * hw, y1, D), (sx * hw, y1, 0)]
        m.face(P, [((D - p[2]) / KAK, (p[1] - y0) / KAK) for p in P], (sx, 0, 0), mat)
    m.face([(-hw, y0, 0), (hw, y0, 0), (hw, y1, 0), (-hw, y1, 0)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, -1), "Kakel")
    m.col.append(([[(x, y0, 0), (x, y0, D), (x, y1, D), (x, y1, 0)] for x in (-hw, hw)] + [[(-hw, y0, z), (hw, y0, z), (hw, y1, z), (-hw, y1, z)] for z in (0, D)]
                  + [[(-hw, q, 0), (hw, q, 0), (hw, q, D), (-hw, q, D)] for q in (y0, y1)], (0, (y0 + y1) / 2, D / 2), GM["tiles"]))
    return y1


ram(0, .10, .05)
ram(.1001, .16, .025)
y = kropp(.1601, 3, "KakelBand")
ram(y + .0001, y + .025, .02)
ram(y + .0251, y + .055, .045)
y = kropp(y + .0552, 4, "KakelBand", (.22, y + .0552 + T, y + .0552 + 3 * T, .22))
ram(y + .0001, y + .04, .02)
ram(y + .0401, y + .09, .045)
ram(y + .0901, y + .14, .075)
ram(y + .1401, y + .18, .03)
m.prism([(-.36, y + .1802), (.36, y + .1802), (.30, y + .245), (.16, y + .285), (.10, y + .335), (0, y + .355), (-.10, y + .335), (-.16, y + .285), (-.30, y + .245)],
        D - .10, D + .01, "Kakel", col=None, axis="z")                                                    # krön
luckor(m, .32, D)
m.box(-.50, .50, .0, .006, D + .051, D + .50, "Massing", col=None)
m.build()

# ================================================================== BYANSLAGSTAVLA (framsida +Z), samma bredd som vanillas MessageBoard_02
m = M("Anslagstavla")
PX = 1.08
for sx in (-PX, PX):
    m.box(sx - .055, sx + .055, -.7, 2.06, -.055, .055, "TraRod", col="wood")
    m.box(sx - .040, sx + .040, 1.985, 2.055, -.36, .36, "TraRod", col=None)
    m.prism([(-.355, 2.0555), (.355, 2.0555), (0, 2.255)], sx - .02, sx + .02, "TraRod", col=None)
n, b = 14, 2.06 / 14
for i in range(n):                                                  # stående panel, syns bakifrån
    x = -1.03 + i * b
    m.box(x + .002, x + b - .002, .78 - (i % 3) * .004, 1.83, -.026 - (i % 2) * .005, .010, "TraRod", col=None)
m.col.append(([[(x, y, z) for y, z in ((.77, -.03), (.77, .045), (2.0, .045), (2.0, -.03))] for x in (-1.03, 1.03)]
              + [[(x, y, z) for x, z in ((-1.03, -.03), (1.03, -.03), (1.03, .045), (-1.03, .045))] for y in (.77, 2.0)]
              + [[(x, y, z) for x, y in ((-1.03, .77), (1.03, .77), (1.03, 2.0), (-1.03, 2.0))] for z in (-.03, .045)], (0, 1.385, .0075), GM["wood"]))
m.box(-.99, .99, .82, 1.79, .0105, .020, "Kork", col=None)
m.box(-1.03, 1.03, .765, .845, .0125, .046, "Vit", col=None)
m.box(-1.03, 1.03, 1.755, 1.835, .0125, .046, "Vit", col=None)
for sx in (-.99, .99):
    m.box(sx - .037, sx + .037, .8455, 1.7545, .013, .044, "Vit", col=None)
m.box(-1.03, 1.03, 1.8355, 2.0, -.020, .022, "TraRod", col=None)
m.bild(0, 1.918, .0245, .90, .129, 0, "tavla_skylt")
for sg in (-1, 1):                                                  # sadeltak: bräda, papp och vita vindskivor
    y = lambda z, h: 2.28 + h - .5714 * z
    pr = lambda a, c, h0, h1: [(sg * a, y(a, h0)), (sg * c, y(c, h0)), (sg * c, y(c, h1)), (sg * a, y(a, h1))]
    m.prism(pr(0, .42, 0, .024), -1.23, 1.23, "TraRod", col="wood")
    m.prism(pr(0, .435, .0245, .034), -1.225, 1.225, "Papp", col=None)
    for x0, x1 in ((-1.253, -1.2305), (1.2305, 1.253)):
        m.prism(pr(0, .43, -.055, .030), x0, x1, "Vit", col=None)
m.box(-1.24, 1.24, 2.300, 2.330, -.045, .045, "Papp", col=None)
pl = Plan(0, 0, .0235, 0)
for i, (ruta, u, v, w, h, vr) in enumerate((("aff_Midsommar", -.755, 1.475, .32, .48, 1.2), ("aff_Loppis", -.38, 1.485, .31, .465, -1.6), ("aff_stamma", .0, 1.47, .32, .48, .5),
                                            ("aff_Dansband", .385, 1.48, .32, .48, -1.0), ("aff_Allemansratten", .765, 1.47, .31, .465, 1.8),
                                            ("lapp_katt", -.82, 1.055, .20, .283, -2.5), ("lapp_ved", -.50, 1.05, .20, .283, 2.0), ("lapp_fiske", -.17, 1.04, .20, .283, -1.0),
                                            ("lapp_piano", .16, 1.055, .20, .283, 3.0), ("lapp_stad", .49, 1.04, .20, .283, -2.0), ("lapp_cykel", .81, 1.055, .20, .283, 1.5))):
    c, s_ = cos(math.radians(vr)), sin(math.radians(vr))
    q = lambda a, o: (u + a * c - o * s_, v + a * s_ + o * c)
    u0, v0, u1, v1 = UVR[ruta]
    m.face([pl(*q(a * w / 2, o * h / 2), 0) for a, o in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], pl.W, "Grafik")
    for a in ((-1, 1) if w > .25 else (0,)):                         # häftstift
        x, y_, z = pl(*q(a * (w / 2 - .015), h / 2 - .014), 0)
        m.lathe([(.006, z + .0005), (.006, z + .006)], ("Rod", "Bla", "Gul", "Vit")[i % 4], (8, 6, 6), "z", (x, y_, 0), L0)
m.build()


# ================================================================== TÄTORTENS ANSLAGSTAVLA efter ägarens bild (framsida +Z)

def flik(m, x, y, w, h, l, vr, zz):
    """Lös pappersflik som krullar sig ut från skivan: fäst i (x, y), längd h, ut l i spetsen, vriden vr grader."""
    c, s_ = cos(math.radians(vr)), sin(math.radians(vr))
    q = lambda a, o, z: (x + a * c - o * s_, y + a * s_ + o * c, z)
    R = [(o * -h, zz + l * (o ** 2), w / 2 * (1 - .35 * o)) for o in (0, .4, .75, 1)]
    for (o0, z0, w0), (o1, z1, w1) in zip(R, R[1:]):
        P = [q(-w0, o0, z0), q(w0, o0, z0), q(w1, o1, z1), q(-w1, o1, z1)]
        ny, nz = z1 - z0, o0 - o1
        for d, g in ((0, 1), (-.0008, -1)):
            m.face([(a, b, e + d) for a, b, e in P], [(0, 0), (.02, 0), (.02, .05), (0, .05)], (g * -ny * s_, g * ny * c, g * nz), "Papper", L01)


def tatort(namn, sliten):
    """Tätortens tavla; sliten = ägarens andra bild: fulltapetserad skiva, slitna klistermärken på skylten."""
    m = M(namn)
    PX, HB, Y0, Y1, YA, RISE = 1.15, 1.075, .78, 2.165, 2.35, .19        # stolpar, halv bredd, skivans under-/överkant, valvets ändar och pilhöjd
    RA = (HB * HB + RISE * RISE) / (2 * RISE)
    valv = lambda x, r: YA + RISE - RA + math.sqrt((RA + r) ** 2 - x * x)
    for sx in (-PX, PX):
        m.lathe([(.032, -.6), (.032, 2.36), (.026, 2.372)], "Mork", (16, 10, 6), "y", (sx, 0, 0), col="metal")
        for y in (.93, .975, 2.09, 2.135):
            m.lathe([(.037, y), (.037, y + .020)], "Metall", (16, 10, 6), "y", (sx, 0, 0), L01)
        for y in (.955, 2.115):
            s_ = 1 if sx > 0 else -1
            m.box(*sorted((sx - s_ * .030, s_ * (HB - .002))), y, y + .030, -.012, .012, "Metall", L01, None)
    m.box(-HB + .02, HB - .02, Y0 + .02, Y1 + .01, -.016, .012, "Skivgra", col=None)
    m.box(-HB, HB, Y0, Y0 + .032, -.030, .030, "Mork", col=None)                                   # ram
    m.box(-HB + .0325, HB - .0325, Y1, Y1 + .026, -.027, .027, "Mork", col=None)
    for s_ in (-1, 1):
        m.box(*sorted((s_ * HB, s_ * (HB - .032))), Y0 + .0325, YA + .004, -.0295, .0295, "Mork", col=None)
    N = 16
    X = [-(HB + .012) + 2 * (HB + .012) * i / N for i in range(N + 1)]
    for a, b in zip(X, X[1:]):                                           # välvd överram, mjuk
        nr = lambda x, q: (q * x, q * (valv(x, 0) - (YA + RISE - RA)), 0)
        for r, z0, q in ((.030, .034, 1), (.0, .034, -1)):
            m.face([(a, valv(a, r), -z0), (b, valv(b, r), -z0), (b, valv(b, r), z0), (a, valv(a, r), z0)], [(a / 2, 0), (b / 2, 0), (b / 2, .034), (a / 2, .034)],
                   nr((a + b) / 2, q), "Mork", ALL, [nr(a, q), nr(b, q), nr(b, q), nr(a, q)])
        for z, q in ((.034, 1), (-.034, -1)):
            P = [(a, valv(a, 0), z), (b, valv(b, 0), z), (b, valv(b, .030), z), (a, valv(a, .030), z)]
            m.face(P, [(p[0] / 2, p[1] / 2) for p in P], (0, 0, q), "Mork")
    for x, q in ((X[0], -1), (X[-1], 1)):
        m.face([(x, valv(x, 0), -.034), (x, valv(x, 0), .034), (x, valv(x, .030), .034), (x, valv(x, .030), -.034)], [(0, 0), (.03, 0), (.03, .02), (0, .02)], (q, 0, 0), "Mork")
    HX = HB - .030
    B0, B1 = Y1 + .024, YA + RISE
    u0, v0, u1, v1 = TAVLA["skylt"] if sliten else UVR["tat_skylt"]
    V = [(HX, B0), (-HX, B0)] + [(x, valv(x, .004)) for x in (-HX + 2 * HX * i / N for i in range(N + 1))]
    for z, q in ((.012, 1), (-.016, -1)):                                 # skylten fram och bak
        m.face([(x, y, z) for x, y in V], [(u0 + (u1 - u0) * (.5 - q * x / (2 * HX)), v0 + (v1 - v0) * (min(y, B1) - B0) / (B1 - B0)) for x, y in V], (0, 0, q), "TavlaSliten" if sliten else "Grafik")
    m.col.append(([[(x, y, z) for y, z in ((Y0, -.03), (Y0, .03), (2.45, .03), (2.45, -.03))] for x in (-HB, HB)]
                  + [[(x, y, z) for x, z in ((-HB, -.03), (HB, -.03), (HB, .03), (-HB, .03))] for y in (Y0, 2.45)]
                  + [[(x, y, z) for x, y in ((-HB, Y0), (HB, Y0), (HB, 2.45), (-HB, 2.45))] for z in (-.03, .03)], (0, 1.6, 0), GM["metal"]))
    if sliten:                                                          # hela skivan är en textur, plus några lösa flikar som krullar sig
        u0, v0, u1, v1 = TAVLA["tavla"]
        x, y0, y1 = HB - .0325, Y0 + .0325, Y1 - .0005
        m.face([(x, y0, .0140), (-x, y0, .0140), (-x, y1, .0140), (x, y1, .0140)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 0, 1), "TavlaSliten")
        for x, y, w, h, l, vr in ((-.86, 1.30, .05, .15, .035, -25), (-.93, 1.24, .035, .10, .028, 15), (-.30, 1.42, .05, .09, .030, 35), (.18, 2.05, .03, .06, .022, -30),
                                  (.62, 1.62, .04, .07, .025, 20), (-.62, 1.92, .04, .08, .026, -15), (.98, .90, .035, .12, .030, 8)):
            flik(m, x, y, w, h, l, vr, .0145)
    else:
        pl = Plan(0, 0, .0155, 0)
        for i, (ruta, u, v, w, h, vr) in enumerate((("tat_hyra", -.80, 1.87, .34, .48, .4), ("tat_hyra", -.44, 1.955, .25, .354, -.6), ("tat_tvatt", -.88, 1.42, .24, .34, .8),
                                                    ("tat_jazz", -.20, 1.505, .35, .525, -.5), ("tat_kurs", .52, 1.965, .25, .354, .3), ("tat_barn", .845, 1.895, .345, .50, -.3),
                                                    ("tat_film", .505, 1.515, .34, .51, .6), ("tat_kurs", .845, 1.455, .24, .34, -.8))):
            c, s_ = cos(math.radians(vr)), sin(math.radians(vr))
            q = lambda a, o: (u + a * c - o * s_, v + a * s_ + o * c)
            u0, v0, u1, v1 = UVR[ruta]
            uv = [(u1, v0), (u1, v1), (u0, v1), (u0, v0)] if ruta in ("tat_jazz", "tat_barn", "tat_film") else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            m.face([pl(*q(a * w / 2, o * h / 2), 0) for a, o in ((-1, -1), (1, -1), (1, 1), (-1, 1))], uv, pl.W, "Grafik")
            for a in (-1, 1):
                x, y_, z = pl(*q(a * (w / 2 - .015), h / 2 - .014), 0)
                m.lathe([(.006, z + .0005), (.006, z + .005)], "Vit", (8, 6, 6), "z", (x, y_, 0), L0)
        for a, b, c, d in ((.10, .34, 2.04, 2.11), (.125, .17, 1.96, 2.0395), (.265, .315, 1.97, 2.0395)):       # rester av en nedriven lapp
            m.box(-b, -a, c, d, .0125, .0150, "Vit", L01, None)
    # papperskorg på högra stolpen (sett framifrån): svart, med uppvikt plastpåse
    bx = -PX - .032 - .165
    m.lathe([(.105, .30), (.135, .74)], "Mork", (20, 12, 8), "y", (bx, 0, 0), col="metal")
    m.lathe([(.1365, .66), (.142, .70), (.146, .80), (.152, .83), (.140, .835), (.128, .80), (.124, .745)], "Pase", (20, 12, 8), "y", (bx, 0, 0), L01, caps=False)
    for y in (.42, .64):
        m.box(bx + .110, -PX - .028, y, y + .025, -.015, .015, "Metall", L01, None)
    m.bild(bx, .37, .1165, .035, .025, 0, "tat_tvatt", lods=L0)
    m.build()


TAVLA = json.loads((Path(__file__).with_name("tavla.json")).read_text())
tatort("Anslagstavla_Tatort", False)
tatort("Anslagstavla_Sliten", True)


# ================================================================== LANDSBYGDSTAVLAN efter ägarens tredje bild (framsida +Z): svart virke, tre stolpar, pulpettak
m = M("Anslagstavla_Land")
HB, Y0, Y1 = 1.70, .60, 2.02
tak = lambda z, h=0: 2.06 + .12 * z + h
for x in (-1.44, 0, 1.44):
    m.box(x - .080, x + .080, -.7, 2.038, -.150, -.0315, "TraSvart", col="wood")
    m.prism([(-.42, tak(-.42, -.075)), (.40, tak(.40, -.075)), (.40, tak(.40, -.001)), (-.42, tak(-.42, -.001))], x - .035, x + .035, "TraSvart", col=None)
n, h = 7, 1.454 / 7
for i in range(n):                                                  # liggande plank
    d = (0, .004, .002)[i % 3]
    m.box(-HB + d, HB - (i * 5 % 7) * .003, Y0 + i * h + .002, Y0 + (i + 1) * h - .002, -.031 + d / 4, .026 + d / 2, "TraSvart", col=None)
m.col.append(([[(x, y, z) for y, z in ((Y0, -.031), (Y0, .06), (2.04, .06), (2.04, -.031))] for x in (-HB, HB)]
              + [[(x, y, z) for x, z in ((-HB, -.031), (HB, -.031), (HB, .06), (-HB, .06))] for y in (Y0, 2.04)]
              + [[(x, y, z) for x, y in ((-HB, Y0), (HB, Y0), (HB, 2.04), (-HB, 2.04))] for z in (-.031, .06)], (0, 1.3, .015), GM["wood"]))
m.box(-1.83, -1.55, .94, 1.215, -.062, -.0325, "Tra", L01, None)        # påspikad brädlapp vid högra kanten
m.prism([(-.45, tak(-.45)), (.42, tak(.42)), (.42, tak(.42, .024)), (-.45, tak(-.45, .024))], -1.95, 1.95, "TraSvart", col="wood")
m.box(-1.955, 1.955, 2.045, 2.150, .4205, .444, "TraSvart", col=None)
for x0, x1, o in ((-1.98, .06, .0245), (.02, 1.98, .030)):             # takplåt i två längder
    m.prism([(-.47, tak(-.47, o)), (.47, tak(.47, o)), (.47, tak(.47, o + .005)), (-.47, tak(-.47, o + .005))], x0, x1, "Skivgra", col=None)
pl = Plan(0, 0, 0, 0)


def tavelbild(ruta, a, b, c, d, z, z2=None):
    """Bild ur TavlaLand: u a..b (åt höger sett framifrån), höjd c..d, djup z (z2 = djup vid högra kanten)."""
    u0, v0, u1, v1 = TAVLA[ruta]
    z2 = z if z2 is None else z2
    m.face([pl(a, c, z), pl(b, c, z2), pl(b, d, z2), pl(a, d, z)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (-(z - z2), 0, b - a), "TavlaLand")


tavelbild("land", -.700, 1.690, Y0 + .003, 2.030, .0305)
A0, A1, C0, C1, W = -1.580, -.7005, .775, 2.005, .046                  # affischskåp med aluminiumram
tavelbild("skap", A0 + W, A1 - W, C0 + W, C1 - W, .046)
for a, b, c, d, z in ((A0, A1, C0, C0 + W, .070), (A0, A1, C1 - W, C1, .070), (A0, A0 + W, C0 + W + .0005, C1 - W - .0005, .068), (A1 - W, A1, C0 + W + .0005, C1 - W - .0005, .068)):
    m.box(-b, -a, c, d, .0295, z, "Metall", col=None)
for ruta, a, b, c, d, z, z2 in (("ficka0", -1.795, -1.5905, 1.63, 1.96, .050, .034), ("ficka1", -1.745, -1.440, 1.045, 1.395, .092, .076)):   # plastfickor utanför kanten
    tavelbild(ruta, a, b, c, d, z, z2)
    P = [pl(a, c, z - .002), pl(b, c, z2 - .002), pl(b, d, z2 - .002), pl(a, d, z - .002)]
    m.face(P, [(0, 0), (.1, 0), (.1, .15), (0, .15)], (z - z2, 0, -(b - a)), "Papper")
for x, y, w, h, l, vr in ((-.99, 1.98, .055, .20, .05, 6), (-1.42, 1.94, .035, .18, .04, -5), (-.55, 1.80, .06, .10, .04, 40), (-.36, 1.36, .035, .10, .035, -25),
                          (-.62, 1.52, .05, .07, .03, 15), (.42, .80, .06, .09, .03, 5), (-.05, .76, .09, .08, .025, -6), (-.80, .78, .05, .09, .025, 9), (-1.55, 1.10, .06, .13, .04, 12),
                          (.22, 1.72, .07, .10, .04, -35), (-1.02, 1.28, .05, .12, .035, 20)):
    flik(m, x, y, w, h, l, vr, .0315)
m.build()


# ================================================================== TELEFONKIOSK efter ägarens bild: orange, på ben, dörr söderut (-Z)
A, S, F, UN, TOP = .58, .10, .14, .64, 2.42      # halv yttersida, stolpe, golv, plåtens underkant, tak
i_ = A - S
FW, FH, FR, FC = .60, .98, .13, 1.53             # fönstrets mått, hörnradie och mitthöjd
DT = 2.14                                        # dörrens överkant


def hornstolpe(m, sx, sz, y0, y1, mat="Kiosk", lods=ALL):
    """Hörnstolpe med rundat yttre hörn (mjuk)."""
    r, k = .065, 6
    P = [(A - S, A - S), (A - S, A), (A - r, A)] + [(A - r + r * sin(pi / 2 * i / k), A - r + r * cos(pi / 2 * i / k)) for i in range(1, k)] + [(A, A - r), (A, A - S)]
    P = [(sx * x, sz * z) for x, z in P]
    n = len(P)
    for y, ny in ((y0, -1), (y1, 1)):
        m.face([(x, y, z) for x, z in P], [(x / 2, z / 2) for x, z in P], (0, ny, 0), mat, lods)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        bage = 2 <= i < 2 + k
        d = (b[1] - a[1], a[0] - b[0])
        c = (sx * (A - S / 2), sz * (A - S / 2))
        q = 1 if d[0] * ((a[0] + b[0]) / 2 - c[0]) + d[1] * ((a[1] + b[1]) / 2 - c[1]) > 0 else -1
        N = (q * d[0], 0, q * d[1])
        sm = None
        if bage:
            e = lambda p: (p[0] - sx * (A - r), 0, p[1] - sz * (A - r))
            sm = [e(a), e(b), e(b), e(a)]
        L = math.hypot(*d)
        m.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], [(i * .05, y0 / 2), (i * .05 + L / 2, y0 / 2), (i * .05 + L / 2, y1 / 2), (i * .05, y1 / 2)],
               N, mat, lods, sm)
    x0, x1 = sorted((sx * (A - S), sx * A))
    z0, z1 = sorted((sz * (A - S), sz * A))
    m.col.append(([[(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)] for x in (x0, x1)] + [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)]
                  + [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] for y in (y0, y1)], ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), GM["metal"]))


def taklock(m, y, dx=0, dz=0):
    """Svart tak med rundade hörn och svag välvning."""
    for w, r, y0, y1 in ((2 * A + .15, .13, y, y + .045), (2 * A + .02, .11, y + .0455, y + .065), (2 * A - .30, .10, y + .0655, y + .080)):
        P = [(u + dx, v + dz) for u, v in rund(w, w, r)]
        m.solid([[(x, q, z) for x, z in P] for q in (y0, y1)] + [[(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])] for a, b in zip(P, P[1:] + P[:1])],
                "Mork", ALL, "metal" if r == .13 else None)


def golv(m):
    m.box(-i_ + .001, i_ - .001, .045, .105, -A + .02, A - .02, "Mork", col="wood")
    n, b = 11, (2 * A - .05) / 11
    for i in range(n):
        z = -A + .025 + i * b
        m.box(-i_ + .004 + (i % 3) * .002, i_ - .004 - (i % 2) * .003, .1055, F - (i % 3) * .0018, z + .005, z + b - .005, "Tra", col="wood")
    for sx in (-1, 1):                                              # fotplattor
        for sz in (-1, 1):
            x, z = sx * (A - .045), sz * (A - .045)
            m.box(x - .085, x + .085, .001, .014, z - .085, z + .085, "Metall", L01, None)


m = M("Telefonkiosk")
golv(m)
for sx in (-1, 1):
    for sz in (-1, 1):
        hornstolpe(m, sx, sz, -.5, TOP)
for yaw, x in ((90, A - .03), (270, -A + .03)):                      # sidorna: plåt med rundat fönster
    pl = Plan(x, 0, 0, yaw)
    m.halskiva(pl, -i_, i_, UN, TOP, (FW, FH, FR, 0, FC), -.018, .018, "Kiosk")
    m.ring(pl, FW - .02, FH - .02, FR - .01, .036, -.028, .028, "Mork", cv=FC)
    m.kids += [["glas", x, FC, 0, yaw]]
pl = Plan(0, 0, A - .03, 0)                                          # hel bakvägg, grön på insidan
m.box(-i_, i_, UN, TOP, A - .048, A - .012, "Kiosk")
m.box(-i_ + .0005, i_ - .0005, UN + .001, TOP - .001, A - .060, A - .0485, "Gronplat", col=None)
m.box(-i_, i_, DT + .004, TOP, -A + .012, -A + .048, "Kiosk")         # över dörren
for yaw, x, z in ((180, 0, -A + .012), (0, 0, A - .012), (90, A - .012, 0), (270, -A + .012, 0)):    # skyltar
    pl = Plan(x, 2.285, z, yaw)
    m.ring(pl, .70, .17, .085, .022, -.004, .012, "Mork")
    m.ruta(pl, .70, .17, .085, None, .006, "GrafikLjus", "telefon")
taklock(m, TOP + .0005)
m.kids += [["tdorr", -i_ + .005, F, -A + .012, 0]]
m.box(-i_ + .001, i_ - .001, TOP - .012, TOP - .001, -A + .05, A - .062, "Vit", col=None)
m.box(-.18, .18, TOP - .045, TOP - .0125, -.06, .06, "Lampa", L01, None)
zb = A - .060                                                        # inredning mot bakväggen (synlig yta)
m.box(-.12, .42, 1.695, 1.995, zb - .008, zb - .0005, "Metall", L01, None)
m.bild(.15, 1.845, zb - .010, .52, .289, 180, "anslag")
m.box(.17, .38, 1.33, 1.65, zb - .010, zb - .0005, "Telefon", L01, None)
for u, v in ((.19, 1.35), (.36, 1.35), (.19, 1.63), (.36, 1.63)):
    m.box(u - .006, u + .006, v - .006, v + .006, zb - .014, zb - .0105, "Metall", L0, None)
# telefonen: grön låda med fingerskiva, myntinkast, knapp, returfack och svart lur
tx, tz = -.05, zb - .15
m.prism([(zb - .001, 1.20), (tz, 1.20), (tz, 1.52), (tz + .035, 1.62), (zb - .001, 1.62)], tx - .13, tx + .13, "Telefon")
m.lathe([(.052, tz - .012), (.052, tz + .02)], "Mork", (20, 12, 8), "z", (tx + .035, 1.455, 0), L01)
m.lathe([(.046, tz - .015), (.046, tz - .0125)], "Vit", (20, 12, 8), "z", (tx + .035, 1.455, 0), L0)
for i in range(10):
    a = pi / 5 * i
    m.lathe([(.0075, tz - .0175), (.0075, tz - .0155)], "Mork", (8, 6, 6), "z", (tx + .035 + .034 * cos(a), 1.455 + .034 * sin(a), 0), L0)
m.lathe([(.018, tz - .019), (.018, tz - .0155)], "Metall", (12, 8, 6), "z", (tx + .035, 1.455, 0), L0)
m.box(tx - .10, tx - .055, 1.42, 1.50, tz - .012, tz - .0005, "Metall", L01, None)
m.box(tx - .080, tx - .075, 1.44, 1.48, tz - .015, tz - .0125, "Mork", L0, None)
m.lathe([(.026, tz - .008), (.026, tz - .0005)], "Vit", (16, 10, 8), "z", (tx + .04, 1.345, 0), L0)
m.lathe([(.013, tz - .012), (.013, tz - .0085)], "Rod", (12, 8, 6), "z", (tx + .04, 1.345, 0), L0)
m.box(tx - .07, tx - .03, 1.225, 1.275, tz - .010, tz - .0005, "Metall", L0, None)
lx = tx - .165                                                       # luren till vänster sett från dörren
m.lathe([(.016, 1.30), (.016, 1.52)], "Mork", (10, 8, 6), "y", (lx, 0, tz + .045), L01)
for y in (1.285, 1.50):
    m.lathe([(.020, y), (.030, y + .012), (.030, y + .032), (.018, y + .05)], "Mork", (12, 8, 6), "y", (lx, 0, tz + .035), L01)
m.box(lx - .012, tx - .1305, 1.40, 1.42, tz + .05, tz + .07, "Metall", L01, None)
pts = [(lx, 1.285, tz + .035), (lx - .01, 1.20, tz + .03), (lx + .02, 1.135, tz + .04), (lx + .08, 1.13, tz + .06), (tx - .08, 1.20, tz + .08)]
for i, (a, b) in enumerate(zip(pts, pts[1:])):
    m.beam(a, b, .008 + .004 * (i % 2), .008 + .004 * (i % 2), "Metall", L0, None)
# halvrund trähylla från vänstra väggen, och katalogen som hänger snett
P = [(-i_ + .02, zb - .001), (.10, zb - .001)] + [(-.12 + .22 * cos(pi / 2 * i / 6), zb - .001 - .24 * sin(pi / 2 * i / 6)) for i in range(1, 7)] + [(-i_ + .02, zb - .241)]
for y0, y1, mt, k in ((1.055, 1.0745, "Mork", 1), (1.075, 1.085, "Tra", .985)):
    Q = [(-.2 + (x + .2) * k, zb - .001 + (z - zb + .001) * k) for x, z in P]
    m.solid([[(x, y, z) for x, z in Q] for y in (y0, y1)] + [[(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])] for a, b in zip(Q, Q[1:] + Q[:1])],
            mt, ALL, "wood" if k == 1 else None)
c, sn = cos(math.radians(24)), sin(math.radians(24))
R = lambda u, v, z: (.27 + u * c + v * sn, 1.24 - u * sn + v * c, z)
hj = [(-.10, -.145), (.10, -.145), (.10, .145), (-.10, .145)]
z0, z1 = zb - .055, zb - .015
m.solid([[R(u, v, z) for u, v in hj] for z in (z0, z1)] + [[R(*hj[i], z0), R(*hj[(i + 1) % 4], z0), R(*hj[(i + 1) % 4], z1), R(*hj[i], z1)] for i in range(4)], "Vit", L01, None)
u0, v0, u1, v1 = UVR["katalog"]
m.face([R(u * .99, v * .99, z0 - .002) for u, v in hj], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (0, 0, -1), "Grafik", L01)
m.prt.append(("door_ext", [(-i_, F, -A + .03), (i_, F, -A + .03), (i_, DT, -A + .03), (-i_, DT, -A + .03)], (0, 0, 1)))
m.build()

# dörrblad: gångjärn i origo på yttersidan, bladet åt +x, tjockleken inåt (+z). Öppnas mot -z.
DW_ = 2 * i_ - .010
m = M("Telefonkiosk_Dorr")
m.usage = (("", "DoorFireView"),)
pl = Plan(DW_ / 2, 0, .018, 180)
m.halskiva(pl, -DW_ / 2, DW_ / 2, UN + .004 - F, DT - F, (FW, FH, FR, 0, FC - F), -.018, .018, "Kiosk")
m.ring(pl, FW - .02, FH - .02, FR - .01, .036, -.028, .028, "Mork", cv=FC - F)
for y in (.72 - F + .10, 1.92 - F):                                  # gångjärn
    m.lathe([(.011, y), (.011, y + .10)], "Kiosk", (10, 8, 6), "y", (.006, 0, -.008), L01)
hx, hy = DW_ - .075, 1.17 - F                                         # knopp ute och inne
m.lathe([(.0, -.070), (.022, -.064), (.030, -.050), (.022, -.036), (.012, -.028), (.012, .0)], "Rostfri", (16, 10, 8), "z", (hx, hy, 0), L01, caps=False)
m.lathe([(.012, .036), (.012, .060), (.024, .068), (.024, .084), (.0, .090)], "Rostfri", (16, 10, 8), "z", (hx, hy, 0), L01, caps=False)
m.build()

m = M("Telefonkiosk_Glas")                                            # lös, krossbar ruta; mitt i origo, vänd åt +z
m.usage = (("", "GlassFire"),)
UVR["klarglas"] = (.04, .50, .46, .97)                                # vanillas glastextur är en atlas: bara övre delen är rent glas (resten TELEFON-skylt och fingerskiva)
m.ruta(Plan(0, 0, 0, 0), FW - .004, FH - .004, FR - .002, None, 0, "Glas", "klarglas")
m.col.append(([[(x, y, z) for x, y in ((-FW / 2, -FH / 2), (FW / 2, -FH / 2), (FW / 2, FH / 2), (-FW / 2, FH / 2))] for z in (-.003, .003)]
              + [[(x, -FH / 2, -.003), (x, FH / 2, -.003), (x, FH / 2, .003), (x, -FH / 2, .003)] for x in (-FW / 2, FW / 2)]
              + [[(-FW / 2, y, -.003), (FW / 2, y, -.003), (FW / 2, y, .003), (-FW / 2, y, .003)] for y in (-FH / 2, FH / 2)], (0, 0, 0), GM["glass"]))
m.build()

m = M("Telefonkiosk_Ruin")                                            # knäckta stolpar, taket och plåtarna på marken
golv(m)
for sx, sz, h in ((-1, -1, .85), (1, -1, .45), (-1, 1, 1.7), (1, 1, 1.15)):
    hornstolpe(m, sx, sz, -.5, h)
m.box(-i_, .12, UN, 1.12, A - .048, A - .012, "Kiosk")
m.prism([(-.95, .02), (-.93, .0), (.55, .62), (.53, .66)], -.45, .5, "Kiosk")
m.prism([(-A - 1.15, .012), (-A - .18, .06), (-A - .18, .096), (-A - 1.15, .048)], -.62, .33, "Kiosk")
m.prism([(A + .1, .75), (A + 1.25, .012), (A + 1.25, .07), (A + .1, .81)], -.62, .62, "Mork", axis="z")
m.prism([(-.25, .355), (.0, .46), (-.04, .56), (-.29, .455)], -.2, .06, "Telefon")
for i in range(9):
    x, z, a = -.8 + (i * .71) % 1.7, -.9 + (i * .47) % 1.6, i * 2.1
    m.beam((x - cos(a) * .16, .03 + .03 * (i % 3), z - sin(a) * .16), (x + cos(a) * .16, .06 + .05 * (i % 2), z + sin(a) * .16), .07 + .03 * (i % 3), .012, ("Kiosk", "Mork", "Tra")[i % 3], ALL, None)
m.build()

# ================================================================== KORVKIOSK (lucka söderut, dörr på östra gaveln)
KX, KZ, KT, F, C = 2.30, 1.40, .12, .15, 2.55
HX0, HX1, HY0, HY1 = -1.75, .95, F + .95, F + 2.10
DH, DW = 2.135, 1.14
WM = lambda ut, inn: {"*": "Trim", ut: "Panel", inn: "Vit"}


def platta(m):
    m.box(-KX - .02, KX + .02, -.5, F - .002, -KZ - .02, KZ + .02, "Betong", col="concrete")
    m.box(-KX + KT, KX - KT, F - .001, F + .004, -KZ + KT, KZ - KT, "Golv", col=None)
    m.box(KX + .0205, KX + 1.25, -.5, F - .03, -.75, .75, "Betong", col="concrete")                        # utanför dörren
    m.box(-2.1, 1.3, -.5, .03, -KZ - 1.3, -KZ - .0205, "Betong", col="concrete")                           # där kunderna står


m = M("Korvkiosk")
platta(m)
zf, zb = -KZ, KZ
S_, N_, O_, V_ = WM("-z", "+z"), WM("+z", "-z"), WM("+x", "-x"), WM("-x", "+x")
m.box(-KX, HX0, F, C, zf, zf + KT, S_)
m.box(HX1, KX, F, C, zf, zf + KT, S_)
m.box(HX0, HX1, F, HY0, zf, zf + KT, S_)
m.box(HX0, HX1, HY1, C, zf, zf + KT, S_)
m.box(-KX, KX, F, C, zb - KT, zb, N_)
m.box(-KX, -KX + KT, F, C, zf + KT, zb - KT, V_)
m.box(KX - KT, KX, F, C, zf + KT, -DW / 2, O_)
m.box(KX - KT, KX, F, C, DW / 2, zb - KT, O_)
m.box(KX - KT, KX, F + DH, C, -DW / 2, DW / 2, O_)
for s_ in (-1, 1):                                                     # karm till den egna dörren: 1,01 m fri bredd
    m.box(KX - KT - .006, KX + .014, F - .006, F + 2.068, *sorted((s_ * .505, s_ * (DW / 2 - .0005))), "Trim", col="metal")
m.box(KX - KT - .006, KX + .014, F + 2.0685, F + DH - .0005, -DW / 2 + .0005, DW / 2 - .0005, "Trim", col="metal")
m.prt += [("door_ext", [(KX - KT / 2, F, -DW / 2), (KX - KT / 2, F, DW / 2), (KX - KT / 2, F + DH, DW / 2), (KX - KT / 2, F + DH, -DW / 2)], (1, 0, 0)),
          ("window", [(HX0, HY0, zf + KT / 2), (HX1, HY0, zf + KT / 2), (HX1, HY1, zf + KT / 2), (HX0, HY1, zf + KT / 2)], (0, 0, 1))]
m.box(-KX - .10, KX + .10, C + .0005, C + .16, -KZ - .10, KZ + .10, {"*": "Vit", "+y": "Papp"})
RT = C + .62                                                                   # skyltband runt taket
for x0, x1, z0, z1 in ((-KX - .14, KX + .14, -KZ - .14, -KZ - .1005), (-KX - .14, KX + .14, KZ + .1005, KZ + .14),
                       (-KX - .14, -KX - .1005, -KZ - .1, KZ + .1), (KX + .1005, KX + .14, -KZ - .1, KZ + .1)):
    m.box(x0, x1, C + .02, RT, z0, z1, "Rod")
bh, yb, LX, LZ = .46, C + .32, 2 * KX + .28, 2 * KZ + .28
bw = min(LX, bh * 10)
for yw, z in ((180, -KZ - .1425), (0, KZ + .1425)):
    m.bild(0, yb, z, bw, bh, yw, "band", "GrafikLjus")
    if LX - bw > .02:
        for sg in (-1, 1):
            m.bild(sg * (LX + bw) / 4, yb, z, (LX - bw) / 2, bh, yw, "band_tom", "GrafikLjus")
for yw, x in ((90, KX + .1425), (270, -KX - .1425)):
    m.bild(x, yb, 0, LZ, bh, yw, "band_tom", "GrafikLjus")
# röd list runt fasaden
for x0, x1, z0, z1 in ((-KX - .012, KX + .012, -KZ - .012, -KZ - .0005), (-KX - .012, KX + .012, KZ + .0005, KZ + .012), (-KX - .012, -KX - .0005, -KZ, KZ),
                       (KX + .0005, KX + .012, -KZ, -DW / 2 - .08), (KX + .0005, KX + .012, DW / 2 + .08, KZ)):
    m.box(x0, x1, F + .35, F + .62, z0, z1, "Rod", col=None)
# lucka: karm, disk utanpå, uppfälld lucka
for x0, x1, y0, y1 in ((HX0 - .05, HX0 + .003, HY0, HY1 + .05), (HX1 - .003, HX1 + .05, HY0, HY1 + .05), (HX0 + .0032, HX1 - .0032, HY1 - .003, HY1 + .0498)):
    m.box(x0, x1, y0, y1, -KZ - .025, -KZ + KT + .01, "Metall", col=None)
m.box(HX0 - .10, HX1 + .10, HY0 - .045, HY0 - .001, -KZ - .34, -KZ - .0125, "Rostfri")
m.box(HX0 + .002, HX1 - .002, HY0 + .0005, HY0 + .02, -KZ - .012, -KZ + KT + .02, "Rostfri", col=None)
for x in (HX0 + .1, -.4, HX1 - .1):
    m.prism([(-KZ - .30, HY0 - .0455), (-KZ - .013, HY0 - .0455), (-KZ - .013, HY0 - .30)], x - .015, x + .015, "Metall", L01, None)
fz, fy = -KZ - .03, HY1 + .055
m.prism([(fz, fy), (fz - 1.0, fy + .16), (fz - 1.0, fy + .195), (fz, fy + .035)], HX0 - .05, HX1 + .05, "Vit")
m.prism([(fz - .985, fy + .06), (fz - .9995, fy + .06), (fz - .9995, fy + .159), (fz - .985, fy + .1565)], HX0 - .055, HX1 + .055, "Rod", col=None)
for x in (HX0 - .035, HX1 + .035):
    m.beam((x, HY1 - .35, -KZ - .035), (x, fy + .085, fz - .55), .018, .018, "Metall", L01, None)
# affischer och öppettider
m.bild(1.62, F + 1.45, -KZ - .003, .60, .84, 180, "affisch_korv")
m.bild(-2.05, F + 1.62, -KZ - .003, .40, .20, 180, "oppet")
m.bild(-KX - .003, F + 1.45, .55, .60, .84, 270, "affisch_rulle")
m.bild(-KX - .003, F + 1.45, -.55, .60, .84, 270, "affisch_korv")
m.bild(KX + .003, F + 1.50, -1.0, .72, .48, 90, "meny")
# --- inredning
xi, zi = KX - KT, KZ - KT
FD, BD = -zi + .60, zi - .55                                                   # diskarnas framkanter, gång 1.41 m
m.box(-xi + .0005, 1.10, F + .0045, F + .86, -zi + .0005, FD - .04, "Vit")
m.box(-xi + .0005, 1.14, F + .8605, F + .90, -zi + .0005, FD, "Rostfri")
m.box(-xi + .0005, 1.40, F + .0045, F + .86, BD + .04, zi - .0005, "Vit")
m.box(-xi + .0005, 1.44, F + .8605, F + .90, BD, zi - .0005, "Rostfri")
for k in range(5):                                                             # skåpluckor mot gången
    x = -xi + .06 + k * .64
    m.box(x, x + .60, F + .10, F + .82, FD - .0395, FD - .028, "Trim", L0, None)
    m.box(x + .26, x + .34, F + .74, F + .755, FD - .0275, FD - .018, "Metall", L0, None)
    m.box(x, x + .60, F + .10, F + .82, BD + .028, BD + .0395, "Trim", L0, None)
    m.box(x + .26, x + .34, F + .74, F + .755, BD + .018, BD + .0275, "Metall", L0, None)
y = F + .9005
m.box(-1.55, -.85, y, y + .13, -zi + .10, -zi + .48, "Rostfri", L01)                                        # korvgrill
m.box(-1.52, -.88, y + .1305, y + .137, -zi + .13, -zi + .45, "Mork", L01, None)
for k in range(7):
    for x0 in (-1.47, -1.17):
        m.capsule(x0, x0 + .23, y + .152, -zi + .16 + k * .044, .017, "Korv", (10, 6, 6), L0)
m.box(-.70, -.30, y, y + .24, -zi + .12, -zi + .46, "Rostfri", L01)                                         # korvgryta
m.lathe([(.13, y + .2405), (.13, y + .262), (.02, y + .285)], "Metall", (16, 10, 8), "y", (-.50, 0, -zi + .29), L01)
m.lathe([(.018, y + .2855), (.018, y + .31)], "Mork", (8, 6, 6), "y", (-.50, 0, -zi + .29), L0)
m.kids += [["kassa", .55, y, -zi + .34, 0]]
for mt, x in (("Ketchup", .62), ("Gul", .72), ("Ketchup", -1.60), ("Gul", -1.50)):                        # senap och ketchup på utedisken
    m.lathe([(.032, HY0 - .0005), (.034, HY0 + .13), (.012, HY0 + .16), (.004, HY0 + .20)], mt, (12, 8, 6), "y", (x, 0, -KZ - .18), L01)
m.box(.36, .50, HY0 - .0005, HY0 + .10, -KZ - .24, -KZ - .12, "Metall", L0, None)                          # servettställ
m.box(.375, .485, HY0 + .1005, HY0 + .115, -KZ - .225, -KZ - .135, "Vit", L0, None)
# bakre bänken: stekbord med fläktkåpa, fritös, mikro, diskho
m.box(-1.50, -.70, y, y + .16, zi - .50, zi - .03, "Rostfri", L01)
m.box(-1.47, -.73, y + .1605, y + .168, zi - .47, zi - .06, "Mork", L01, None)
m.box(-.62, -.22, y, y + .20, zi - .50, zi - .03, "Rostfri", L01)
for q in (-.60, -.41):
    m.box(q, q + .17, y + .2005, y + .206, zi - .44, zi - .10, "Mork", L0, None)
m.prism([(zi - .55, F + 1.88), (zi - .0005, F + 1.88), (zi - .0005, F + 2.20), (zi - .25, F + 2.20), (zi - .55, F + 1.97)], -1.60, -.15, "Rostfri")
m.box(-1.05, -.75, F + 2.2005, C - .0005, zi - .24, zi - .004, "Rostfri", L01, None)
m.box(.0, .50, y, y + .29, zi - .42, zi - .04, "Vit", L01)
m.box(.02, .37, y + .04, y + .26, zi - .4265, zi - .4205, "Mork", L0, None)
m.box(.70, 1.25, y, y + .006, zi - .46, zi - .10, "Metall", L01, None)
m.box(.74, 1.21, y + .0065, y + .009, zi - .42, zi - .14, "Mork", L0, None)
m.lathe([(.014, y + .001), (.014, y + .26)], "Rostfri", (10, 8, 6), "y", (.97, 0, zi - .06), L01)
m.beam((.97, y + .245, zi - .06), (.97, y + .245, zi - .24), .022, .022, "Rostfri", L0, None)
# läskkyl i nordöstra hörnet, meny inne, barn
m.box(1.46, xi - .0005, F + .0045, F + 1.95, BD - .03, zi - .0005, "Vit")
m.bild(1.82, F + 1.02, BD - .033, .66, 1.40, 180, "kyl", "GrafikLjus")
m.bild(1.62, F + 1.55, -zi + .003, .78, .52, 0, "meny", "GrafikLjus")
m.bild(-KX + KT + .003, F + 1.65, .08, .90, .60, 90, "meny", "GrafikLjus")
m.kids += [["lampa", -.9, C - .001, 0, 0], ["lampa", .9, C - .001, 0, 0], ["slackare", 1.99, F + .50, -zi + .115, 0], ["kdorr", KX + .002, F, -.50, 270]]
# ventilation och jättekorven på taket
RY = C + .16
m.box(-1.8, -1.3, RY + .0005, RY + .55, .55, 1.0, "Metall")
m.lathe([(.10, RY + .5505), (.10, RY + .95)], "Metall", (14, 10, 8), "y", (-1.55, 0, .775))
m.lathe([(.17, RY + .98), (.02, RY + 1.08)], "Metall", (14, 10, 8), "y", (-1.55, 0, .775), L01)
for x in (-.75, .75):
    m.box(x - .05, x + .05, RY + .0005, RY + .60, -.95, -.85, "Metall", col=None)
    m.box(x - .04, x + .04, RY + .50, RY + .58, -1.14, -.66, "Metall", L01, None)
ky = RY + .80
m.capsule(-1.15, 1.15, ky - .02, -1.08, .22, "Brod", (22, 14, 8), flat=1.6)
m.capsule(-1.15, 1.15, ky - .02, -.72, .22, "Brod", (22, 14, 8), flat=1.6)
m.capsule(-1.50, 1.50, ky + .15, -.90, .20, "Korv", (24, 14, 8), flat=1.2)
Zz = [(-1.10 + i * .20, -.90 + (.085 if i % 2 else -.085)) for i in range(11)]                            # senapssträng
hy = ky + .15 + math.sqrt(.20 ** 2 - .085 ** 2) + .012
for (x0, z0), (x1, z1) in zip(Zz, Zz[1:]):
    p = ((x0 + x1) / 2, ky + .362, -.90)
    m.beam((x0, hy, z0), p, .05, .035, "Gul", L01, None)
    m.beam(p, (x1, hy, z1), .05, .035, "Gul", L01, None)
for x in (1.185, 1.315):                                                       # ögon och mun mot gatan
    m.lathe([(.045, -1.108), (.045, -1.02)], "Vit", (14, 10, 8), "z", (x, ky + .245, 0), L01)
    m.lathe([(.022, -1.114), (.022, -1.1085)], "Mork", (10, 8, 6), "z", (x, ky + .24, 0), L01)
for a, b in (((1.16, .150), (1.21, .115)), ((1.21, .115), (1.29, .115)), ((1.29, .115), (1.34, .150))):
    q = -1.10 if a[1] != b[1] else -1.104
    m.beam((a[0], ky + a[1], q), (b[0], ky + b[1], q), .03, .02, "Mork", L01, None)
P = [(ky - .2, -1.28), (ky + .35, -1.05), (ky + .35, -.75), (ky - .2, -.52)]
m.col.append(([[(x, a, z) for a, z in P] for x in (-1.4, 1.4)]
              + [[(-1.4, a, z), (1.4, a, z), (1.4, c, w), (-1.4, c, w)] for (a, z), (c, w) in zip(P, P[1:] + P[:1])], (0, ky + .05, -.9), GM["metal"]))
m.build()

# ---------------------------------------------------------------- ruin: låga väggrester, nedrasat tak, korven på marken
m = M("Korvkiosk_Dorr")                                               # vit plåtdörr: gångjärn i origo på yttersidan, bladet åt +x, tjockleken inåt (+z), öppnas mot -z
m.usage = (("", "DoorFireView"),)
m.box(.0, 1.0, .010, 2.060, .0, .042, {"*": "Vit", "-z": "Panel"}, col="metal")
m.box(.002, .998, .35, .62, -.004, -.0005, "Rod", col=None)               # samma röda list som på fasaden
for z0, z1 in ((-.003, -.0005), (.0425, .045)):
    m.box(.04, .96, .03, .27, z0, z1, "Metall", L01, None)              # sparkplåt
for y in (.18, 1.0, 1.80):
    m.lathe([(.010, y), (.010, y + .10)], "Metall", (10, 8, 6), "y", (.004, 0, -.008), L01)
for sg, z in ((-1, -.0005), (1, .0425)):                                 # trycke och skylt på båda sidor
    m.box(.905, .955, .92, 1.12, *sorted((z, z + sg * .006)), "Rostfri", L01, None)
    m.beam((.93, 1.05, z + sg * .0065), (.93, 1.05, z + sg * .055), .018, .018, "Rostfri", L01, None)
    m.box(.80, .942, 1.041, 1.059, *sorted((z + sg * .0555, z + sg * .072)), "Rostfri", L01, None)
m.build()

m = M("Korvkiosk_Ruin")
platta(m)
for x, w, h in ((-2.3, .5, 1.5), (-1.8, .45, .75), (-1.35, .7, .45), (-.65, .8, .30), (.15, .8, .55), (.95, .6, 1.05), (1.55, .75, 1.75)):
    m.box(x, x + w, F, F + h, -KZ, -KZ + KT, S_)
for x, w, h in ((-2.3, .6, 1.9), (-1.7, .8, 1.2), (-.9, .7, .6), (-.2, .9, .35), (.7, .8, .8), (1.5, .8, 1.3)):
    m.box(x, x + w, F, F + h, KZ - KT, KZ, N_)
m.box(-KX, -KX + KT, F, F + 1.1, -KZ + KT, .2, V_)
m.box(-KX, -KX + KT, F, F + .6, .2, KZ - KT, V_)
m.box(KX - KT, KX, F, F + .9, -KZ + KT, -DW / 2, O_)
m.box(KX - KT, KX, F, F + .5, DW / 2, KZ - KT, O_)
m.prism([(-2.15, F + 1.25), (1.2, F + .02), (1.2, F + .16), (-2.15, F + 1.39)], -1.12, 1.12, {"*": "Vit", 4: "Papp"}, axis="z")
m.prism([(-2.9, .031), (-1.45, F + .45), (-1.45, F + .53), (-2.9, .11)], -1.2, 1.0, "Rod")
m.box(-xi + .1, .2, F + .0045, F + .55, -zi + .01, -zi + .5, "Rostfri")
m.capsule(-.6, 2.4, .235, -2.55, .20, "Korv", (18, 10, 8), flat=1.2, col="metal")
m.capsule(-2.6, -1.3, .245, -2.25, .21, "Brod", (18, 10, 8), flat=1.6, col="metal")
for i in range(16):                                                            # spillror
    x, z, a, L, w = -2.0 + (i * 1.37) % 4.0, -1.1 + (i * .83) % 2.2, i * 1.9, .35 + (i % 4) * .14, .12 + (i % 3) * .07
    y = F + .06 + (i % 5) * .05
    m.beam((x - cos(a) * L / 2, y, z - sin(a) * L / 2), (x + cos(a) * L / 2, y + .07 * (i % 3), z + sin(a) * L / 2), w, .03, ("Panel", "Rod", "Metall", "Tra")[i % 4], ALL, "metal")
m.build()
spara()
