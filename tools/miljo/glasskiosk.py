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
g = m.mix(m.brus(P, 6, 5), (.275, .245, .180), (.350, .318, .240))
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
        fore_d = set(bpy.data.objects)
        halva(ram((xl, YF - .035 - hN, OZ0 - .012), (1, 0, 0), (0, 1, 0)) @ Matrix.Diagonal((1, 1, -1, 1)), hN, DISK)
        for o in set(bpy.data.objects) - fore_d:                                # speglingen vänder ytorna inåt, och spelet ritar bara framsidor
            o.data.flip_normals()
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
import numpy as np  # noqa: E402
from form import brus3  # noqa: E402
from glasskiosk_tryck import RUTOR  # noqa: E402
fore_v = set(bpy.data.objects)
BANK = enkel("bank", (.27, .23, .165), (.36, .31, .225), .6)
VAGG = s.Nod("vagg")                                                        # pärlspont som en enda hel yta: fogarna målas och bakas som skuggning, smala lösa brädor blir prickiga i spelet
P_ = VAGG.pos()
sp_ = VAGG.n("SeparateXYZ")
VAGG.l(P_, sp_.inputs[0])
br_ = VAGG.ma("DIVIDE", VAGG.ma("ADD", sp_.outputs[0], BX, k=False), .0945, k=False)
fr_ = VAGG.ma("FRACT", br_, 0., k=False)
fog = VAGG.ramp(VAGG.ma("MINIMUM", fr_, VAGG.ma("SUBTRACT", 1., fr_, k=False), k=False), .055, .015)
q_ = VAGG.n("Mapping")
q_.inputs["Scale"].default_value = (30, 30, 1.6)
VAGG.l(P_, q_.inputs[0])
g = VAGG.mix(VAGG.ramp(VAGG.brus(q_.outputs[0], 1., 5), .3, .7), (.40, .37, .285), (.48, .45, .35))
g = VAGG.mix(VAGG.ma("MULTIPLY", VAGG.ramp(VAGG.brus(P_, 5, 6), .52, .75), .35), g, (.25, .215, .15))      # gulnat och handsmuts
g = VAGG.mix(VAGG.ma("MULTIPLY", fog, .80), g, (.115, .10, .075))
VAGG = VAGG.ut(g, .62, VAGG.ma("SUBTRACT", 1., fog), .004)
lada(-BX + .05, BX - .05, YB - .052, YB - .036, GO, VT, VAGG, None, 0)
lada(-1.02, .30, -.42, .10, GO, .865, FRYS, None, .004)                     # frysdisken: låda med öppen överdel, annars sticker locket upp genom glassen
for q in ((-1.02, .30, -.42, -.402), (-1.02, .30, .082, .10), (-1.02, -1.002, -.402, .082), (.282, .30, -.402, .082)):
    lada(*q, .86, .957, FRYS, None, .002)
STAL = enkel("stal", (.36, .36, .35), (.48, .48, .47), .32, .9, sk=20, d=.0006)
GLASR = s.Nod("burk")
GLASR.p.inputs["Transmission Weight"].default_value = 1
GLASR = GLASR.ut((.93, .95, .93), .04)
TRYCK = s.Nod("tryck")
ti_ = TRYCK.n("TexImage")
ti_.image = bpy.data.images.load(s.UTB + "/tryck.png")                       # python tools/miljo/glasskiosk_tryck.py gör den
P_ = TRYCK.pos()
TRYCK = TRYCK.ut(TRYCK.mix(TRYCK.ma("MULTIPLY", TRYCK.ramp(TRYCK.brus(P_, 22, 6), .45, .72), .30), ti_.outputs[0], (.24, .20, .14)), TRYCK.ma("ADD", .48, TRYCK.ma("MULTIPLY", TRYCK.brus(P_, 30, 4), .2)), TRYCK.brus(P_, 90, 3), .0003)
WELL = enkel("well", (.27, .185, .105), (.36, .255, .155), .85, sk=14, d=.0006)
PLAST = [enkel("pl" + str(i), c, tuple(q * .85 for q in c), .38, sk=8, d=.0003) for i, c in enumerate(((.45, .43, .38), (.085, .045, .028), (.36, .055, .055), (.07, .075, .08)))]
TYG = enkel("tyg", (.36, .355, .32), (.47, .465, .42), .95, sk=60, d=.0006)


def lathe(prof, x, y, z, mat, n=28, rect=None, vrid=0., M=None, sned=0.):
    """Svarvad form med tryck runt om: profilens första till sista punkt blir etikettens höjd. sned = kanten stiger ett varv, som en rullad strut."""
    n1, V, F, U = n + 1, [], [], []
    h0, h1 = min(h for _, h in prof), max(h for _, h in prof)
    for r, h in prof:
        for i in range(n1):
            a = 2 * math.pi * i / n + vrid
            V.append((x + r * math.cos(a), y + r * math.sin(a), z + h + sned * (i / n) * (r > .02)))
    for j in range(len(prof) - 1):
        for i in range(n):
            F.append((j * n1 + i, j * n1 + i + 1, (j + 1) * n1 + i + 1, (j + 1) * n1 + i))
    q = rect or (0, 0, 1, 1)
    me = bpy.data.meshes.new("v")
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        j, i = divmod(l.vertex_index, n1)
        uv.data[l.index].uv = (q[0] + (q[2] - q[0]) * i / n, q[1] + (q[3] - q[1]) * (prof[j][1] - h0) / max(h1 - h0, 1e-6))
    if M:
        me.transform(M)
    me.shade_smooth()
    o = obj("v", me, mat, 0)
    o.modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(42)
    return o


def lapp(p, u, v, rect, bukt=0., n=6):
    """Tryckt yta från hörnet p med sidorna u och v, lite buktig om det är papper."""
    p, u, v = Vector(p), Vector(u), Vector(v)
    nn, a, b, c, d = u.cross(v).normalized(), *rect
    k = n if bukt else 1
    me = bpy.data.meshes.new("t")
    me.from_pydata([p + u * i / k + v * j / k + nn * bukt * (math.sin(math.pi * i / k) * .6 - (j / k) ** 2 * .0 + (1 - j / k) ** 2 * .8) for j in range(k + 1) for i in range(k + 1)], [], [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(k) for i in range(k)])
    uv = me.uv_layers.new(name="UVMap")
    for l in me.loops:
        j, i = divmod(l.vertex_index, k + 1)
        uv.data[l.index].uv = (a + (c - a) * i / k, b + (d - b) * j / k)
    me.shade_smooth()
    return obj("t", me, TRYCK, 0)


def glassfarg(namn, a, b, prick=None):
    m = s.Nod(namn)
    P = m.pos()
    f = m.mix(m.ramp(m.brus(P, 26, 5), .3, .7), a, b)
    if prick:                                                               # bär, choklad eller vanilj
        f = m.mix(m.ma("MULTIPLY", m.ramp(m.cell(P, 95), .20, .12), m.ramp(m.brus(P, 30, 2), .42, .52)), f, prick)
    f = m.mix(m.ma("SUBTRACT", 1., sd.tatt(m, .02)), f, tuple(q * .55 for q in a))
    return m.ut(f, m.ma("ADD", .34, m.ma("MULTIPLY", m.brus(P, 60, 4), .4)), m.ma("ADD", m.brus(P, 160, 4), m.ma("MULTIPLY", m.brus(P, 420, 2), .5, k=False), k=False), .0025)


SORT = [glassfarg("hallon", (.50, .15, .19), (.62, .25, .27), (.26, .02, .05)), glassfarg("vanilj", (.66, .56, .36), (.74, .65, .45), (.10, .06, .03)), glassfarg("blabar", (.25, .17, .33), (.36, .27, .43), (.06, .03, .11)),
        glassfarg("choklad", (.115, .058, .032), (.175, .095, .055)), glassfarg("paron", (.50, .54, .28), (.60, .62, .38)), glassfarg("lakrits", (.075, .070, .072), (.13, .125, .125))]


def rundad(x0, x1, y0, y1, r, k=7):
    P = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        P += [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cy + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
    return P


ZL = .985                                                                   # frysens lock av stål: en ram kring kantinerna, så att inget täcker glassen
KX = [(-.982 + i * .212, -.982 + i * .212 + .200) for i in range(6)]
KY0, KY1 = -.385, -.045
for q in ((-1.03, .31, -.43, KY0 + .006), (-1.03, .31, KY1 - .006, .11), (-1.03, KX[0][0] + .006, KY0, KY1), (KX[5][1] - .006, .31, KY0, KY1), *((KX[i][1] - .006, KX[i + 1][0] + .006, KY0, KY1) for i in range(5))):
    lada(*q, ZL - .03, ZL, STAL, None, .002)
for i, (x0, x1) in enumerate(KX):                                           # kantiner med rullad kant och rundade hörn, glassen är skopad och avdragen
    V, F = [], []
    pf = ((-.004, ZL + .001), (-.006, ZL + .005), (0, ZL + .009), (.007, ZL + .007), (.010, ZL + .001), (.013, .90), (.030, .885))
    for d, z in pf:
        V += [(a, b, z) for a, b in rundad(x0 + d, x1 - d, KY0 + d, KY1 - d, .030)]
    n = len(V) // len(pf)
    F = [(j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a) for j in range(len(pf) - 1) for a in range(n)] + [tuple(range(len(V) - n, len(V)))]
    me = bpy.data.meshes.new("kant")
    me.from_pydata(V, [], F)
    me.shade_smooth()
    obj("kantin", me, STAL, 0).modifiers.new("e", "EDGE_SPLIT").split_angle = math.radians(50)
    nx, ny, m0 = 56, 92, .0125
    X, Y = np.meshgrid(np.linspace(x0 + m0, x1 - m0, nx), np.linspace(KY0 + m0, KY1 - m0, ny))
    fx, fy = (X - x0) / (x1 - x0), (Y - KY0) / (KY1 - KY0)
    P = np.stack([X, Y, np.full_like(X, i * 3.)], -1).reshape(-1, 3).astype(np.float32)
    NB = lambda sk, fr, d=3: brus3(P * np.array(sk, np.float32), fr, i * 7 + d, d).reshape(X.shape)
    rn = random.Random(140 + i)
    z = ZL + .004 + .020 * np.clip(fy * 1.25, 0, 1) + .014 * NB((9, 5, 1), 1., 3)
    vag = (X - x0) / .046 + 1.1 * NB((4, 7, 1), 1., 2) + rn.random()         # vikta strängar längs kantinen, som när man drar skopan mot sig
    z += .010 * (np.abs(np.sin(np.pi * vag)) ** .7 - .6)
    z += .0030 * NB((48, 90, 1), 1., 3)                                      # sönderslitna kanter
    cx, cy, rx, ry = rn.uniform(.40, .60), rn.uniform(.20, .34), rn.uniform(.30, .38), rn.uniform(.22, .32)      # grop där det är tagit mest, mot den som serverar eller kunden
    g_ = np.clip(1 - ((fx - cx) / rx) ** 2 - ((fy - cy) / ry) ** 2 + .22 * NB((14, 14, 1), 1., 2), 0, 1) ** .55
    z -= .060 * g_
    z += .012 * np.exp(-((((fx - cx) / rx) ** 2 + ((fy - cy) / ry) ** 2 - 1.05) / .22) ** 2) * (.4 + .6 * np.clip(NB((20, 20, 1), 1., 2) * 2 + .5, 0, 1))
    r_ = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - KY0, KY1 - Y)) - m0
    z -= .012 * np.exp(-r_ / .005)                                          # sjunker lite mot kanten
    hx, hy = np.abs(X - (x0 + x1) / 2) - ((x1 - x0) / 2 - .030), np.abs(Y - (KY0 + KY1) / 2) - ((KY1 - KY0) / 2 - .030)
    ute = np.hypot(np.clip(hx, 0, None), np.clip(hy, 0, None)) > .0185      # utanför de rundade hörnen
    ix = lambda j, k: j * nx + k
    F = [(ix(j, k), ix(j, k + 1), ix(j + 1, k + 1), ix(j + 1, k)) for j in range(ny - 1) for k in range(nx - 1) if not (ute[j, k] and ute[j + 1, k + 1] and ute[j, k + 1] and ute[j + 1, k])]
    me = bpy.data.meshes.new("glass")
    me.from_pydata(np.stack([X, Y, np.maximum(z, .915)], -1).reshape(-1, 3).tolist(), [], F)
    me.shade_smooth()
    obj("glass", me, SORT[i], 0)
    xk, v_ = (x0 + x1) / 2 + rn.uniform(-.012, .012), rn.uniform(-.12, .12)      # griffelkort på pinne, nedstucket baktill i glassen och vänt mot kunden
    M = Matrix.Translation((xk, KY1 - .040, ZL + .078)) @ Matrix.Rotation(v_, 4, "Z") @ Matrix.Rotation(math.radians(-14), 4, "X")
    lada(-.050, .050, -.0008, .0008, -.030, .030, PLAST[3], M, .0005), lada(-.004, .004, -.0008, .0008, -.085, -.028, PLAST[3], M, 0)
    o = lapp((-.049, -.0014, -.029), (.098, 0, 0), (0, 0, .058), RUTOR[f"kort{i}"])
    o.data.transform(M)
bom((-.395, -.225, .985), (-.44, -.418, 1.050), .016, .010, STAL), svarvad([(.012, 0), (.024, .008), (.027, .022), (.025, .022), (.001, .010)], -.390, -.200, .955, STAL, 20)      # skopan ligger kvar i glassen
V, F, kk = [], [], 9                                                        # nysskydd: böjt glas på två stag mellan disken och kunden
for j in range(kk + 1):
    t = j / kk
    y, z = -.425 + .13 * t ** 2.2, ZL + .012 + .235 * t
    V += [(-1.0, y, z), (.28, y, z)]
me = bpy.data.meshes.new("hyv")
me.from_pydata(V, [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(kk)])
me.shade_smooth()
obj("hyv", me, GLASR, 0)
for x in (-1.004, .284):
    for j in range(kk):
        bom((x, V[2 * j][1], V[2 * j][2]), (x, V[2 * j + 2][1], V[2 * j + 2][2] + .002), .010, .014, STAL, (0, 1, 0), .002)

RANN = s.Nod("strut")                                                       # rånstrut: våffelrutor i snett rutnät runt struten, ljusbrun med mörkare kant
P_ = RANN.pos()
sp_ = RANN.n("SeparateXYZ")
RANN.l(RANN.n("UVMap").outputs[0], sp_.inputs[0])
lin = lambda k1, k2: RANN.ma("ABSOLUTE", RANN.ma("SINE", RANN.ma("ADD", RANN.ma("MULTIPLY", sp_.outputs[0], k1 * math.pi, k=False), RANN.ma("MULTIPLY", sp_.outputs[1], k2 * math.pi, k=False), k=False), k=False), k=False)
rut = RANN.ma("MINIMUM", lin(9, 8), lin(9, -8), k=False)
fard = RANN.mix(RANN.brus(P_, 34, 4), (.40, .235, .100), (.56, .365, .180))
fard = RANN.mix(RANN.ma("MULTIPLY", RANN.ramp(RANN.brus(P_, 16, 3), .52, .70), .55), fard, (.30, .150, .055))      # gräddade fläckar
RANN = RANN.ut(RANN.mix(RANN.ma("MULTIPLY", RANN.ramp(rut, .30, .08), .45), fard, (.28, .150, .060)), .82, RANN.ma("MULTIPLY", RANN.ramp(rut, .0, .35), -1., k=False), .0012)
KART = [enkel("k" + str(i), c, tuple(q * .86 for q in c), .7, sk=5, d=.0004) for i, c in enumerate(((.50, .46, .36), (.40, .16, .14), (.17, .26, .20)))]
STRUT = [(.0008, 0), (.0040, .003), (.0330, .118), (.0342, .121), (.0325, .1212), (.0045, .012)]      # spetsen nedåt, tunn kant och ihålig


def strutar(x, y, z, n, upp=False, M=None):
    """Rånstrutar i varandra. upp = öppningen uppåt (i en låda eller ett ställ), annars stående på öppningen."""
    for j in range(n):
        T_ = Matrix.Translation((x + rng.uniform(-.0015, .0015), y + rng.uniform(-.0015, .0015), z + j * .0135)) @ Matrix.Rotation(rng.uniform(-.02, .02), 4, "X") @ (Matrix() if upp else Matrix.Translation((0, 0, .1265)) @ Matrix.Rotation(math.pi, 4, "X"))
        lathe(STRUT if j == n - 1 or upp and j == n - 1 or not upp and j == 0 or n < 4 else STRUT[1:5], 0, 0, 0, RANN, 22, None, rng.uniform(0, 6.3), (M or Matrix()) @ T_, .0055)


def bagare(x, y, z, n, mat=None):
    """Pappersbägare upp och ned i stapel: rullad kant, tryck runt om."""
    for j in range(n):
        q = (x + rng.uniform(-.0012, .0012), y + rng.uniform(-.0012, .0012), z + j * .0110)
        lathe([(.0400, .0015), (.0416, .0000), (.0428, .0015), (.0424, .0038), (.0404, .0042)], *q, KART[0], 26)
        v = rng.uniform(0, 6.3)
        a, b, c, d = RUTOR["bagare"]
        lathe([(.0402, .0042), (.0318, .0720)] if j == n - 1 else [(.0402, .0042), (.0386, .0170)], *q, mat or TRYCK, 26, (a, d, c, b) if j == n - 1 else (a, d, c, d + (b - d) * .19), v)
        if j == n - 1:
            lathe([(.0318, .0720), (.0302, .0722), (.0296, .0690), (.0008, .0690)], *q, KART[0], 26)


def burk(x, y, z, sort, niva):
    """Glasburk med lock och strössel eller krossade nötter."""
    svarvad([(.046, 0), (.050, .004), (.050, .118), (.046, .130), (.041, .136), (.041, .146), (.039, .146), (.039, .136), (.044, .129), (.047, .118), (.047, .008), (.001, .007)], x, y, z, GLASR, 28)
    svarvad([(.001, .008), (.0465, .009), (.0465, niva - .004), (.030, niva), (.001, niva + .004)], x, y, z, sort, 28)
    svarvad([(.044, .140), (.045, .142), (.045, .160), (.042, .164), (.012, .166), (.010, .170), (.013, .180), (.009, .187), (.001, .188)], x, y, z, STAL, 28)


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


def flaska(x, y, z, i, v):
    """Såsflaska med etikett och pump."""
    lathe([(.030, 0), (.0375, .004), (.0385, .012), (.0385, .150), (.036, .168), (.026, .186), (.0165, .194), (.0165, .206)], x, y, z, PLAST[1 + i], 28)
    lathe([(.0389, .040), (.0389, .134)], x, y, z, TRYCK, 28, RUTOR[f"sirap{i}"], v)
    lathe([(.0195, .203), (.0195, .222), (.012, .226), (.007, .228), (.007, .256), (.013, .258), (.013, .266), (.001, .268)], x, y, z, PLAST[0], 18)
    bom((x, y, z + .262), (x + .050 * math.cos(v), y + .050 * math.sin(v), z + .258), .011, .008, PLAST[0], kant=.002)


def bleckburk(x, y, z, r, h, k, v):
    lathe([(r - .002, 0), (r, .002), (r + .0012, .004), (r, .006)], x, y, z, STAL, 32), lathe([(r, .006), (r, h - .022)], x, y, z, TRYCK, 32, RUTOR[k], v)
    lathe([(r, h - .022), (r + .0022, h - .021), (r + .0022, h - .003), (r, h), (r - .006, h), (r - .008, h - .003), (.001, h - .002)], x, y, z, STAL, 32)


def kartong(x0, x1, y0, y1, z, h, tryck, oppen=True, v=0.):
    """Wellpapp med tjocklek och flikar som står ut åt olika håll."""
    M = Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, z)) @ Matrix.Rotation(v, 4, "Z")
    a, b, t = (x1 - x0) / 2, (y1 - y0) / 2, .004
    for q in ((-a, a, -b, -b + t), (-a, a, b - t, b), (-a, -a + t, -b, b), (a - t, a, -b, b)):
        lada(*q, 0, h, WELL, M, .0015)
    lada(-a, a, -b, b, 0, t, WELL, M, 0)
    if oppen:
        for (px, py, L_, B_, rv), lut in zip(((0, -b, 2 * a, .07, 0), (0, b, 2 * a, .07, math.pi), (-a, 0, 2 * b, .06, -math.pi / 2), (a, 0, 2 * b, .06, math.pi / 2)), (98, 74, 102, 131)):
            Q = M @ Matrix.Translation((px, py, h)) @ Matrix.Rotation(rv, 4, "Z") @ Matrix.Rotation(math.radians(lut), 4, "X")
            lada(-L_ / 2 + .003, L_ / 2 - .003, -.0015, .0015, 0, B_, WELL, Q, .001)
    else:
        lada(-a, a, -b, b, h - .001, h + .003, WELL, M, .001)
        o = lapp((-a - .0005, -.024, h + .0035), (2 * a + .001, 0, 0), (0, .048, 0), RUTOR["tejp"])
        o.data.transform(M)
    if tryck:
        o = lapp((-a + .008, -b - .0008, .012), (2 * a - .016, 0, 0), (0, 0, h - .024), RUTOR[tryck])
        o.data.transform(M)
    return M


STR = [strossel("s1", ((.55, .07, .07), (.62, .42, .06), (.10, .30, .12), (.62, .55, .42), (.10, .13, .36)), 210), strossel("s2", ((.09, .045, .025), (.14, .075, .04)), 230), strossel("s3", ((.45, .28, .12), (.56, .39, .20), (.33, .17, .07)), 150)]
zz0, zz1, yh = 1.325, 1.685, YB - .175
for z in (1.30, 1.66):                                                      # hyllor på smidda konsoler
    lada(-1.05, 1.05, YB - .30, YB - .052, z, z + .025, BANK)
    for x in (-.82, -.02, .80):
        lada(x - .012, x + .012, YB - .058, YB - .052, z - .16, z, JARN, None, .001), lada(x - .012, x + .012, YB - .27, YB - .052, z - .006, z, JARN, None, .001), bom((x, YB - .056, z - .14), (x, YB - .24, z - .004), .010, .006, JARN, (1, 0, 0), .001)
lada(-1.09, 1.09, .40, YB - .052, .86, .895, BANK, None, .006)              # arbetsbänk längs bakväggen med luckor under
for i in range(4):
    x = -1.085 + i * .5425
    lada(x + .004, x + .538, .435, .452, GO + .09, .85, INNE, None, .004), lada(x + .05, x + .49, .430, .436, GO + .14, .80, INNE, None, .004), svarvad([(.004, 0), (.004, .012), (.011, .018), (.009, .026), (.001, .028)], 0, 0, 0, JARN, 12).data.transform(Matrix.Translation((x + (.50 if i % 2 == 0 else .045), .430, .56)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
lada(-1.085, 1.085, .47, .50, GO, GO + .09, GRA)
# övre hyllan
strutar(-.96, yh, zz1, 7), strutar(-.875, yh + .03, zz1, 5), strutar(-.885, yh - .055, zz1, 8)
for i, x in enumerate((-.755, -.640, -.527)):
    burk(x, yh + (.012, -.022, .006)[i], zz1, STR[i], (.112, .078, .096)[i])
M_ = kartong(-.44, -.08, yh - .085, yh + .085, zz1, .125, "strut", True, .05)
for i, (a, b, n) in enumerate(((-.125, -.030, 3), (-.045, -.038, 2), (.035, -.030, 4), (.115, -.034, 2), (-.09, .040, 3), (-.005, .042, 3), (.08, .040, 2))):      # struten sticker upp ur lådan
    strutar(a, b, .012, n, True, M_)
for x, dy, n in ((.03, .02, 11), (.118, -.03, 7), (.128, .058, 13)):
    bagare(x, yh + dy, zz1, n)
bleckburk(.27, yh + .01, zz1, .062, .165, "kakao", 1.1), bleckburk(.41, yh - .015, zz1, .062, .165, "kaffe", 1.75)
flaska(.525, yh - .03, zz1, 0, -1.4), flaska(.612, yh + .02, zz1, 1, -1.9), flaska(.695, yh - .035, zz1, 0, -1.2)
kartong(.77, 1.02, yh - .08, yh + .09, zz1, .15, "servett", False, -.06)
# nedre hyllan
kartong(-1.02, -.70, yh - .09, yh + .09, zz0, .19, "strut", False, .03)
for x, dy, n in ((-.625, -.02, 12), (-.535, .03, 9), (-.530, -.062, 6)):
    bagare(x, yh + dy, zz0, n)
for k, (x, y, v) in enumerate(((-.43, -.02, .1), (-.30, .02, -.16), (-.365, 0, .05))):      # servettpaket, två bredvid varandra och ett ovanpå
    z = zz0 + (.071 if k == 2 else 0)
    M = Matrix.Translation((x, yh + y, z)) @ Matrix.Rotation(v, 4, "Z")
    lada(-.062, .062, -.062, .062, 0, .070, KART[0], M, .010)
    lapp((-.054, -.0630, .008), (.108, 0, 0), (0, 0, .054), RUTOR["servett"]).data.transform(M)
for x, dy, n in ((-.17, .02, 6), (-.085, -.04, 9)):
    strutar(x, yh + dy, zz0, n)
burk(.02, yh + .02, zz0, STR[1], .104), burk(.135, yh - .02, zz0, STR[2], .060)
bleckburk(.29, yh, zz0, .062, .165, "kakao", 2.0)
M_ = kartong(.42, .72, yh - .085, yh + .085, zz0, .11, None, True, -.05)
for a, b in ((-.09, -.04), (0, -.04), (.09, -.04), (-.09, .045), (0, .045), (.09, .045)):      # gräddpaket i lådan
    lada(a - .036, a + .036, b - .036, b + .036, .006, .165, KART[0], M_, .003), lapp((a - .035, b - .0372, .012), (.070, 0, 0), (0, 0, .145), RUTOR["mjolk"]).data.transform(M_)
bagare(.83, yh, zz0, 10), bagare(.92, yh - .02, zz0, 5)
# på bänken: termos, bunke med skopor, pappersrulle, handduk, lådor
lathe([(.055, 0), (.060, .004), (.062, .02), (.062, .235), (.056, .262), (.040, .280), (.040, .300), (.046, .302), (.046, .335), (.036, .345), (.001, .347)], .62, .64, .895, STAL, 32), bom((.682, .64, 1.09), (.735, .64, 1.075), .020, .014, PLAST[3]), bom((.735, .64, 1.080), (.735, .64, .960), .020, .014, PLAST[3]), bom((.735, .64, .965), (.680, .64, .950), .020, .014, PLAST[3])
lathe([(.050, 0), (.075, .004), (.098, .085), (.104, .092), (.107, .090), (.104, .087), (.094, .083), (.071, .010), (.001, .009)], -.40, .62, .895, STAL, 32)
for a, b in ((.4, .28), (2.3, .22)):
    bom((-.40 + .03 * math.cos(a), .62 + .03 * math.sin(a), .915), (-.40 + .13 * math.cos(a), .62 + .13 * math.sin(a), 1.02 + b * .1), .015, .010, STAL)
lathe([(.018, 0), (.058, .0), (.060, .004), (.060, .216), (.058, .220), (.018, .220), (.018, .001)], .30, .66, .902, TYG, 30), svarvad([(.075, 0), (.075, .006), (.008, .008), (.008, .245), (.014, .250), (.001, .262)], .30, .66, .895, STAL, 20)
kartong(-1.03, -.72, .52, .80, .895, .22, "strut", False, .06), kartong(.82, 1.05, .50, .78, .895, .17, "servett", False, -.08)
# bakväggen: klocka, almanacka och en handskriven lapp
yv = YB - .053
lathe([(.128, 0), (.134, .004), (.134, .024), (.126, .030), (.122, .026)], 0, 0, 0, JARN, 40, None, 0, Matrix.Translation((.62, yv, 2.06)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
a, b, c, d = RUTOR["klocka"]
n = 40
me = bpy.data.meshes.new("urtavla")
me.from_pydata([(.62 + .124 * math.cos(2 * math.pi * i / n), yv - .016, 2.06 + .124 * math.sin(2 * math.pi * i / n)) for i in range(n)], [], [tuple(range(n))])
uv = me.uv_layers.new(name="UVMap")
for l in me.loops:
    q = 2 * math.pi * l.vertex_index / n
    uv.data[l.index].uv = ((a + c) / 2 + (c - a) / 2 * .97 * math.cos(q), (b + d) / 2 + (d - b) / 2 * .97 * math.sin(q))
obj("urtavla", me, TRYCK, 0)
lapp((-.34, yv - .004, 1.93), (.20, 0, 0), (0, 0, .29), RUTOR["almanacka"], .006), lapp((-.06, yv - .003, 1.96), (.105, 0, .006), (-.008, 0, .14), RUTOR["lapp"], .008)
# förklädet på kroken: veck som faller från två punkter
nx, ny = 34, 40
U_, T_ = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, ny))
br = .055 + .125 * np.clip(T_ * 2.2, 0, 1) ** .7
Xf = .985 - .0 * T_ + 0 * U_
Pf = np.stack([U_ * 2, T_ * 2, np.zeros_like(U_)], -1).reshape(-1, 3).astype(np.float32)
Yf = .20 + U_ * br + .012 * brus3(Pf * 1.4, 1., 5, 2).reshape(U_.shape) * T_
veck = np.sin(U_ * 9.5 + 1.2 * brus3(Pf, 1., 9, 2).reshape(U_.shape)) * (.010 + .016 * T_) + .010 * brus3(Pf * 3, 1., 4, 3).reshape(U_.shape)
Zf = 1.82 - .74 * T_ - .05 * U_ ** 2 * (1 - T_) - .014 * np.sin(U_ * 5) * T_
me = bpy.data.meshes.new("forklade")
me.from_pydata(np.stack([BX - .075 - np.abs(veck) - .012, Yf, Zf], -1).reshape(-1, 3).tolist(), [], [(j * nx + k, j * nx + k + 1, (j + 1) * nx + k + 1, (j + 1) * nx + k) for j in range(ny - 1) for k in range(nx - 1)])
me.shade_smooth()
obj("forklade", me, TYG, 0).modifiers.new("t", "SOLIDIFY").thickness = .0025
bom((BX - .03, .20, 1.835), (BX - .115, .20, 1.850), .010, .010, JARN)
for o in set(bpy.data.objects) - fore_v:
    if o.data.materials[0].name != "burk":
        o.name = "varor_" + o.name
fore_ = set(bpy.data.objects)
if not STANGD:                                                              # på disken: servettställ av böjd plåt och strutställ
    M = Matrix.Translation((-.82, YF - .255, OZ0 - .008)) @ Matrix.Rotation(.10, 4, "Z")
    lada(-.075, .075, -.032, .032, 0, .002, STAL, M, .0008)
    for y in (-.032, .030):
        V, F = [], []
        for i in range(13):                                                 # rundad överkant
            a = math.pi * i / 12
            V += [(.062 * math.cos(a), y, .062 + .034 * math.sin(a)), (.062 * math.cos(a), y + .002, .062 + .034 * math.sin(a))]
        V += [(-.062, y, 0), (-.062, y + .002, 0), (.062, y, 0), (.062, y + .002, 0)]
        k = len(V) // 2
        F = [tuple(2 * i for i in range(k)), tuple(2 * i + 1 for i in range(k))[::-1]] + [(2 * i, 2 * i + 1, 2 * ((i + 1) % k) + 1, 2 * ((i + 1) % k)) for i in range(k)]
        me = bpy.data.meshes.new("stall")
        me.from_pydata(V, [], F)
        me.transform(M)
        obj("stall", me, STAL, 0)
    for i in range(9):                                                      # vikta servetter, lite olika höga och sneda
        Q = M @ Matrix.Translation((rng.uniform(-.004, .004), -.0245 + i * .0062, .002)) @ Matrix.Rotation(rng.uniform(-.06, .06), 4, "Y") @ Matrix.Rotation(rng.uniform(-.05, .05), 4, "X")
        lada(-.070, .070, -.0021, .0021, 0, .118 + rng.uniform(-.006, .006), KART[0], Q, .0018)
    lada(-.03, .17, YF - .30, YF - .18, OZ0 + .070, OZ0 + .074, STAL, None, .001)
    for x in (-.03, .167):
        lada(x, x + .003, YF - .30, YF - .18, OZ0 - .008, OZ0 + .072, STAL, None, .001)
    strutar(.025, YF - .24, OZ0 + .012, 1, True), strutar(.115, YF - .24, OZ0 + .012, 2, True)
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
K = {"fram": ((.2, -8.6, 1.70), (0, 0, 1.62), 52), "snett": ((-4.9, -6.6, 1.75), (0, -.2, 1.62), 52), "bak": ((5.6, 5.8, 2.1), (0, 0, 1.60), 50), "lucka": ((.35, -3.6, 1.62), (-.02, -.7, 1.52), 45), "disk": ((-.25, -1.75, 1.75), (-.36, -.2, 1.05), 40), "hylla": ((-.36, -1.5, 1.68), (-.36, .7, 1.62), 40), "krona": ((-1.5, -4.0, 2.2), (0, -1.3, 2.75), 60)}
sfx = "_stangd" if STANGD else ""
for v in V_:
    s.bild.ta(f"{s.UTB}/kiosk_{v}{sfx}.png", *K[v])
s.ark([f"{s.UTB}/kiosk_{v}{sfx}.png" for v in V_], f"{s.UTB}/glasskiosk{sfx}.jpg", 2)
print("KLAR", round(time.time() - t0), "s", len(bpy.data.objects), "delar")
