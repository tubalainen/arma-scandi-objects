r"""Gravlyktor och ljus (ärende 17): gjutjärnslykta med glas, två gravljus med plåtlock och en liten rund lykta. TAND=1 = tända, i skymning. Fram -y, z upp."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as d  # noqa: E402
TAND = bool(os.environ.get("TAND"))
t0 = time.time()
S = s.scen()
rng = random.Random(4)
if TAND:                                                                    # skymning
    S.world.node_tree.nodes["Background"].inputs[1].default_value = .012
    bpy.data.objects["sol"].data.energy *= .004
    S.view_settings.exposure = 2.2


def metall(namn, c0, c1, rost, tal, strav=.5, met=.4, sot=0., stank=.05):
    m = s.Nod(namn)
    P = m.pos()
    kt, ao = d.kanter(m, .0015, .02, .16), d.tatt(m, .02)
    g = m.mix(m.brus(P, 40, 5), c0, c1)
    g = m.mix(m.ma("MULTIPLY", kt, .35), g, tuple(min(1, x * 3.2 + .02) for x in c1))
    r = m.ramp(m.ma("ADD", m.brus(P, 26, 7, .66), m.ma("MULTIPLY", m.ma("SUBTRACT", 1., ao), .14), k=False), tal, tal + .05)
    g = m.mix(r, g, rost)
    g = m.mix(m.ma("MULTIPLY", m.ramp(m.upp(), .4, .9), m.ma("MULTIPLY", m.ramp(m.brus(P, 14, 6), .42, .68), .45)), g, (.13, .125, .10))      # damm och lav på ytor uppåt
    if sot:                                                                 # sot där röken går ut
        so = m.ramp(m.ma("ADD", d.zled(m, P), m.ma("MULTIPLY", m.ma("SUBTRACT", m.brus(P, 55, 5), .5, k=False), .030, k=False), k=False), sot, sot + .012)
        so = m.ma("MULTIPLY", so, m.ma("ADD", .55, m.ma("MULTIPLY", m.ma("SUBTRACT", 1., ao), .45), k=False))
        g = m.mix(m.ma("MULTIPLY", so, .82), g, (.012, .011, .010))
    j = d.stank(m, P, stank, 190)                                           # jord som regnet stänkt upp
    g = m.mix(m.ma("MULTIPLY", j, .74), g, m.mix(m.brus(P, 80, 3), (.075, .056, .036), (.150, .118, .080)))
    return m.ut(g, m.ma("ADD", strav, m.ma("MULTIPLY", m.ma("MAXIMUM", r, j), .35)), m.brus(P, 260, 4), .00025, met)


JARN = metall("gjutjarn", (.016, .017, .017), (.036, .037, .036), (.085, .046, .026), .60, sot=.268)
MASS = metall("massing", (.095, .062, .028), (.19, .125, .055), (.050, .058, .042), .50, .46, .75, sot=.143)
PLAT = [metall("lock%d" % i, (.21, .170, .10), (.30, .250, .15), (.10, .055, .030), .555, .48, .7, sot=z, stank=.03) for i, z in enumerate((.1715, .1225))]



def glas(namn, z0, z1):
    """Sotigt upptill, jordstänk och imma nertill, dammiga ränder emellan."""
    m = s.Nod(namn)
    P = m.pos()
    z = m.ma("DIVIDE", m.ma("SUBTRACT", d.zled(m, P), z0, k=False), z1 - z0, k=False)
    br_ = m.ma("MULTIPLY", m.ma("SUBTRACT", m.brus(P, 32, 5), .5, k=False), .55, k=False)
    so = m.ramp(m.ma("ADD", z, br_, k=False), .72, 1.18)
    jo = m.ramp(m.ma("ADD", z, br_, k=False), .16, -.12)
    m.p.inputs["IOR"].default_value = 1.12
    m._in(m.ma("SUBTRACT", 1., m.ma("ADD", m.ma("MULTIPLY", so, .30), m.ma("MULTIPLY", jo, .30))), m.p.inputs["Transmission Weight"])
    g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(P, 24, 6), .42, .68), .6), (.93, .95, .93), (.55, .54, .47))
    g = m.mix(m.ramp(so, .0, .62), m.mix(m.ramp(jo, .0, .60), g, (.105, .085, .058)), (.022, .019, .016))      # färgen byts innan glaset tätnar, annars blir halvsotet vitt
    return m.ut(g, m.ma("ADD", .05, m.ma("MULTIPLY", m.ma("MAXIMUM", so, jo), .35)))


GLAS, GLASRUND = glas("glas", .046, .216), glas("glas2", .034, .122)


def vax(namn, c, lys, zt, ute=False):
    """Stearin och tunn plast: släpper igenom ljus, lyser starkast närmast lågan."""
    m = s.Nod(namn)
    P = m.pos()
    m.p.inputs["Subsurface Weight"].default_value, m.p.inputs["Subsurface Radius"].default_value, m.p.inputs["Subsurface Scale"].default_value = .6, (1, .55, .3), .012
    g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(P, 30, 6), .45, .72), .35), c, tuple(x * .55 for x in c))
    zz = d.zled(m, P)
    if ute:                                                                 # plastbägaren: solblekt på ena sidan, jordstänk nertill, smuts i räfflorna
        nx = m.n("SeparateXYZ")
        m.l(m.n("NewGeometry").outputs["Normal"], nx.inputs[0])
        g = m.mix(m.ma("MULTIPLY", m.ramp(m.ma("SUBTRACT", 0., nx.outputs[1], k=False), -.1, .9), .30), g, tuple(.62 * x + .13 for x in c))
        g = m.mix(m.ma("MULTIPLY", d.drag(m, P, (150, 150, 9), .47, .64), .34), g, tuple(x * .42 + .02 for x in c))
        g = m.mix(m.ma("MULTIPLY", d.stank(m, P, .060, 170), .80), g, m.mix(m.brus(P, 80, 3), (.075, .056, .036), (.165, .130, .090)))
    else:                                                                   # öppen stearin: gulnad, damm och sot överst
        g = m.mix(m.ma("MULTIPLY", m.ramp(m.ma("ADD", zz, m.ma("MULTIPLY", m.brus(P, 70, 4), .016, k=False), k=False), zt - .010, zt + .008), .62), g, (.085, .066, .044))
        g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(P, 90, 5), .56, .66), .30), g, (.16, .13, .09))
    if TAND and lys:
        zz = d.zled(m, P)
        m._in((1., .06 + .42 * c[1] / c[0], .01 + .15 * c[2] / c[0]), m.p.inputs["Emission Color"])
        m._in(m.ma("MULTIPLY", m.ma("ADD", .10, m.ramp(zz, zt - .11, zt), k=False), lys * .085, k=False), m.p.inputs["Emission Strength"])
    return m.ut(g, .42, m.brus(P, 60, 4), .0006)


m = s.Nod("laga")
if TAND:
    m.p.inputs["Emission Color"].default_value, m.p.inputs["Emission Strength"].default_value = (1, .42, .10, 1), 3.2
LAGA = m.ut((1, .6, .2), .5)
VEKE = s.Nod("veke").ut((.012, .010, .009), .9)


def laga(x, y, z, sk=1.):
    d.trad([(x, y, z - .002), (x + .001, y, z + .006), (x + .003, y, z + .010 if not TAND else z + .008)], .0011, VEKE, 8)
    if TAND:
        d.svarvad([(.0004, 0), (.0040, .005), (.0055, .011), (.0044, .019), (.0022, .029), (.0004, .038)], x, y, z + .004, LAGA, 16)
        l = bpy.data.lights.new("l", "POINT")
        l.energy, l.color, l.shadow_soft_size = (.17 * sk), (1, .56, .22), .012
        o = bpy.data.objects.new("l", l)
        o.location = (x, y, z + .024)
        o.visible_camera = o.visible_glossy = o.visible_transmission = False
        S.collection.objects.link(o)


def nytt(f, x, y, rot, lut=0.):
    """Bygger en lykta i origo och ställer ut den."""
    fore = set(bpy.data.objects)
    f()
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Rotation(lut, 4, "X")
    for o in set(bpy.data.objects) - fore:
        o.matrix_world = M @ o.matrix_basis


def jarnlykta():
    """Fyrkantig gjutjärnslykta, 31 cm hög: fötter, profilerad sockel, fyra stolpar med glas, tak med luftspalt och knopp."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.svarvad([(.001, 0), (.010, .0), (.014, .005), (.012, .012), (.008, .018), (.012, .022)], sx * .056, sy * .056, 0, JARN, 20)
            d.lada(sx * .058 - .0055, sx * .058 + .0055, sy * .058 - .0055, sy * .058 + .0055, .046, .218, JARN, .002)
            d.svarvad([(.0075, 0), (.0090, .003), (.0075, .006)], sx * .058, sy * .058, .128, JARN, 16)
    for w, z0, z1 in ((.070, .020, .027), (.064, .027, .034), (.068, .034, .046), (.066, .216, .224), (.074, .224, .231)):
        d.lada(-w, w, -w, w, z0, z1, JARN, .0022)
    for v in range(4):                                                      # glas med list upptill och nedtill
        R = Matrix.Rotation(v * math.pi / 2, 4, "Z")
        for o in (d.lada(-.053, .053, -.0592, -.0568, .046, .216, GLAS, 0), d.lada(-.053, .053, -.062, -.055, .046, .052, JARN, .001), d.lada(-.053, .053, -.062, -.055, .210, .216, JARN, .001)):
            o.matrix_world = R
        for sx in (-1, 1):                                                  # gjutna bågar i hörnen
            o = d.trad([(sx * .053, -.0585, .176), (sx * .046, -.0585, .194), (sx * .030, -.0585, .206), (sx * .004, -.0585, .211)], .0026, JARN, 8, mjuk=5)
            o.matrix_world = R
    import bmesh
    prof = [(.082, .231), (.083, .236), (.060, .250), (.044, .263), (.034, .276), (.031, .279)]      # svängt tak i fyra fall
    b = bmesh.new()
    n = 28
    kv = lambda k: (lambda a: (math.cos(a) / max(abs(math.cos(a)), abs(math.sin(a))), math.sin(a) / max(abs(math.cos(a)), abs(math.sin(a)))))(2 * math.pi * (k + .5) / n)
    ringar = [[b.verts.new((r * kv(k)[0], r * kv(k)[1], h)) for k in range(n)] for r, h in s.spline([(r, h, 0) for r, h in prof], 4)[:, :2]]
    b.faces.new(ringar[0][::-1]), b.faces.new(ringar[-1])
    for p, q in zip(ringar, ringar[1:]):
        for k in range(n):
            b.faces.new((p[k], p[(k + 1) % n], q[(k + 1) % n], q[k]))
    d._ut(b, JARN)
    for v in range(4):
        for i in range(3):
            a = v * math.pi / 2
            o = d.lada(-.003 + (i - 1) * .014, .003 + (i - 1) * .014, -.0326, -.026, .279, .288, JARN, .0008)
            o.matrix_world = Matrix.Rotation(a, 4, "Z")
    d.lada(-.026, .026, -.026, .026, .279, .288, VEKE, 0)
    d.lada(-.037, .037, -.037, .037, .288, .293, JARN, .002)
    d.svarvad([(.030, 0), (.022, .005), (.010, .010), (.006, .014), (.010, .019), (.0115, .025), (.008, .031), (.001, .034)], 0, 0, .293, JARN, 28)
    VX = vax("ljus1", (.50, .445, .315), .9, .135)
    d.svarvad([(.001, .046), (.027, .046), (.0275, .050), (.0275, .128), (.0285, .134), (.0265, .1365), (.0235, .130), (.012, .127), (.001, .1265)], 0, 0, 0, VX, 36, form=lambda t: 1 + .012 * math.sin(6.28 * 3 * t))
    d.svarvad([(.001, .0535), (.028, .0530), (.036, .0505), (.041, .0480), (.042, .0465)], .003, -.004, 0, VX, 40, form=lambda t: 1 + .13 * math.sin(6.28 * 2 * t + 1) + .07 * math.sin(6.28 * 5 * t))      # pölen på botten
    for a, h in ((.7, .05), (1.5, .078), (2.9, .03), (4.1, .080), (4.4, .065), (5.5, .042)):                       # stearin som runnit
        d.trad([(.0275 * math.cos(a), .0275 * math.sin(a), .134), (.0285 * math.cos(a + .05), .0285 * math.sin(a + .05), .134 - h * .6), (.0285 * math.cos(a), .0285 * math.sin(a), .134 - h)], [.0022, .0026, .0034], VX, 10, mjuk=4)
    laga(0, 0, .1275)


def gravljus(c, h, r, lys, PLAT):
    """Gravljus: räfflad plastbägare med pressat, hålat plåtlock."""
    def f():
        raf = lambda t: 1 + .010 * math.cos(2 * math.pi * 30 * t)
        d.svarvad([(.001, 0), (r * .84, 0), (r * .88, .004), (r * .98, h * .88), (r, h * .90)], 0, 0, 0, vax("plast" + str(h), c, lys, h * .8, True), 240, form=raf)
        d.svarvad([(r * 1.00, h * .885), (r * 1.06, h * .885), (r * 1.06, h * .945), (r * 1.02, h * .955), (r * .92, h * .975)], 0, 0, 0, PLAT, 72, form=lambda t: 1 + .006 * math.cos(2 * math.pi * 48 * t))
        n, a_ = 360, 6                                                       # locket: sex droppformade hål
        import bmesh
        b = bmesh.new()
        rr = np.linspace(.92, .30, 61) * r
        zz = h * .975 + h * .055 * np.sin(np.linspace(0, math.pi / 2, 61))
        R = [[b.verts.new((q * math.cos(2 * math.pi * k / n), q * math.sin(2 * math.pi * k / n), w)) for k in range(n)] for q, w in zip(rr, zz)]
        for i in range(60):
            for k in range(n):
                t = (i - 30) / 20
                if abs(t) < 1 and abs((k + .5) % (n / a_) - n / a_ / 2) < (17 - 5 * t) * math.sqrt(1 - t * t):
                    continue
                b.faces.new((R[i][k], R[i][(k + 1) % n], R[i + 1][(k + 1) % n], R[i + 1][k]))
        me = bpy.data.meshes.new("lock")
        b.to_mesh(me), b.free()
        me.materials.append(PLAT), me.shade_smooth()
        o = bpy.data.objects.new("lock", me)
        S.collection.objects.link(o)
        q = o.modifiers.new("t", "SOLIDIFY")
        q.thickness = .0012
        d.svarvad([(r * .31, h * 1.028), (r * .31, h * 1.036), (r * .16, h * 1.044), (r * .10, h * 1.05), (.001, h * 1.052)], 0, 0, 0, PLAT, 36)
        laga(0, 0, h * .60, .75)
    return f


def rundlykta():
    """Låg rund mässingslykta med välvt glas, 19 cm."""
    d.svarvad([(.001, 0), (.052, 0), (.055, .004), (.052, .010), (.040, .014), (.036, .020), (.040, .025), (.046, .028), (.044, .034)], 0, 0, 0, MASS, 56)
    d.svarvad([(.040, .034), (.046, .048), (.050, .070), (.049, .092), (.043, .112), (.036, .122), (.034, .122), (.041, .111), (.047, .092), (.048, .070), (.044, .048), (.038, .034)], 0, 0, 0, GLASRUND, 56)
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        d.trad([(q * math.cos(a), q * math.sin(a), w) for q, w in ((.045, .030), (.0525, .050), (.055, .072), (.053, .095), (.046, .116), (.040, .126))], .0021, MASS, 10, mjuk=4)
    d.svarvad([(.034, .122), (.045, .121), (.047, .125), (.040, .131), (.028, .139), (.020, .150), (.019, .153), (.024, .155), (.021, .160), (.009, .165), (.0050, .1665), (.0046, .1680), (.0066, .1700), (.0070, .1725), (.0056, .1752), (.0030, .1768), (.0006, .1773)], 0, 0, 0, MASS, 56)
    d.trad([(.020 * math.cos(v), 0, .172 + .016 * math.sin(v)) for v in np.linspace(-.5, math.pi + .5, 17)], .0016, MASS, 8)
    VX = vax("ljus3", (.50, .445, .315), .9, .070)
    d.svarvad([(.001, .034), (.021, .034), (.0215, .066), (.0205, .068), (.017, .064), (.001, .0625)], 0, 0, 0, VX, 32)
    laga(0, 0, .063, .8)


# ---------------------------------------------------------------- gravplatsen: en låg häll med grus och kant, bara som bakgrund
STEN = s.stenmat("grav", .30, 1.0)
P_, F_ = d.sten((.74, .20, .78), 77, 60, .5, .06)
s.objekt("haell", d.vrid(P_, Matrix.Identity(4), (0, .30, .28)), F_, STEN, blender=True)
D = []
for i in range(1500):
    w = rng.uniform(.006, .015)
    P_, F_ = d.sten((w, w * .8, w * .65), i, 10, .3, .1, .38) if i < 24 else D[i % 24][3]
    if i < 24:
        D.append((None, None, None, (P_, F_)))
bas = [x[3] for x in D]
D = []
for i in range(4200):
    P_, F_ = bas[i % 24]
    M = Matrix.Rotation(rng.uniform(0, 6), 4, "Z") @ Matrix.Rotation(rng.uniform(0, 6), 4, "X")
    D.append((d.vrid(P_ * rng.uniform(.8, 1.5), M, (rng.uniform(-.46, .46), rng.uniform(-.36, .24), rng.uniform(-.006, .004))), F_, {"fro": rng.random()}))
m = s.Nod("grus")
P, f = m.pos(), m.attr("fro")
d.samla("grus", D, m.ut(m.mix(m.ramp(f, .55, .6), m.mix(f, (.11, .105, .10), (.24, .23, .215)), m.mix(f, (.12, .09, .075), (.26, .21, .18))), .88, m.brus(P, 200, 3), .001))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -.06, -.002))
bpy.context.object.scale = (.98, .66, 1)
m = s.Nod("jord")
bpy.context.object.data.materials.append(m.ut((.030, .025, .018), .95))
bpy.data.objects["mark"].location.z = -.012
for x0, x1, y0, y1 in ((-.54, .54, -.44, -.36), (-.54, -.46, -.36, .40), (.46, .54, -.36, .40)):
    d.lada(x0, x1, y0, y1, -.2, .055, STEN, .008)
nytt(jarnlykta, -.20, -.04, .32)
nytt(gravljus((.40, .365, .285), .175, .036, 1.0, PLAT[0]), .035, -.115, .4, .02)
nytt(gravljus((.235, .020, .016), .125, .033, 1.3, PLAT[1]), .135, -.205, 1.1, -.015)
nytt(rundlykta, .265, -.045, .5)
for i in range(26):                                                         # några löv som blåst in
    P_ = np.array([(math.cos(v) * .020 * (1 + .25 * math.cos(3 * v)), math.sin(v) * .012, .004 * math.sin(2 * v)) for v in np.linspace(0, 2 * math.pi, 14, endpoint=False)] + [(0, 0, -.002)])
    M = Matrix.Rotation(rng.uniform(0, 6), 4, "Z") @ Matrix.Rotation(rng.uniform(-.4, .4), 4, "X")
    x, y = rng.uniform(-.44, .44), rng.uniform(-.34, .20)
    q = s.Nod("lov%d" % (i % 3)) if i < 3 else None
    if q:
        q.ut(((.20, .085, .022), (.17, .115, .025), (.095, .050, .022))[i], .6)
    s.objekt("lov", d.vrid(P_, M, (x, y, .014)), [(k, (k + 1) % 14, 14) for k in range(14)], bpy.data.materials["lov%d" % (i % 3)], blender=True)
S.render.film_transparent = False
print("bygge", round(time.time() - t0), "s", flush=True)
B = "_tand" if TAND else ""
d.kor("gravljus" + B, "gravljus" + B, {"alla": ((-.28, -1.28, .52), (.02, -.05, .135), 60), "lykta": ((-.42, -.66, .30), (-.20, -.04, .155), 62), "ljus": ((.12, -.72, .30), (.09, -.15, .085), 62), "rund": ((.40, -.50, .24), (.262, -.045, .085), 60)})
print("KLAR", round(time.time() - t0), "s")
