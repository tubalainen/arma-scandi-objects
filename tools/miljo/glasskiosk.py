r"""Glasskiosk med snickarglädje (ärende 17): eget ritad träkiosk i sent 1800-tals stil, halmgul med lövsågade detaljer. Luckan i två halvor: den övre blir skärmtak, den nedre blir disk.

    blender.exe -b --factory-startup --python tools\miljo\glasskiosk.py -- [bilder]
Fram är -Y, z upp. STANGD=1 = luckan stängd. Prislistan görs av glasskiosk_skylt.py."""
import bpy, math, os, random, sys, time
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as sd  # noqa: E402
V_ = (sys.argv[sys.argv.index("--") + 1:] + ["fram,snett,bak,lucka"])[0].split(",")
STANGD = bool(os.environ.get("STANGD"))
t0 = time.time()
S = s.scen()
rng = random.Random(8)


# ---------------------------------------------------------------- material: målat trä som stått ute några somrar
def farg(namn, c, slit=.5, smuts=1., slitplats=.12, tak=False):
    m = s.Nod(namn)
    P = m.pos()
    sep = m.n("SeparateXYZ")
    m.l(P, sep.inputs[0])
    mp = m.n("Mapping")
    mp.inputs["Scale"].default_value = (30, 30, 1.8)
    m.l(P, mp.inputs[0])
    ran = m.brus(mp.outputs[0], 1., 5)                                      # regnränder på höjden
    oi = m.n("ObjectInfo").outputs["Random"]
    ton = m.mix(m.ma("ADD", m.ma("MULTIPLY", m.brus(P, 2.2, 5), .7), m.ma("MULTIPLY", oi, .3)), tuple(x * .80 for x in c), tuple(min(1, x * 1.06) for x in c))
    nn = m.n("SeparateXYZ")
    m.l(m.n("NewGeometry").outputs["Normal"], nn.inputs[0])
    if smuts > .5:                                                          # blekt på solsidan (vänster) och framåt: matt och krämig, i stora sjok
        so = m.ma("MAXIMUM", m.ramp(m.ma("SUBTRACT", 0., nn.outputs[0], k=False), .35, .9), m.ma("MULTIPLY", m.ramp(m.ma("SUBTRACT", 0., nn.outputs[1], k=False), .5, .9), .45))
        ton = m.mix(m.ma("MULTIPLY", m.ma("MULTIPLY", so, m.ramp(m.brus(P, 1.3, 4), .34, .62)), .52), ton, tuple(.55 * x + .45 * (.33 * sum(c) + .10) for x in c))
        ton = m.mix(m.ramp(oi, .80, .84), ton, m.mix(1, ton, (.84, .83, .80), "MULTIPLY"))      # enstaka brädor har åldrats annorlunda
    ton = m.mix(m.ma("MULTIPLY", m.ramp(ran, .48, .72), .34 * smuts), ton, tuple(x * y for x, y in zip(c, (.52, .50, .44))))
    if smuts > .5 and not tak:                                              # rinnmärken: under takfoten, under fönsterbänkarna och under beslagen
        vag = m.ramp(m.ma("ABSOLUTE", nn.outputs[2]), .5, .3)
        zb = m.ma("ADD", sep.outputs[2], m.ma("MULTIPLY", m.brus(mp.outputs[0], 1.4, 3), .5, k=False), k=False)
        under = m.ramp(zb, 1.95, 2.45)
        bank = m.ma("MULTIPLY", m.ma("MULTIPLY", m.ramp(sep.outputs[2], .55, 1.02), m.ramp(sep.outputs[2], 1.09, 1.05)), m.ma("MULTIPLY", m.ramp(m.ma("ABSOLUTE", m.ma("SUBTRACT", sep.outputs[1], .10, k=False), k=False), .47, .40), m.ramp(m.ma("ABSOLUTE", nn.outputs[0]), .5, .8)))
        rr = m.ma("MULTIPLY", m.ma("MULTIPLY", sd.drag(m, P, (34, 34, .9), .45, .60), vag), m.ma("MAXIMUM", under, bank))
        ton = m.mix(m.ma("MULTIPLY", rr, .46 * min(1, smuts)), ton, (.105, .092, .062))
    if tak:                                                                 # plåttaket: ränder nedför fallet, matta blekta fält, lav och barrsmuts vid takfoten
        q_ = m.n("Mapping")
        q_.inputs["Scale"].default_value = (1.3, 24, 1.3)
        m.l(P, q_.inputs[0])
        rt = m.brus(q_.outputs[0], 1., 5)
        ton = m.mix(m.ma("MULTIPLY", m.ramp(rt, .47, .66), .50), ton, (.070, .042, .034))
        ton = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(P, 1.5, 5), .46, .66), .45), ton, (.235, .130, .108))
        ned_ = m.ramp(m.ma("ADD", sep.outputs[2], m.ma("MULTIPLY", rt, .7, k=False), k=False), 2.75, 2.25)
        ton = m.mix(m.ma("MULTIPLY", ned_, .55), ton, (.070, .066, .040))
        lv = m.ma("MULTIPLY", m.ramp(m.brus(P, 20, 6, .65), .60, .63), m.ramp(m.brus(P, 2., 3), .46, .60))
        ton = m.mix(lv, ton, (.27, .28, .20))
    else:
        zk = m.ma("SUBTRACT", sep.outputs[2], .18, k=False)
        ton = m.mix(m.ma("MULTIPLY", sd.stank(m, P, .62, 130, zk), min(.78, .60 * smuts)), ton, m.mix(m.brus(P, 9, 4), (.090, .072, .046), (.070, .076, .038)))      # jordstänk och alger nederst
    ao = m.n("AmbientOcclusion")
    ao.inputs["Distance"].default_value = .06
    ton = m.mix(m.ma("MULTIPLY", m.ramp(ao.outputs["AO"], .85, .35), .50), ton, tuple(x * .30 for x in c))      # smuts i hörn och fogar
    be = m.n("Bevel")
    be.inputs["Radius"].default_value = .006
    vp = m.n("VectorMath")
    vp.operation = "DOT_PRODUCT"
    m.l(be.outputs[0], vp.inputs[0]), m.l(m.n("NewGeometry").outputs["Normal"], vp.inputs[1])
    kant = m.ramp(vp.outputs["Value"], .985, .90)
    xx, yy, zz = sep.outputs
    mf = m.n("Mapping")
    mf.inputs["Scale"].default_value = (26, 26, 9)                          # flagorna är avlånga längs ådringen
    m.l(P, mf.inputs[0])
    fl_ = mf.outputs[0]
    ned = m.ma("MULTIPLY", m.ramp(zz, .95, .22), m.ramp(zz, .10, .24))      # nederst på väggen
    lu = m.ma("MULTIPLY", m.ma("MULTIPLY", m.ramp(zz, .90, 1.03), m.ramp(zz, 1.30, 1.10)), m.ma("MULTIPLY", m.ramp(xx, .42, .22), m.ramp(yy, -.60, -.70)))      # runt luckan och på disken
    nsep = m.n("SeparateXYZ")
    m.l(m.n("NewGeometry").outputs["Normal"], nsep.inputs[0])
    sol = m.ma("MULTIPLY", m.ramp(m.ma("SUBTRACT", 0., nsep.outputs[0], k=False), .5, .9), m.ramp(m.brus(P, 1.6, 3), .42, .60))      # solsidan (vänster), i sjok
    upp_ = m.ramp(nsep.outputs[2], .5, .9)                                  # vågräta ytor där vattnet blir stående
    spik = m.ma("MULTIPLY", m.ma("MAXIMUM", *(m.ma("MULTIPLY", m.ramp(m.ma("ABSOLUTE", m.ma("SUBTRACT", zz, q, k=False), k=False), .035, .006), 1.) for q in (.62, 2.08))), m.ramp(m.brus(P, 9., 2), .50, .60))      # två spikrader i panelen
    vat = m.ma("MAXIMUM", m.ma("MAXIMUM", ned, lu), m.ma("MAXIMUM", m.ma("MULTIPLY", sol, .42), m.ma("MAXIMUM", m.ma("MULTIPLY", upp_, .55), m.ma("MULTIPLY", spik, .75))))
    plats = m.ma("MULTIPLY", m.ma("MULTIPLY", vat, m.ma("ADD", .55, m.ma("MULTIPLY", m.ramp(m.brus(P, 3.1, 4), .38, .62), .45))), slit)
    flag = m.ma("MULTIPLY", m.ramp(m.ma("ADD", m.ma("ADD", m.brus(fl_, 1., 7, .60), m.ma("MULTIPLY", plats, .30, k=False), k=False), m.ma("MULTIPLY", kant, m.ma("ADD", .02, m.ma("MULTIPLY", plats, .14)), k=False), k=False), .715, .735), 1.)
    tra = m.mix(m.brus(mp.outputs[0], 4., 5), (.125, .105, .08), (.25, .22, .175))
    ton = m.mix(m.ma("MULTIPLY", flag, .9), ton, tra)
    h = m.ma("SUBTRACT", m.ma("MULTIPLY", m.brus(mp.outputs[0], 3., 4), .35, k=False), m.ma("MULTIPLY", flag, .6, k=False), k=False)
    return m.ut(ton, m.mix(flag, .52, .85), h, .0022)


def enkel(namn, a, b, strav=.6, metall=0., sk=9, d=.002):
    m = s.Nod(namn)
    P = m.pos()
    return m.ut(m.mix(m.ramp(m.brus(P, sk, 6), .32, .68), a, b), strav, m.brus(P, sk * 6, 4), d, metall)


GUL = farg("gul", (.53, .40, .185), .85, 1.35)
LIST = farg("list", (.43, .39, .29), 1.05, 1.35)
GRON = farg("gron", (.105, .165, .115), .95, 1.2)
INNE = farg("inne", (.47, .44, .34), .1, .3)
TAK = farg("tak", (.150, .060, .045), .15, .8, tak=True)
GRA = enkel("gra", (.10, .09, .075), (.23, .21, .175), .85)


def nott(namn, a, b, mitt, bredd, sten=False):
    """Gångyta: ljusare och slät där folk står (mitt = (x, y), bredd i meter), mörk och jordig i hörn och kanter."""
    m = s.Nod(namn)
    P = m.pos()
    oi = m.n("ObjectInfo").outputs["Random"]
    q = m.n("Mapping")
    q.inputs["Scale"].default_value = (60, 60, 60) if sten else (2.2, 60, 60)
    m.l(P, q.inputs[0])
    ad = m.brus(q.outputs[0], 1., 5)
    g = m.mix(m.ramp(ad, .32, .68), a, b)
    g = m.mix(1, g, m.mix(oi, (.78, .76, .73), (1.08, 1.06, 1.02)), "MULTIPLY")
    sp = m.n("SeparateXYZ")
    m.l(P, sp.inputs[0])
    dx, dy = (m.ma("DIVIDE", m.ma("SUBTRACT", sp.outputs[i], mitt[i], k=False), bredd[i], k=False) for i in (0, 1))
    av = m.ma("SQRT", m.ma("ADD", m.ma("MULTIPLY", dx, dx, k=False), m.ma("MULTIPLY", dy, dy, k=False), k=False), k=False)
    gang = m.ramp(m.ma("ADD", av, m.ma("MULTIPLY", m.ma("SUBTRACT", m.brus(P, 4, 5), .5, k=False), 1.1, k=False), k=False), 1.05, .45)
    g = m.mix(m.ma("MULTIPLY", gang, .62), g, m.mix(ad, (.215, .190, .150), (.335, .300, .245)))
    jord = m.ma("MULTIPLY", m.ma("SUBTRACT", 1., gang), m.ramp(m.brus(P, 7, 6), .40, .64))
    ao = sd.tatt(m, .07)
    g = m.mix(m.ma("MULTIPLY", m.ma("MAXIMUM", m.ma("MULTIPLY", jord, .60), m.ma("SUBTRACT", 1., ao)), .85), g, (.058, .048, .032))
    fot_ = m.ma("MULTIPLY", m.ramp(m.brus(P, 11, 3), .585, .62), m.ramp(m.brus(P, 48, 3), .42, .56))      # torkad lera från skor
    g = m.mix(m.ma("MULTIPLY", fot_, .55), g, (.120, .092, .060))
    return m.ut(g, m.ma("SUBTRACT", .90, m.ma("MULTIPLY", gang, .22)), ad, .0016)


GOLV = nott("golv", (.095, .086, .070), (.215, .195, .160), (-.12, -1.12), (.85, .42))
STEG = nott("steg", (.110, .106, .100), (.225, .215, .200), (.0, -1.55), (.42, .17), True)
m = s.Nod("disk")                                                           # disken: avtorkad men märkt av ringar, droppar och nött framkant
P = m.pos()
sp_ = m.n("SeparateXYZ")
m.l(P, sp_.inputs[0])
g = m.mix(m.brus(P, 6, 5), (.36, .325, .245), (.46, .425, .330))
rg_ = m.cell(P, 7.5)
g = m.mix(m.ma("MULTIPLY", m.ma("MULTIPLY", m.ramp(rg_, .27, .285), m.ramp(rg_, .325, .31)), .50), g, (.20, .125, .070))      # ringar efter bägare
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(P, 34, 4), .62, .66), .45), g, (.24, .105, .085))      # droppar
nt = m.ramp(m.ma("ADD", sp_.outputs[1], m.ma("MULTIPLY", m.brus(P, 13, 6), .16, k=False), k=False), -1.03, -1.10)
nt = m.ma("MAXIMUM", nt, m.ma("MULTIPLY", sd.kanter(m, .006, .01, .10), m.ramp(m.brus(P, 9, 5), .40, .55)))
q_ = m.n("Mapping")
q_.inputs["Scale"].default_value = (60, 3, 60)
m.l(P, q_.inputs[0])
g = m.mix(m.ma("MULTIPLY", nt, .85), g, m.mix(m.brus(q_.outputs[0], 1., 5), (.135, .110, .080), (.270, .225, .165)))
DISK = m.ut(g, m.ma("ADD", .42, m.ma("MULTIPLY", nt, .35)), m.brus(P, 40, 5), .0008)
STEN = s.stenmat("plint", .35)
JARN = enkel("jarn", (.03, .03, .03), (.075, .065, .055), .5, .6)
FRYS = enkel("frys", (.34, .35, .33), (.44, .45, .42), .35)
RAN = enkel("ran", (.33, .19, .075), (.48, .30, .13), .8, sk=40)
GLASB = [enkel("g" + str(i), c, tuple(x * .7 for x in c), .6, sk=30, d=.006) for i, c in enumerate(((.42, .055, .075), (.10, .06, .19), (.48, .33, .10), (.16, .075, .035)))]
RUTA = s.Nod("ruta")
RUTA.p.inputs["Transmission Weight"].default_value = 1
RUTA = RUTA.ut((.80, .88, .85), .06)
BIL = s.Nod("skylt")
ti = BIL.n("TexImage")
ti.image = bpy.data.images.load(s.UTB + "/prislista.png")                      # python tools/miljo/glasskiosk_skylt.py gör den
P_ = BIL.pos()
BIL = BIL.ut(BIL.mix(BIL.ma("MULTIPLY", BIL.ramp(BIL.brus(P_, 9, 6), .42, .70), .40), ti.outputs[0], (.20, .17, .11)), .55)


# ---------------------------------------------------------------- byggstenar
def obj(namn, me, mat, kant=.004):
    o = bpy.data.objects.new(namn, me)
    S.collection.objects.link(o)
    me.materials.clear(), me.materials.append(mat)
    if kant:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = kant, 2, "ANGLE"
    return o


def lada(x0, x1, y0, y1, z0, z1, mat, M=None, kant=.004):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    me = bpy.data.meshes.new("l")
    me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    if M:
        me.transform(M)
    return obj("l", me, mat, kant)


def bom(a, b, w, h, mat, upp=(0, 0, 1), kant=.004):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = Vector(upp)
    u = (u - d * u.dot(d)).normalized()
    M = Matrix((d.cross(u), u, d)).transposed().to_4x4()
    M.translation = a
    return lada(-w / 2, w / 2, -h / 2, h / 2, 0, (b - a).length, mat, M, kant)


def lovsag(kurvor, tj, M, mat, kant=.002):
    """Lövsågat trä: första kurvan är ytterkanten, resten är hål. Ritat i x, y; M ställer upp det."""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", tj / 2 - kant, kant, 1
    for K in kurvor:
        sp = cu.splines.new("POLY")
        sp.points.add(len(K) - 1)
        for p, q in zip(sp.points, K):
            p.co = (q[0], q[1], 0, 1)
        sp.use_cyclic_u = True
    o = bpy.data.objects.new("c", cu)
    S.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o)
    bpy.data.objects.remove(o)
    me.transform(M)
    return obj("snitt", me, mat, 0)


def ring(x, y, r, n=14, fl=1.):
    return [(x + r * math.cos(2 * math.pi * i / n), y + fl * r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def bage(x0, y0, x1, y1, h, n=8):
    """Punkter från (x0, y0) mot (x1, y1) på en båge som buktar h."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    return [(x0 + dx * t + dy / L * h * 4 * t * (1 - t), y0 + dy * t - dx / L * h * 4 * t * (1 - t)) for t in [i / n for i in range(n)]]


def svarvad(prof, x, y, z, mat, n=24):
    v = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z + h) for r, h in prof for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))]
    me = bpy.data.meshes.new("s")
    me.from_pydata(v, [], f)
    me.shade_smooth()
    o = obj("s", me, mat, 0)
    o.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(38)
    return o


def ram(o, u, v):
    """Matris: ritningens x längs u, y längs v, djupet ut från dem."""
    u, v = Vector(u).normalized(), Vector(v).normalized()
    M = Matrix((u, v, u.cross(v))).transposed().to_4x4()
    M.translation = o
    return M


# ---------------------------------------------------------------- mått
BX, YF, YB, GO, VT = 1.15, -.72, .92, .24, 2.28                             # halva bredden, framvägg, bakvägg, golv, väggens överkant
LU = math.radians(43)
NOCK = VT + BX * math.tan(LU)
YV = -1.34                                                                  # verandans framkant (stolparnas mitt)
OX0, OX1, OZ0, OZM, OZ1 = -.98, .24, 1.06, 1.52, 1.99                       # luckans öppning
for x in (-BX + .08, BX - .08):                                             # plintar
    for y in (YV, YF + .05, YB - .08):
        lada(x - .12, x + .12, y - .12, y + .12, -.55, .10 + rng.uniform(-.01, .01), STEN, None, .02)
for y in (YV, YF, YB):                                                      # syllar
    lada(-BX - .02, BX + .02, y - .05, y + .05, .10, GO - .03, GRON)
for x in (-BX, BX):
    lada(x - .05, x + .05, YV, YB, .10, GO - .03, GRON)
for i in range(6):                                                          # verandans golv: tiljor
    y = YV - .10 + i * .112
    lada(-BX - .07, BX + .07, y, y + .106, GO - .03, GO + rng.uniform(-.002, .002), GOLV)
lada(-BX, BX, YF, YB, GO - .03, GO, GRA)
lada(-.62, .62, YV - .42, YV - .12, -.40, .125, STEG, None, .025)           # trappsten


# ---------------------------------------------------------------- väggar: stående panel med täcklister
def panel(M, x0, x1, z0, topp, hal=()):
    """Vägg i ritningens x, y. topp(x) = överkanten. hal = (x0, x1, y0, y1)."""
    n = round((x1 - x0) / .128)
    b = (x1 - x0) / n
    for i in range(n + 1):
        for bred, dj0, dj1, x in ((b * .497, -.022, 0, x0 + (i + .5) * b), (.021, 0, .017, x0 + i * b)):
            if x > x1 + .001 or x + bred > x1 + .03:
                continue
            a, c = max(x0, x - bred), min(x1, x + bred)
            bitar = [(z0, None)]
            for hx0, hx1, hy0, hy1 in hal:
                if c > hx0 + .002 and a < hx1 - .002:
                    if a < hx0 - .002 or c > hx1 + .002:                    # brädan sågas runt hålet: del utanför
                        for p, q in ((a, hx0), (hx1, c)):
                            if q - p > .004:
                                lada(p, q, hy0, hy1, dj0, dj1, GUL, M, .002)
                    bitar = [(z0, hy0), (hy1, None)]
            for u, w in bitar:
                e = rng.uniform(-.0015, .0015)
                za, zb = (w, w) if w else (topp(a), topp(c))
                v = [(a, u, dj0 + e), (c, u, dj0 + e), (c, zb, dj0 + e), (a, za, dj0 + e), (a, u, dj1 + e), (c, u, dj1 + e), (c, zb, dj1 + e), (a, za, dj1 + e)]
                me = bpy.data.meshes.new("p")
                me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
                me.transform(M)
                obj("p", me, GUL, .003)


gavel = lambda x: NOCK - abs(x) * math.tan(LU) - .02
FR = ram((0, YF, 0), (1, 0, 0), (0, 0, 1))
BA = ram((0, YB, 0), (-1, 0, 0), (0, 0, 1))
HO = ram((BX, 0, 0), (0, 1, 0), (0, 0, 1))
VA = ram((-BX, 0, 0), (0, -1, 0), (0, 0, 1))
rak = lambda x: VT
FON = (-.33, .33, 1.10, 1.86)                                               # sidofönster, läge längs väggen från y = .10
panel(FR, -BX, BX, GO, gavel, [(OX0, OX1, OZ0, OZ1)])
panel(BA, -BX, BX, GO, gavel, [(-.42, .42, GO + .001, 2.12)])
panel(HO, YF, YB, GO, rak, [(FON[0] + .10, FON[1] + .10, FON[2], FON[3])])
panel(VA, -YB, -YF, GO, rak, [(FON[0] - .10, FON[1] - .10, FON[2], FON[3])])
lada(-BX + .03, BX - .03, YB - .05, YB - .03, GO, VT, INNE, None, 0)       # innerväggar
for x in (-1, 1):
    q = sorted((x * (BX - .03), x * (BX - .05)))
    lada(*q, YF + .03, -.24, GO, VT, INNE, None, 0), lada(*q, .44, YB - .03, GO, VT, INNE, None, 0), lada(*q, -.24, .44, GO, 1.10, INNE, None, 0), lada(*q, -.24, .44, 1.86, VT, INNE, None, 0)
lada(-BX + .03, BX - .03, YF + .03, YB - .03, VT, VT + .02, INNE, None, 0)
for x in (-1, 1):                                                           # hörnbrädor
    for y, u in ((YF, -1), (YB, 1)):
        q = sorted((x * (BX - .085), x * (BX + .024)))
        lada(*q, *sorted((y, y + u * .026)), GO, VT, LIST), lada(*sorted((x * BX, x * (BX + .024))), *sorted((y - u * .095, y + u * .026)), GO, VT, LIST)


def foder(M, x0, x1, y0, y1, krona=True, bank=True):
    """Foder runt en öppning, med lövsågat krön."""
    w = .085
    lada(x0 - w, x0, y0 - .01, y1, .0, .030, LIST, M), lada(x1, x1 + w, y0 - .01, y1, .0, .030, LIST, M)
    lada(x0 - w - .02, x1 + w + .02, y1, y1 + .080, .0, .036, LIST, M), lada(x0 - w - .045, x1 + w + .045, y1 + .080, y1 + .100, .0, .062, LIST, M)
    if bank:
        lada(x0 - w - .03, x1 + w + .03, y0 - .045, y0 - .01, .0, .070, LIST, M)
    if krona:                                                               # krönet: två svängda vingar med en droppe i mitten
        L, c = (x1 - x0) / 2 + w, (x0 + x1) / 2
        hal = [ring(c, .072, .020), ring(c - .10, .040, .013), ring(c + .10, .040, .013)]
        K = [(c - L, 0)] + [(c + L, 0)] + bage(c + L, .018, c + .13, .062, -.022) + bage(c + .13, .062, c + .045, .105, .016) + bage(c + .045, .118, c, .160, -.010, 5) + bage(c, .160, c - .045, .118, -.010, 5) + bage(c - .045, .105, c - .13, .062, .016) + bage(c - .13, .062, c - L, .018, -.022) + [(c - L, .018)]
        N_ = M @ Matrix.Translation((0, y1 + .100, .020))
        lovsag([K] + hal, .022, N_, GRON)


foder(FR, OX0, OX1, OZ0, OZ1, True, False)
SX = {"h": .10, "v": -.10}
for M, k in ((HO, "h"), (VA, "v")):
    x0, x1, y0, y1 = FON[0] + SX[k], FON[1] + SX[k], FON[2], FON[3]
    foder(M, x0, x1, y0, y1)
    for a, b, c, d in ((x0, x0 + .05, y0, y1), (x1 - .05, x1, y0, y1), (x0, x1, y0, y0 + .055), (x0, x1, y1 - .05, y1), ((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1), (x0, x1, y0 + .47, y0 + .50)):
        lada(a, b, c, d, -.030, .004, GRON, M)
    lada(x0, x1, y0, y1, -.016, -.012, RUTA, M, 0)
# dörren baktill: speglar, handtag
foder(BA, -.42, .42, GO + .01, 2.12, True, False)
lada(-.42, .42, GO, 2.12, -.030, -.004, GRON, BA)
for y0, y1 in ((.38, .98), (1.12, 1.98)):
    for a, b, c, d in ((-.32, .32, y0, y0 + .03), (-.32, .32, y1 - .03, y1), (-.32, -.29, y0, y1), (.29, .32, y0, y1)):
        lada(a, b, c, d, -.004, .012, GRON, BA)
bom(BA @ Vector((.36, 1.05, 0)), BA @ Vector((.36, 1.05, .05)), .018, .018, JARN), bom(BA @ Vector((.37, 1.05, .05)), BA @ Vector((.25, 1.05, .05)), .018, .022, JARN)

# ---------------------------------------------------------------- veranda: svarvade stolpar, bärlina, lövsågade konsoler
STP = [(.050, 0), (.050, .34), (.054, .345), (.054, .36), (.036, .375), (.047, .41), (.036, .44), (.030, .47), (.043, .75), (.047, 1.05), (.041, 1.32), (.031, 1.50), (.040, 1.52), (.031, 1.545), (.050, 1.565), (.050, 1.58)]
LIN = 2.10
for x in (-BX + .06, BX - .06):
    lada(x - .052, x + .052, YV - .052, YV + .052, GO, GO + .34, LIST), svarvad([p for p in STP if p[1] >= .34], x, YV, GO, LIST)
    lada(x - .052, x + .052, YV - .052, YV + .052, GO + 1.58, LIN + .02, LIST)
    lada(x - .068, x + .068, YV - .068, YV + .068, GO + .33, GO + .355, GRON), lada(x - .068, x + .068, YV - .068, YV + .068, GO + 1.57, GO + 1.595, GRON)
lada(-BX - .06, BX + .06, YV - .055, YV + .055, LIN, LIN + .13, LIST)
for x in (-1, 1):
    lada(*sorted((x * (BX - .115), x * (BX - .005))), YV, YF, LIN, LIN + .13, LIST)


def konsol(M, r=.40):
    """Kvartsbåge med spiral och hål."""
    K = [(0, 0), (r, 0), (r, -.035)] + bage(r, -.035, .16, -.13, .045) + bage(.16, -.13, .115, -.20, .012, 5) + bage(.115, -.20, .035, -r, .035) + [(.035, -r), (0, -r)]
    return lovsag([K, ring(.075, -.075, .038, 18), ring(.185, -.058, .020), ring(.062, -.185, .020), ring(.270, -.040, .012), ring(.036, -.275, .010)], .032, M, GRON)


for x, d in ((-BX + .112, 1), (BX - .112, -1)):
    konsol(ram((x, YV, LIN), (d, 0, 0), (0, 0, 1)))
    konsol(ram((-math.copysign(BX - .06, d), YV + .052, LIN), (0, 1, 0), (0, 0, 1)), .36)
n = 17                                                                      # fris av svarvade pinnar och en våglist
for i in range(1, n):
    x = -.66 + 1.32 * i / n
    svarvad([(.007, 0), (.013, .018), (.007, .036), (.007, .072), (.013, .090), (.007, .108)], x, YV, LIN - .108, LIST, 10)
lada(-.66, .66, YV - .014, YV + .014, LIN - .136, LIN - .106, GRON)

# ---------------------------------------------------------------- taket: falsad plåt på läkt
UT_, YF2, YB2, TJ = .30, YV - .24, YB + .24, .045
ct, st = math.cos(LU), math.sin(LU)
Lt = (BX + UT_) / ct
for sx in (-1, 1):
    M = ram((0, 0, NOCK + .055), (sx * ct, 0, -st), (0, sx * 1., 0) if sx > 0 else (0, 1, 0))
    up = 1 if (M.to_3x3() @ Vector((0, 0, 1))).z > 0 else -1
    lada(0, Lt, YF2, YB2, *sorted((-up * TJ, 0)), LIST, M)
    lada(-.0, Lt + .025, YF2 - .025, YB2 + .025, *sorted((0, up * .006)), TAK, M, .002)
    N = 6
    for i in range(N + 1):
        y = YF2 + .0 + (YB2 - YF2) * i / N
        lada(0, Lt + .02, y - .006, y + .006, *sorted((up * .004, up * .034)), TAK, M, .002)
    for i in range(9):                                                      # sparrändar under takfoten
        y = YF2 + .12 + (YB2 - YF2 - .24) * i / 8
        lada(Lt - .42, Lt - .035, y - .022, y + .022, *sorted((-up * TJ, -up * (TJ + .075))), LIST, M)
    lada(Lt - .02, Lt + .0, YF2, YB2, *sorted((up * .0, -up * .095)), LIST, M)
    # vindskivor: lövsågade med uddar och hål
    for y, u in ((YF2 - .012, -1), (YB2 + .012, 1)):
        n = 11
        b = (Lt - .04) / n
        K, hal = [(0, .060), (Lt, .060), (Lt, -.065)], []
        for i in range(n):
            x = Lt - .02 - i * b
            K += bage(x, -.075, x - b / 2, -.150, .016, 5) + bage(x - b / 2, -.150, x - b, -.075, .016, 5)
            hal += [ring(x - b / 2, -.080, .021), ring(x - b, -.034, .010, 10)]
        K += [(.02, -.075), (0, -.055)]
        lovsag([K] + hal[:-1], .024, ram((0, y, NOCK + .020), (sx * ct, 0, -st), (sx * st, 0, ct)), GRON)
        bom((0, y + u * .016, NOCK + .078), (sx * Lt * ct, y + u * .016, NOCK + .078 - Lt * st), .036, .030, LIST, (0, 0, 1))
bom((0, YF2 - .02, NOCK + .070), (0, YB2 + .02, NOCK + .070), .11, .030, TAK)
for y in (YF2 - .012, YB2 + .012):                                          # spira med hängande droppe
    svarvad([(.004, -.44), (.022, -.42), (.030, -.385), (.016, -.355), (.026, -.33), (.026, -.02), (.034, .0), (.034, .09), (.020, .105), (.026, .14), (.036, .185), (.026, .23), (.010, .26), (.012, .34), (.002, .46)], 0, y, NOCK + .03, GRON, 18)
    K = [(-.44, 0), (.44, 0)] + bage(.44, -.012, .16, -.10, -.05) + bage(.16, -.10, 0, -.17, .03) + bage(0, -.17, -.16, -.10, .03) + bage(-.16, -.10, -.44, -.012, -.05)      # gavelns sol
    lovsag([K, ring(0, -.085, .030, 18), ring(.105, -.060, .020), ring(-.105, -.060, .020), ring(.200, -.040, .013), ring(-.200, -.040, .013)], .022, ram((0, y, NOCK - .37), (1, 0, 0), (0, 0, 1)), GRON)
    lada(-.45, .45, y - .016, y + .016, NOCK - .372, NOCK - .335, LIST)
# namnskylt i gaveln
K = [(-.46, -.105), (.46, -.105)] + bage(.46, -.105, .46, .105, -.035) + [(.46, .105)] + bage(.40, .105, -.40, .105, -.045, 14) + [(-.46, .105)] + bage(-.46, .105, -.46, -.105, -.035)
M = ram((0, YV - .075, 2.40), (1, 0, 0), (0, 0, 1))
lovsag([K], .024, M, GRON)
cu = bpy.data.curves.new("t", "FONT")
cu.body, cu.align_x, cu.align_y, cu.size, cu.extrude, cu.space_character = "GLASS", "CENTER", "CENTER", .215, .005, 1.12
cu.font = bpy.data.fonts.load(os.environ.get("TYP", "C:/Windows/Fonts/georgiab.ttf"))
o = bpy.data.objects.new("t", cu)
S.collection.objects.link(o)
me = bpy.data.meshes.new_from_object(o)
bpy.data.objects.remove(o)
me.transform(M @ Matrix.Translation((0, .012, .016)))
obj("text", me, LIST, 0)
for x in (-.36, .36):
    lada(x - .012, x + .012, YV - .062, YV - .05, 2.22, 2.31, JARN)

# ---------------------------------------------------------------- luckan: övre halvan fälls upp, nedre fälls ned till disk
def halva(M, h, inne=None):
    """Luckhalva i ritningens x 0..B, y 0..h; utsidan mot +z."""
    B = OX1 - OX0 - .012
    n = 9
    for i in range(n):
        lada(i * B / n + .001, (i + 1) * B / n - .001, 0, h, 0, .020, GUL, M, .002)
    for a, b, c, d in ((0, B, 0, .06), (0, B, h - .06, h), (0, .07, 0, h), (B - .07, B, 0, h)):
        lada(a, b, c, d, .019, .036, GRON, M)
    lada(0, B, .0, h, -.004, 0, inne or INNE, M, 0)
    for x in (.18, B - .18):
        lada(x - .016, x + .016, .02 if h > .465 else .02, h * .72, .036, .041, JARN, M, .001)


hU, hN = OZ1 - OZM - .004, OZM - OZ0 - .004
xl = OX0 + .006


def luckan(STANGD):
    fore = set(bpy.data.objects)
    if STANGD:
        halva(ram((xl, YF - .004, OZM + .002), (1, 0, 0), (0, 0, 1)), hU), halva(ram((xl, YF - .004, OZ0 + .002), (1, 0, 0), (0, 0, 1)), hN)
        lada(-.40, -.34, YF - .052, YF - .040, OZM - .07, OZM + .07, JARN)
    else:
        a = math.radians(12)                                                    # övre halvan: nästan vågrät, lutar lite nedåt utåt
        d = Vector((0, -math.cos(a), -math.sin(a)))
        halva(ram(Vector((xl, YF - .035, OZ1 - .01)) + d * hU, (1, 0, 0), -d), hU)
        for x in (OX0 + .06, OX1 - .06):                                        # stag
            bom((x, YF - .02, OZ1 - .30), Vector((x, YF - .035, OZ1 - .03)) + d * (hU - .06), .012, .012, JARN)
        halva(ram((xl, YF - .035 - hN, OZ0 - .012), (1, 0, 0), (0, 1, 0)) @ Matrix.Diagonal((1, 1, -1, 1)), hN, DISK)
        for x in (OX0 + .14, OX1 - .14):
            konsol(ram((x, YF - .03, OZ0 - .052), (0, -1, 0), (0, 0, 1)), .36)
    for o in set(bpy.data.objects) - fore:
        o.name = ("stangd" if STANGD else "oppen") + "_" + o.name


BADE = bool(os.environ.get("BADE"))                                         # båda lägena i samma fil, till saga_spel.py
for q in (False, True) if BADE else (STANGD,):
    luckan(q)
lada(OX0, OX1, YF - .02, YF + .16, OZ0 - .035, OZ0 - .008, DISK)
# ---------------------------------------------------------------- prislistan och en liten blombräda utan blommor
SW, SH = .60, .84
SM = ram((.70, YF - .030, 1.52), (1, 0, 0), (0, 0, 1))
lada(-SW / 2, SW / 2, -SH / 2, SH / 2, -.014, .0, LIST, SM)
me = bpy.data.meshes.new("pl")
me.from_pydata([(-SW / 2, -SH / 2, .001), (SW / 2, -SH / 2, .001), (SW / 2, SH / 2, .001), (-SW / 2, SH / 2, .001)], [], [(0, 1, 2, 3)])
uv = me.uv_layers.new()
for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
    uv.data[i].uv = q
me.transform(SM)
obj("pl", me, BIL, 0)
for a, b, c, d in ((-SW / 2 - .03, SW / 2 + .03, SH / 2, SH / 2 + .035), (-SW / 2 - .03, SW / 2 + .03, -SH / 2 - .035, -SH / 2), (-SW / 2 - .035, -SW / 2, -SH / 2, SH / 2), (SW / 2, SW / 2 + .035, -SH / 2, SH / 2)):
    lada(a, b, c, d, -.014, .016, GRON, SM)
# ---------------------------------------------------------------- inredning
lada(-1.02, .30, -.42, .10, GO, .98, FRYS, None, .02)                       # frysdisken
lada(-1.03, .31, -.43, .11, .98, 1.01, JARN, None, .004)
for z in (1.30, 1.66):
    lada(-1.0, 1.0, YB - .30, YB - .06, z, z + .025, GRA)
import numpy as np  # noqa: E402
from form import brus3  # noqa: E402
STAL = enkel("stal", (.36, .36, .35), (.48, .48, .47), .32, .9, sk=20, d=.0006)
GLASR = s.Nod("burk")
GLASR.p.inputs["Transmission Weight"].default_value = 1
GLASR = GLASR.ut((.93, .95, .93), .04)


def glassfarg(namn, a, b, prick=None):
    m = s.Nod(namn)
    P = m.pos()
    f = m.mix(m.ramp(m.brus(P, 26, 5), .3, .7), a, b)
    if prick:                                                               # bär, choklad eller vanilj
        f = m.mix(m.ma("MULTIPLY", m.ramp(m.cell(P, 95), .20, .12), m.ramp(m.brus(P, 30, 2), .42, .52)), f, prick)
    m.p.inputs["Subsurface Weight"].default_value, m.p.inputs["Subsurface Radius"].default_value, m.p.inputs["Subsurface Scale"].default_value = .25, (1, .7, .5), .006
    return m.ut(f, .55, m.ma("ADD", m.brus(P, 160, 4), m.ma("MULTIPLY", m.brus(P, 420, 2), .5, k=False), k=False), .0025)


SORT = [glassfarg("hallon", (.50, .15, .19), (.62, .25, .27), (.26, .02, .05)), glassfarg("vanilj", (.66, .56, .36), (.74, .65, .45), (.10, .06, .03)), glassfarg("blabar", (.25, .17, .33), (.36, .27, .43), (.06, .03, .11)),
        glassfarg("choklad", (.115, .058, .032), (.175, .095, .055)), glassfarg("paron", (.50, .54, .28), (.60, .62, .38)), glassfarg("lakrits", (.075, .070, .072), (.13, .125, .125))]
for i in range(6):                                                          # kantiner av stål med glass och skopspår
    x0, x1, y0, y1 = -.985 + i * .212, -.985 + i * .212 + .196, -.375, -.045
    for q in ((x0, x1, y0, y0 + .012), (x0, x1, y1 - .012, y1), (x0, x0 + .010, y0, y1), (x1 - .010, x1, y0, y1)):
        lada(*q, .95, 1.024, STAL, None, .003)
    nx, ny = 46, 76
    X, Y = np.meshgrid(np.linspace(x0 + .008, x1 - .008, nx), np.linspace(y0 + .010, y1 - .010, ny))
    fx, fy = (X - x0) / (x1 - x0), (Y - y0) / (y1 - y0)
    P = np.stack([X * 1., Y * 1., np.full_like(X, i * 3.)], -1).reshape(-1, 3).astype(np.float32)
    kull = (np.clip(4 * fx * (1 - fx), 0, 1) ** .5) * (np.clip(4 * fy * (1 - fy), 0, 1) ** .4)
    z = 1.004 + .030 * kull + .006 * brus3(P * 14, 1., i, 3).reshape(X.shape)
    rn = random.Random(40 + i)
    for k in range(rn.randint(2, 4)):                                       # skopans drag: en ränna med vall i änden
        cx, a_ = rn.uniform(.28, .72), rn.uniform(-.25, .25)
        ya, yb = rn.uniform(.02, .20), rn.uniform(.55, .92)
        u = (X - (x0 + cx * (x1 - x0)) - a_ * (Y - y0)) / .031
        r_ = np.clip(1 - u * u, 0, 1) ** .5
        lag_ = np.clip((fy - ya) / .10, 0, 1) * np.clip((yb - fy) / .06, 0, 1)
        z -= .026 * r_ * lag_ * (1 + .10 * np.sin(Y * 520 + k))
        z += .012 * np.exp(-((fy - yb) / .035) ** 2) * np.exp(-u * u * .8) + .006 * np.exp(-((np.abs(u) - 1.08) / .16) ** 2) * lag_
    me = bpy.data.meshes.new("glass")
    me.from_pydata(np.stack([X, Y, np.maximum(z, .966)], -1).reshape(-1, 3).tolist(), [], [(j * nx + k, j * nx + k + 1, (j + 1) * nx + k + 1, (j + 1) * nx + k) for j in range(ny - 1) for k in range(nx - 1)])
    me.shade_smooth()
    obj("glass", me, SORT[i], 0)
bom((-.40, -.20, 1.030), (-.44, -.415, 1.085), .016, .010, STAL), svarvad([(.012, 0), (.024, .008), (.027, .022), (.025, .022), (.001, .010)], -.395, -.175, 1.012, STAL, 20)      # skopan ligger kvar

RANN = s.Nod("strut")                                                       # rånstrut: rutor i ytan
P_ = RANN.pos()
W_ = RANN.n("TexChecker")
rk = RANN.cell(P_, 150, "DISTANCE_TO_EDGE")
RANN = RANN.ut(RANN.mix(RANN.ramp(rk, .10, .02), RANN.mix(RANN.brus(P_, 30, 4), (.44, .25, .095), (.58, .36, .16)), (.29, .145, .05)), .8, RANN.ma("MULTIPLY", RANN.ramp(rk, .0, .14), -1., k=False), .001)
KART = [enkel("k" + str(i), c, tuple(q * .86 for q in c), .7, sk=5, d=.0004) for i, c in enumerate(((.50, .46, .36), (.40, .16, .14), (.17, .26, .20)))]


def strutar(x, y, z, n):
    """Strutar upp och ned, trädda i varandra."""
    for j in range(n):
        dx, dy = rng.uniform(-.0015, .0015), rng.uniform(-.0015, .0015)
        svarvad([(.0335, 0), (.0345, .004), (.0345, .017), (.0315, .020), (.0035, .128), (.001, .130)], x + dx, y + dy, z + j * .0215, RANN, 20)


def bagare(x, y, z, n, mat):
    """Pappersbägare upp och ned i stapel, med vikt kant."""
    for j in range(n):
        svarvad([(.0420, 0), (.0438, .002), (.0438, .005), (.0418, .007), (.0320, .070), (.0305, .070), (.0300, .066), (.001, .066)], x + rng.uniform(-.001, .001), y, z + j * .0125, mat, 24)


def burk(x, y, z, sort, niva):
    """Glasburk med lock och strössel eller krossade nötter."""
    svarvad([(.046, 0), (.050, .004), (.050, .118), (.046, .130), (.041, .136), (.041, .146), (.039, .146), (.039, .136), (.044, .129), (.047, .118), (.047, .008), (.001, .007)], x, y, z, GLASR, 28)
    svarvad([(.001, .008), (.0465, .009), (.0465, niva - .004), (.030, niva), (.001, niva + .004)], x, y, z, sort, 28)
    svarvad([(.044, .140), (.045, .142), (.045, .160), (.042, .164), (.012, .166), (.010, .170), (.013, .180), (.009, .187), (.001, .188)], x, y, z, JARN if niva > .09 else STAL, 28)


def strossel(namn, farger, sk):
    m = s.Nod(namn)
    P = m.pos()
    c = m.n("TexVoronoi")
    c.inputs["Scale"].default_value = sk
    m.l(P, c.inputs["Vector"])
    sp = m.n("SeparateColor")
    m.l(c.outputs["Color"], sp.inputs[0])
    f = farger[0]
    for i, q in enumerate(farger[1:]):
        g = (i + 1) / len(farger)
        f = m.mix(m.ramp(sp.outputs[0], g - .001, g + .001), f, q)
    f = m.mix(m.ramp(c.outputs["Distance"], .35, .75), f, (.03, .02, .015))
    return m.ut(f, .5, m.ma("SUBTRACT", 1., c.outputs["Distance"]), .003)


STR = [strossel("s1", ((.55, .07, .07), (.62, .42, .06), (.10, .30, .12), (.62, .55, .42), (.10, .13, .36)), 210), strossel("s2", ((.09, .045, .025), (.14, .075, .04)), 230), strossel("s3", ((.45, .28, .12), (.56, .39, .20), (.33, .17, .07)), 150)]
zz0, zz1, yh = 1.325, 1.685, YB - .175
for x, n in ((-.88, 9), (-.78, 7), (-.68, 11), (.52, 8)):
    strutar(x, yh + rng.uniform(-.03, .03), zz1, n)
for i, x in enumerate((-.50, -.36, -.22)):
    burk(x, yh + rng.uniform(-.015, .015), zz1, STR[i], (.112, .078, .096)[i])
for x, n, k in ((-.02, 9, 0), (.10, 6, 0), (.22, 11, 1), (.34, 7, 2)):
    bagare(x, yh, zz1, n, KART[k])
for x, n, k in ((-.90, 10, 0), (-.79, 7, 0), (-.25, 8, 2)):
    bagare(x, yh, zz0, n, KART[k])
lada(-.66, -.36, YB - .275, YB - .10, zz0, zz0 + .15, KART[0], None, .003), lada(-.663, -.357, YB - .278, YB - .097, zz0 + .11, zz0 + .154, KART[1], None, .003)      # kartong med servetter
burk(-.12, yh, zz0, STR[1], .104), burk(.0, yh, zz0, STR[2], .060)
for x, n in ((.14, 10), (.24, 6)):
    strutar(x, yh, zz0, n)
fore_ = set(bpy.data.objects)
if not STANGD:                                                              # på disken: servettställ och strutställ
    lada(-.88, -.76, YF - .30, YF - .22, OZ0 + .010, OZ0 + .075, KART[0], None, .002), lada(-.885, -.755, YF - .306, YF - .300, OZ0, OZ0 + .06, STAL, None, .001), lada(-.90, -.74, YF - .32, YF - .20, OZ0 - .008, OZ0 + .010, GRA)
    lada(-.02, .16, YF - .30, YF - .18, OZ0 + .055, OZ0 + .065, GRA), lada(-.02, -.005, YF - .30, YF - .18, OZ0 - .008, OZ0 + .06, GRA), lada(.145, .16, YF - .30, YF - .18, OZ0 - .008, OZ0 + .06, GRA)
    for x in (.03, .11):
        svarvad([(.001, -.066), (.0035, -.064), (.031, .042), (.0345, .045), (.0345, .060), (.031, .060), (.001, .0)], x, YF - .24, OZ0 + .065, RANN, 24)
for o in set(bpy.data.objects) - fore_:
    o.name = "oppen_" + o.name
# ---------------------------------------------------------------- löv och barr som blåst in: hörnen, längs väggen, trappstenen, takfoten. Inget där folk går
rl = random.Random(31)
SK = sd.lovmat()
PL = []
for i in range(150):                                                        # verandans hörn och längs väggen, tätast i vinkeln
    sx = rl.choice((-1, -1, 1))
    a, c = rl.random() ** 2.2, rl.random() ** 2.2
    PL.append(((sx * (BX - .05 - a * .62), YF - .04 - c * .34, GO + .002), (0, 0, 1)))
for i in range(26):
    PL.append(((rl.uniform(-.60, .60), YV - .15 - rl.random() ** 1.6 * .10, .126), (0, 0, 1)))
for i in range(70):                                                         # taket: vid falsarna och nere vid takfoten
    sx, t = rl.choice((-1, 1)), 1 - rl.random() ** 2.0 * .8
    y = YF2 + (YB2 - YF2) * rl.randint(1, N - 1) / N + rl.choice((-1, 1)) * rl.uniform(.014, .040)
    PL.append(((sx * Lt * ct * t * .985, y, NOCK + .064 - Lt * st * t * .985), (sx * st, 0, ct)))
sd.skrap("skrap", PL, 5, SK, .45)
L = bpy.data.objects.new("inne", bpy.data.lights.new("inne", "AREA"))
L.data.energy, L.data.size, L.location = 9, .6, (-.2, .2, 2.2)
S.collection.objects.link(L)
bpy.ops.wm.save_as_mainfile(filepath=s.UTB + ("/glasskiosk_spel.blend" if BADE else "/glasskiosk.blend"), compress=True)
if BADE:
    sys.exit()
K = {"fram": ((.2, -8.6, 1.70), (0, 0, 1.62), 52), "snett": ((-4.9, -6.6, 1.75), (0, -.2, 1.62), 52), "bak": ((5.6, 5.8, 2.1), (0, 0, 1.60), 50), "lucka": ((.35, -3.6, 1.62), (-.02, -.7, 1.52), 45), "krona": ((-1.5, -4.0, 2.2), (0, -1.3, 2.75), 60)}
sfx = "_stangd" if STANGD else ""
for v in V_:
    s.bild.ta(f"{s.UTB}/kiosk_{v}{sfx}.png", *K[v])
s.ark([f"{s.UTB}/kiosk_{v}{sfx}.png" for v in V_], f"{s.UTB}/glasskiosk{sfx}.jpg", 2)
print("KLAR", round(time.time() - t0), "s", len(bpy.data.objects), "delar")
