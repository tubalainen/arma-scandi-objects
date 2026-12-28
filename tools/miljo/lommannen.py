r"""Lommannen, steg 2: bygg ihop statyn av delarna från lom_pose.py och rendera skissen.

    blender.exe -b --factory-startup --python tools\miljo\lommannen.py -- <mapp med huvud/byxor/rock.npz> <bildprefix> [bilder]
Fram är -Y. Måtten är kroppens egna (1,7 m); SKALA gör figuren 2,2 m hög."""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild
ARG = sys.argv[sys.argv.index("--") + 1:]
IN, UT = ARG[:2]
BILDER = ARG[2].split(",") if len(ARG) > 2 else ["fram", "sida", "bak", "snett", "ansikte", "silhuett"]
bpy.ops.wm.read_factory_settings(use_empty=True)
bild.scen((800, 1100), int(os.environ.get("PROV", 64)), .8)
S = bpy.context.scene
H, BY, RO = (np.load(f"{IN}/{n}.npz") for n in ("huvud", "byxor", "rock"))
LED = {n: Vector(p) for n, p in zip(H["lednamn"], H["led"])}
rnd = np.random.default_rng(12)
FIG = []


def brons(namn, blank=False):
    m = bpy.data.materials.new(namn)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = .85, .27 if blank else .46
    if blank:
        b.inputs["Base Color"].default_value = (.23, .125, .05, 1)
        return m
    ao, br, no, mix = n.new("ShaderNodeAmbientOcclusion"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMix")
    ao.inputs["Distance"].default_value, ao.samples = .05, 8
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = 9, 6
    ma = n.new("ShaderNodeMath")
    ma.operation, ma.inputs[1].default_value = "MULTIPLY_ADD", .55
    l.new(no.outputs[0], ma.inputs[0])
    sb = n.new("ShaderNodeMath")
    sb.operation, sb.inputs[1].default_value = "ADD", -.28
    l.new(ao.outputs["AO"], sb.inputs[0])
    l.new(sb.outputs[0], ma.inputs[2])
    br.color_ramp.elements[0].position, br.color_ramp.elements[0].color = .48, (.10, .24, .19, 1)
    br.color_ramp.elements[1].position, br.color_ramp.elements[1].color = .86, (.075, .046, .026, 1)
    l.new(ma.outputs[0], br.inputs[0])
    l.new(br.outputs[0], b.inputs["Base Color"])
    ov = n.new("ShaderNodeValToRGB")
    ov.color_ramp.elements[0].position, ov.color_ramp.elements[0].color = .5, (.15,) * 3 + (1,)
    ov.color_ramp.elements[1].position, ov.color_ramp.elements[1].color = .8, (.9,) * 3 + (1,)
    l.new(ma.outputs[0], ov.inputs[0])
    l.new(ov.outputs[0], b.inputs["Metallic"])
    return m


BRONS, BLANK, GRANIT = brons("brons"), brons("blank", True), bild.material("granit", (.30, .29, .28), 0, .85)
n_, l_ = GRANIT.node_tree.nodes, GRANIT.node_tree.links
v_, r_ = n_.new("ShaderNodeTexNoise"), n_.new("ShaderNodeValToRGB")
v_.inputs["Scale"].default_value, v_.inputs["Detail"].default_value = 190, 3
r_.color_ramp.elements[0].position, r_.color_ramp.elements[0].color = .38, (.13, .13, .135, 1)
r_.color_ramp.elements[1].position, r_.color_ramp.elements[1].color = .62, (.40, .37, .35, 1)
l_.new(v_.outputs[0], r_.inputs[0])
l_.new(r_.outputs[0], n_["Principled BSDF"].inputs["Base Color"])


def objekt(namn, v, f, mat=BRONS, fig=True):
    m = bpy.data.meshes.new(namn)
    m.from_pydata([tuple(map(float, p)) for p in v], [], [[int(i) for i in q if i >= 0] for q in f])
    m.materials.append(mat)
    m.shade_smooth()
    o = bpy.data.objects.new(namn, m)
    S.collection.objects.link(o)
    if fig:
        FIG.append(o)
    return o


def mod(o, typ, **k):
    m = o.modifiers.new(typ, typ)
    for a, b in k.items():
        setattr(m, a, b)


objekt("huvud", H["v"], H["f"])
for i in (0, 1):
    objekt(f"oga{i}", H[f"oga{i}_v"], H[f"oga{i}_f"])
o = objekt("byxor", BY["v"], BY["f"])
mod(o, "SMOOTH", factor=.5, iterations=4)
rock = objekt("rock", RO["v"], RO["f"])
g_ = rock.vertex_groups.new(name="bal")                                     # tyget spänner över bröstet: musklerna ska inte synas
for i, p in enumerate(RO["v"].tolist()):
    w = max(0, min(1, (.20 - abs(p[0])) / .05)) * max(0, min(1, (p[2] - .93) / .05)) * max(0, min(1, (1.37 - p[2]) / .05))
    if w:
        g_.add([i], w, "REPLACE")
mod(rock, "SMOOTH", factor=.5, iterations=5)
m_ = rock.modifiers.new("bal", "SMOOTH")
m_.factor, m_.iterations, m_.vertex_group = .5, 60, "bal"
bpy.context.view_layer.update()
_u = rock.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
SLAT = BVHTree.FromPolygons([tuple(v.co) for v in _u.vertices], [tuple(q.vertices) for q in _u.polygons])
mod(rock, "SOLIDIFY", thickness=.010, offset=0)
bpy.context.view_layer.update()
BV = BVHTree.FromPolygons([tuple(p) for p in RO["v"].tolist()], [[i for i in q if i >= 0] for q in RO["f"].tolist()])


# ------------------------------------------------------------------ fjädrar
FV, FF = [], []
SV_, SF_ = [], []                                                          # små fjäll: enkla ytor utan tjocklek


def fjader(rot, rikt, upp, langd, bredd, boj=.12, spets=.55, vrid=0., L=9, N=5, till=None):
    """En fjäder: skaft med ås, två välvda fan, rundad spets och några hack. boj = hur mycket den kröker mot -upp."""
    r = Vector(rikt).normalized()
    u = Vector(upp)
    u = (u - r * u.dot(r)).normalized()
    if vrid:
        u = Matrix.Rotation(vrid, 3, r) @ u
    s = r.cross(u)
    FV, FF = till or (globals()["FV"], globals()["FF"])
    bas = len(FV)
    hack = {int(i): rnd.uniform(.72, .9) for i in rnd.integers(L // 3, max(L // 3 + 1, L - 1), 1)}
    for i in range(L + 1):
        t = 1 - (1 - i / L) ** 1.7                                         # tätare mot spetsen: rundad, inte kantig
        w = bredd * min(1, .30 + 2.4 * t) * (1 - max(0, (t - spets) / (1 - spets)) ** 2.3) ** .5 if t < 1 else .002
        c = Vector(rot) + r * langd * t - u * boj * langd * t * t
        for j in range(N):
            x = j / (N - 1) * 2 - 1
            k = hack.get(i, 1) if abs(x) == 1 else 1
            as_ = .0050 * (1 - .7 * t) if j == N // 2 else 0
            ril = .0016 * math.sin(t * langd * 330 - abs(x) * 5) * (abs(x) > .2) * (abs(x) < 1)
            FV.append(c + s * x * w * k - r * abs(x) * w * .55 * (t > .05) - u * (x * x * w * .28) + u * (as_ + ril))
    for i in range(L):
        for j in range(N - 1):
            a = bas + i * N + j
            FF.append((a, a + 1, a + N + 1, a + N))


for sida, s in (("V", 1), ("H", -1)):
    A, E, W_, K = LED["over" + sida], LED["under" + sida], LED["hand" + sida], LED["hand" + sida + "_slut"]
    arm = lambda t: A.lerp(E, t / .45) if t < .45 else E.lerp(W_, (t - .45) / .4) if t < .85 else W_.lerp(K, (t - .85) / .15)
    ut = (K - A).normalized()
    bak = Vector((0, .80, -.60))
    bak = (bak - ut * bak.dot(ut)).normalized()
    nrm = ut.cross(bak) * s
    if nrm.z < 0:
        nrm = -nrm
    # handpennor: solfjäder från rakt bak till rakt ut, längst nära spetsen
    for i in range(10):
        t = i / 9
        v = math.radians(28 + 60 * t)
        fjader(arm(.82 + .16 * t) - nrm * .003 * i, bak * math.cos(v) + ut * math.sin(v) + nrm * .10 * t, nrm, .44 + .30 * math.sin(math.pi * (.18 + .62 * t)), .040 - .008 * t, .10, .5, s * .10)
    # armpennor
    for i in range(13):
        t = i / 12
        fjader(arm(.16 + .66 * t) + nrm * .002, bak + ut * (.05 + .50 * t), nrm, .30 + .14 * t + rnd.uniform(-.012, .012), .040, .14, .6, s * .08)
    # stora täckare på båda sidor
    for tecken in (1, -1):
        for i in range(19):
            u = .14 + .84 * (i + .5) / 19
            k = min(1, .35 + (u - .14) * 1.5)
            f = max(0, (u - .72) / .28)
            fjader(arm(u) + nrm * tecken * (.030 - .018 * f) + bak * .030, bak * (1 - .55 * f) + ut * (.35 + .75 * f), nrm * tecken, .24 * k * (1 + .25 * f), .034 * (.7 + .3 * k), .10 * (1 if tecken > 0 else .3), .6, s * tecken * .06, 7, 3)
    # små fjäll runt hela ärmen: som en antydan i tyget vid axeln, vuxna fjädrar vid handen. De ligger på rockens yta, så ingen kant syns.
    RADER = 34
    r0 = .03
    for i in range(RADER):
        u = .10 + .89 * (i / (RADER - 1)) ** .92
        c, vaxt = arm(u), max(0, min(1, (u - .06) / .62)) ** .8
        fram_ = (arm(min(u + .02, 1)) - arm(max(u - .02, 0))).normalized()
        b0 = (bak - fram_ * bak.dot(fram_)).normalized()
        n0 = fram_.cross(b0)
        n = 15 if u < .8 else 11
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (i % 2)) / n + rnd.uniform(-.06, .06)
            d = b0 * math.cos(a) + n0 * math.sin(a)
            hit, hn, _, hd = BV.ray_cast(c, d, .16)
            if hit is not None and hd < .11 and u < .78:
                hn = hn if hn.dot(d) > 0 else -hn
                p, no, r0 = hit, (hn * .45 + d * .55).normalized(), hd
            else:
                r = max(.010, .040 * (1 - max(0, u - .74) / .26))
                p, no = c + d * r, d
            rik = fram_ * (1 - .35 * vaxt) + b0 * (.25 + .75 * vaxt) * (1 if math.cos(a) > -.6 else .5)
            rik = rik - no * rik.dot(no)
            lg = (.030 + .075 * vaxt) * rnd.uniform(.9, 1.1)
            fjader(p + no * (-.0035 + .0060 * vaxt), rik.normalized() + no * (.01 + .02 * vaxt), no, lg, lg * (.36 - .10 * vaxt), .22, .4, rnd.uniform(-.08, .08), 5, 3, (SV_, SF_))


def traff(vinkel, z):
    """Punkt och normal på rockens utsida, sedd från mitten bak (vinkel 0) och runt."""
    c = Vector((0, .06, z))
    d = Vector((math.sin(vinkel), math.cos(vinkel), 0))
    p, n, _, _ = BV.ray_cast(c + d * 1.2, -d, 1.2)
    if p is None:
        return None
    return p, (n if n.dot(d) > 0 else -n)


# skörten slutar i stjärtfjädrar, tätare och kortare uppåt
z0 = float(RO["v"][:, 2].min())
for rad in range(7):
    ant = 21 - rad
    for i in range(ant):
        a = math.radians(-104 + 208 * (i + .5 * (rad % 2)) / (ant - 1))
        z = z0 + .13 + rad * .058 + .05 * (1 - math.cos(a)) * .5
        q = traff(a, z)
        if not q:
            continue
        p, n = q
        ned = Vector((0, 0, -1)) + Vector((0, .30, 0)) * max(0, math.cos(a))
        ned = ned - n * ned.dot(n)
        bakm = max(0, math.cos(a))
        lg = (.25 + .17 * bakm ** 2) * (1 - .085 * rad)
        fjader(p + n * (.007 + .002 * rad), ned.normalized() + n * .03, n, lg, .036 - .002 * rad, -.10 * bakm - .03, .55, rnd.uniform(-.05, .05), 7, 5)
objekt("fjall", SV_, SF_)
fj = objekt("fjadrar", FV, FF)
mod(fj, "SOLIDIFY", thickness=.0055, offset=0)

# lommens vita rutor på ryggen, som upphöjda små plattor
PV, PF = [], []
for rad in range(13):
    z = .97 + rad * .030
    for i in range(-9, 10):
        a = math.radians((i + .5 * (rad % 2)) * 9.5)
        q = traff(a, z)
        if not q or abs(q[0].x) > .21:
            continue
        p, n = q
        t = Vector((0, 0, 1)).cross(n).normalized()
        o_ = n.cross(t)
        h, k = .0105, len(PV)
        for d, m in ((.001, 1.15), (.009, .8)):
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                PV.append(p + n * d + (t * x + o_ * y) * h * m)
        PF += [(k + 4, k + 5, k + 6, k + 7)] + [(k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j) for j in range(4)]
objekt("rutor", PV, PF)

# ------------------------------------------------------------------ krage, knappar, keps, skor
KV, KF = [], []
hals, topp = LED["hals"], LED["hals_slut"]
ax = (topp - hals).normalized()
N = 40
for i in range(N + 1):
    a = math.radians(-158 + 316 * i / N)
    d = Vector((math.sin(a), math.cos(a), 0))
    oppen = max(0, (abs(a) - 1.9) / .86)
    for r, hj in ((.090, -.035), (.081, .020), (.080, .062), (.090, .066), (.110, .040), (.128, .004)):
        KV.append(hals + d * Vector((r * 1.02, r * 1.0, 0)).length / 1.414 * 1.08 + ax * (hj - .045 * oppen) + Vector((0, -.012 - .02 * oppen, 0)))
for i in range(N):
    for j in range(5):
        a = i * 6 + j
        KF.append((a, a + 1, a + 7, a + 6))
k = objekt("krage", KV, KF)
mod(k, "SOLIDIFY", thickness=.007, offset=0)
mod(k, "SUBSURF", levels=1, render_levels=1)


def utsida(x, z, y0=-1):
    return SLAT.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))


def lapp(namn, kol, rad, d=.010, kantd=.0):
    """Ett tygstycke som följer rockens framsida: kol = x-värden per rad, rad = z-värden. Kanterna viks in mot rocken."""
    V, F_ = [], []
    n = len(kol(rad[0]))
    for j, z in enumerate(rad):
        for i, x in enumerate(kol(z)):
            p, no, _, _ = utsida(x, z)
            if p is None:
                p, no = Vector(V[-1]), Vector((0, -1, 0))
            no = no if no.y < 0 else -no
            kant_ = i in (0, n - 1) or j in (0, len(rad) - 1)
            V.append(p + no * (.001 if kant_ else d))
    for j in range(len(rad) - 1):
        F_ += [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for i in range(n - 1)]
    return objekt(namn, V, F_)


def trappsteg(a, b, n):                                                     # tätt vid kanterna: tydlig vikt kant
    return [a, a + .003, *np.linspace(a + .012, b - .012, n), b - .003, b]


# dubbelknäppt rock: ena sidan ligger över den andra, breda slag upptill, två rader knappar, skärp och fickor
lapp("sla", lambda z: trappsteg(-.066 + .02 * max(0, (z - 1.24) / .1), .072, 8), trappsteg(.985, 1.335, 34), .0125)
for s in (1, -1):
    lapp(f"slag{s}", lambda z, s=s: sorted(s * x for x in trappsteg(.012 + .040 * (1.345 - z) / .13, .060 + .052 * math.sin(math.pi * min(1, max(0, (z - 1.215) / .15))) ** .7, 5)), trappsteg(1.215, 1.350, 14), .021)
    lapp(f"ficka{s}", lambda z, s=s: sorted(s * x for x in trappsteg(.084, .150, 5)), trappsteg(.925, .965, 4), .014)
for x in (-.044, .050):
    for z in (1.035, 1.105, 1.175, 1.245 if x > 0 else 1.175):
        p, n, _, _ = utsida(x, z)
        if p and not any((p - q.location).length < .02 for q in FIG if q.name.startswith("knapp")):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=.0165, location=p - Vector((0, .0135, 0)))
            b = bpy.context.object
            b.name, b.scale = "knapp", (1, .42, 1)
            b.data.materials.append(BLANK)
            b.data.shade_smooth()
            FIG.append(b)
BV_, BF_ = [], []                                                           # skärpet: ett band runt midjan
M_B = 72
for dz, d in ((-.021, .002), (-.019, .012), (.019, .012), (.021, .002)):
    for i in range(M_B):
        a = 2 * math.pi * i / M_B
        r_ = Vector((math.sin(a), -math.cos(a), 0))
        c = Vector((0, .05, 1.0 + dz))
        p, n, _, _ = SLAT.ray_cast(c + r_ * .6, -r_)
        q = p if p and abs(p.x) < .26 else c + r_ * .16
        BV_.append(q + r_ * d)
for j in range(3):
    BF_ += [(j * M_B + i, j * M_B + (i + 1) % M_B, (j + 1) * M_B + (i + 1) % M_B, (j + 1) * M_B + i) for i in range(M_B)]
objekt("skarp", BV_, BF_)
p, n, _, _ = utsida(.004, 1.0)
for x, z, b_, h_ in ((-.028, 0, .006, .030), (.028, 0, .006, .030), (0, .027, .031, .006), (0, -.027, .031, .006), (0, 0, .004, .026)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=1, depth=2, location=p + Vector((x, -.018, z)))
    o = bpy.context.object
    o.name, o.scale = "spanne", ((b_, .006, h_) if h_ > b_ else (h_, .006, b_))
    if b_ > h_:
        o.rotation_euler = (0, math.pi / 2, 0)
    o.data.materials.append(BLANK)
    FIG.append(o)

hr, ht = Matrix(H["hr"].tolist()), Vector(H["ht"])
VV, VF = [], []
N, M = 48, 12
for j in range(M + 1):                                                     # kullen: låg, framåtdragen, lite säckig
    t = j / M
    for i in range(N):
        a = 2 * math.pi * i / N
        c, s_ = math.sin(a), -math.cos(a)                                  # s_ < 0 är fram
        r = math.cos(t * math.pi / 2) ** .62
        pf = 1 + .13 * math.sin(math.pi * min(1, t * 2.2)) * (1 if t < .5 else .4)
        z = 1.612 + .088 * math.sin(t * math.pi / 2) ** .9 + .004 * noise.noise(Vector((c * 3, s_ * 3, t * 4)))
        p = Vector((c * .088 * r * pf, -.036 + s_ * .108 * r * pf - .012 * t, z + .020 * -s_ * r * (1 - t) - .010 * max(0, s_) * r))
        VV.append(hr @ p + ht)
for j in range(M):
    for i in range(N):
        VF.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
o = objekt("keps", VV, VF)
mod(o, "SOLIDIFY", thickness=.005, offset=0)
SV, SF = [], []
for i in range(25):                                                        # skärmen
    a = math.radians(-62 + 124 * i / 24)
    for j in range(6):
        t = j / 5
        r = 1 + .50 * t * math.cos(a * 1.42) ** .8
        SV.append(hr @ Vector((math.sin(a) * .089 * (1 + .10 * t), -.036 - math.cos(a) * .108 * r, 1.630 - .030 * t * t - .016 * math.sin(a) ** 2)) + ht)
for i in range(24):
    for j in range(5):
        a = i * 6 + j
        SF.append((a, a + 1, a + 7, a + 6))
o = objekt("skarm", SV, SF)
mod(o, "SOLIDIFY", thickness=.006, offset=0)

MIN = []
W, NAMN = H["vikt"], list(H["namn"])
for q, sida in enumerate("VH"):
    fr, ft = Matrix(H["fr"][q].tolist()), Vector(H["ft"][q])
    w = W[:, NAMN.index("fot" + sida)] > .6
    b = (H["kropp_v"][w] - H["ft"][q]) @ H["fr"][q]                         # tillbaka till grundställningen
    x0, y0, y1 = (b[:, 0].min() + b[:, 0].max()) / 2, b[:, 1].min() - .022, b[:, 1].max() + .014
    lut = (b[b[:, 1] < y0 + .06][:, 0].mean() - b[b[:, 1] > y1 - .06][:, 0].mean())
    pit = math.atan2(fr[2][1], fr[1][1])                                   # fotens lutning: tåpartiet böjs tillbaka så att det ligger plant mot stenen
    yb = y1 + (y0 - y1) * .66

    def bojd(x, y, z):
        k = max(0, min(1, (yb + .025 - y) / .05))
        a = -pit * k * k * (3 - 2 * k)
        dy = y - yb
        return Vector((x, yb + dy * math.cos(a) - z * math.sin(a), dy * math.sin(a) + z * math.cos(a)))
    SK, SF = [], []
    #        läge  halvbredd  höjd (ankeln täcks av skaftet)
    prof = ((0., .020, .060), (.03, .033, .090), (.10, .039, .112), (.22, .040, .124), (.34, .039, .118), (.46, .041, .096), (.58, .046, .074), (.70, .049, .063), (.82, .047, .058), (.91, .037, .052), (.97, .022, .044), (1., .010, .034))
    for t, br, hj in prof:
        y, xm = y1 + (y0 - y1) * t, x0 + lut * (t - .5) * .9
        for i in range(20):
            a = 2 * math.pi * i / 20
            c, s_ = math.cos(a), math.sin(a)
            zz = hj * .5 + hj * .5 * abs(s_) ** (.8 if s_ > 0 else .35) * (1 if s_ > 0 else -1)
            xx = br * (abs(c) ** .7) * (1 if c > 0 else -1)
            SK.append(fr @ bojd(xm + xx, y, zz + .012) + ft)
    R = len(prof)
    for i in range(R - 1):
        for j in range(20):
            SF.append((i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j))
    SF += [tuple(range(20)), tuple(range((R - 1) * 20, R * 20))]
    o = objekt("sko" + sida, SK, SF, BLANK)
    mod(o, "SUBSURF", levels=1, render_levels=1)
    # sulan: en egen platta med rak kant och klack
    KO = []
    for t, br in ((-.012, .014), (.0, .026), (.05, .038), (.14, .043), (.30, .042), (.46, .044), (.60, .050), (.72, .053), (.84, .050), (.92, .041), (.98, .026), (1.012, .010)):
        KO.append((x0 + lut * (t - .5) * .9, y1 + (y0 - y1) * t, br))
    varv = [(x + b_, y) for x, y, b_ in KO] + [(x - b_, y) for x, y, b_ in KO[::-1]]
    n = len(varv)
    lagg = []
    for z, k in ((-.014, 1), (.016, 1), (.018, .93)):
        for x, y in varv:
            xm = np.interp(-y, [-q_[1] for q_ in KO], [q_[0] for q_ in KO])
            lagg.append(fr @ bojd(xm + (x - xm) * k, y, z) + ft)
    objekt("sula" + sida, lagg, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(2) for j in range(n)] + [tuple(range(n))], BRONS)
    MIN.append(np.array(lagg))
    # skaft: från vristen upp under byxbenet, följer underbenet
    kna_, ank_ = LED["vad" + sida], LED["fot" + sida]
    upp_, nere = (kna_ - ank_).normalized(), fr @ Vector((x0, y1 - .058, .055)) + ft
    CV, SR = [], ((0, .022, 1.05), (.030, .032, 1.10), (.065, .036, 1.05), (.10, .037, 1.0), (.17, .038, 1.0), (.175, .041, 1.0), (.19, .041, 1.0), (.195, .036, 1.0))
    bv = BY["v"][(BY["v"][:, 0] > .02) if sida == "V" else (BY["v"][:, 0] < -.02)]
    lagst = bv[:, 2].min()
    ben = lambda z: Vector(((lambda k: (k.min(0) + k.max(0)) / 2)(bv[abs(bv[:, 2] - z) < .02])).tolist())
    b0_, b1_ = ben(lagst + .03), ben(lagst + .15)                          # byxbenets mitt: skaftet ska sitta mitt i det
    t1_ = Vector((1, 0, 0))
    t2_ = upp_.cross(t1_).normalized()
    for d_, r, av in SR:
        z_ = nere.z + (b1_.z - nere.z) * d_ / .195
        rak = b0_ + (b1_ - b0_) * ((z_ - b0_.z) / (b1_.z - b0_.z))
        k_ = min(1, d_ / .10)
        m_ = Vector((nere.x + (rak.x - nere.x) * k_, nere.y + (rak.y - nere.y) * k_, z_))
        CV += [m_ + t1_ * math.cos(a) * r + t2_ * math.sin(a) * r * av for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    objekt("skaft" + sida, CV, [(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(len(SR) - 1) for j in range(20)])

# ------------------------------------------------------------------ klippan
fv, fh = MIN
SKALA = 2.2 / (max(v[2] for v in VV) - min(fv[:, 2].min(), fh[:, 2].min()))
fotV = Vector((fv[:, 0].mean(), fv[:, 1].max() - .05, fv[:, 2].min()))     # vänster häl vid kanten, tårna utanför
lag = fh[fh[:, 2] < fh[:, 2].min() + .03]
fotH = Vector((lag[:, 0].mean(), lag[:, 1].mean(), fh[:, 2].min()))
print("skala", round(SKALA, 3), "fotV", fotV, "fotH", fotH)
kant = fv[:, 1].min() + .075                                                # klippans framkant i y
C = Vector((.02, (kant + .52) / 2, 0))
DJ, BR, HO = (.52 - kant) / 2, .40, 1.0 / SKALA


def berg(x, y, z):
    """Brottyta: stora plana släpp plus fin struktur."""
    p = Vector((x, y, z))
    a = noise.voronoi(p * 3.1 + Vector((3, 7, 1)))[0]
    return (a[0] - .35) * .085 + noise.fractal(p * 9, 1, 2, 4) * .010


def topphojd(x, y):
    w1, w2 = 1 / ((x - fotV.x) ** 2 + (y - fotV.y) ** 2 + .004), 1 / ((x - fotH.x) ** 2 + (y - fotH.y) ** 2 + .004)
    z = (w1 * fotV.z + w2 * fotH.z) / (w1 + w2)
    nara = min(1, min(1 / w1, 1 / w2) / .045)
    return z + .007 + berg(x, y, 0) * .35 * nara


BVv, BF = [], []
NA, NZ, NR = 220, 110, 26
zb = min(fotV.z, fotH.z) - HO
UNDER = 14                                                                  # varv under markytan, 1,1 m ned
for j in range(-UNDER, NZ + 1):
    t = max(0, j / NZ)
    under = max(0, -j) / UNDER * 1.1 / SKALA
    for i in range(NA):
        a = 2 * math.pi * i / NA
        c, s_ = math.cos(a), math.sin(a)
        e = 1 / (abs(c) ** 4.5 + abs(s_) ** 4.5) ** (1 / 4.5)
        fr_ = max(0, -s_)
        r = e * (1.10 - .10 * t)
        x, y = C.x + c * r * BR, C.y + s_ * r * DJ
        if s_ < 0:
            y += -.10 * fr_ * (t ** 3) + .13 * fr_ * math.exp(-((t - .62) / .22) ** 2)   # överhäng upptill, urgröpt under
        zt = topphojd(x, y)
        z = zb + (zt - zb) * t
        ut = Vector((c, s_, 0))
        vag = math.sin(2 * math.pi * (t * 13 + .55 * math.sin(3 * a + 1.2) + .25 * math.sin(7 * a)))
        band = max(0, min(1, (.60 + .06 * math.sin(2 * a + .5) - t) / .05)) * min(1, t / .06)
        z -= under
        d = berg(x, y, z) * (1 - .75 * band) + .013 * band * (abs(vag) ** .6 * (1 if vag > 0 else -1))
        d *= 1 - .8 * max(0, (t - .93) / .07)
        BVv.append((x + ut.x * d, y + ut.y * d, z))
NZ += UNDER
for j in range(NZ):
    for i in range(NA):
        BF.append((j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i))
rand = BVv[-NA:]
sist = NZ * NA
for k in range(1, NR + 1):
    f = 1 - k / NR
    ny = len(BVv)
    for i in range(NA):
        x, y = C.x + (rand[i][0] - C.x) * f, C.y + (rand[i][1] - C.y) * f
        BVv.append((x, y, topphojd(x, y) + (rand[i][2] - topphojd(rand[i][0], rand[i][1])) * f ** 8))
    for i in range(NA):
        BF.append((sist + i, sist + (i + 1) % NA, ny + (i + 1) % NA, ny + i))
    sist = ny
sockel = objekt("klippa", BVv, BF, GRANIT, False)

# skylten
bpy.context.view_layer.update()
yf = min(v[1] for v in BVv if zb < v[2] < zb + .30 and abs(v[0] - C.x) < .2) - .004
bpy.ops.mesh.primitive_cube_add(size=1, location=(C.x, yf + .02, zb + .20))
pl = bpy.context.object
pl.scale = (.40, .05, .135)
bpy.ops.object.transform_apply(scale=True)
mod(pl, "BEVEL", width=.004, segments=2)
pl.data.materials.append(BRONS)
for txt, st, dz in (("LOMMANNEN", .040, .030), ("Han lyssnade på sjön", .024, -.010), ("tills den svarade", .024, -.040)):
    cu = bpy.data.curves.new(txt, "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = txt, st, .0015, "CENTER", "CENTER"
    cu.materials.append(BLANK)
    t_ = bpy.data.objects.new(txt, cu)
    t_.location, t_.rotation_euler = (C.x, yf - .0055, zb + .20 + dz), (math.pi / 2, 0, 0)
    S.collection.objects.link(t_)

rot = bpy.data.objects.new("rot", None)
S.collection.objects.link(rot)
for o in S.objects:
    if o.type in {"MESH", "FONT"} and o.parent is None:
        o.parent = rot
rot.scale = (SKALA,) * 3
rot.location = (-C.x * SKALA, -C.y * SKALA, -zb * SKALA)
bpy.context.view_layer.update()
gr = bpy.data.meshes.new("mark")
gr.from_pydata([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)], [], [(0, 1, 2, 3)])
gr.materials.append(bild.material("mark", (.16, .17, .11), 0, .95))
mk = bpy.data.objects.new("mark", gr)
S.collection.objects.link(mk)
if "fram" in BILDER:
    bpy.ops.wm.save_as_mainfile(filepath=f"{IN}/lommannen.blend", compress=True)
hv = rot.matrix_world @ Vector(H["v"][H["v"][:, 2] > 1.47].mean(0))
M_ = (0, .05, 1.62)
if "fram" in BILDER:
    bild.ta(UT + "fram.png", (-1.5, -6.9, 1.5), M_, 50)
if "sida" in BILDER:
    bild.ta(UT + "sida.png", (-6.9, -.8, 1.6), M_, 50)
if "bak" in BILDER:
    bild.ta(UT + "bak.png", (2.9, 6.6, 2.4), M_, 48)
if "snett" in BILDER:
    bild.ta(UT + "snett.png", (3.6, -5.0, .7), (0, .05, 1.68), 50)
if "ansikte" in BILDER:
    bild.ta(UT + "ansikte.png", (hv.x + .75, hv.y - 1.5, hv.z + .05), (hv.x, hv.y, hv.z - .06), 75)
if "fot" in BILDER:
    f_ = rot.matrix_world @ ((fotV + fotH) / 2)
    bild.ta(UT + "fot.png", (f_.x + 2.1, f_.y - 1.0, f_.z + .35), (f_.x, f_.y, f_.z + .12), 60)
if "arm" in BILDER:
    f_ = rot.matrix_world @ LED["underH"]
    bild.ta(UT + "arm.png", (f_.x - .4, f_.y - 2.6, f_.z + .5), tuple(f_), 60)
if "silhuett" in BILDER:
    for m in bpy.data.materials:
        b = m.node_tree.nodes["Principled BSDF"]
        for k in ("Base Color",):
            for l in list(b.inputs[k].links):
                m.node_tree.links.remove(l)
            b.inputs[k].default_value = (0, 0, 0, 1)
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value, b.inputs["Specular IOR Level"].default_value = 1, 0, 0
    mk.hide_render = True
    bild.ta(UT + "silhuett.png", (-1.5, -6.9, 1.5), M_, 50)
print("KLAR trianglar", sum(len(o.data.polygons) * 2 for o in S.objects if o.type == "MESH"))
