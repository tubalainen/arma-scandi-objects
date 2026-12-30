r"""Näcken: eget verk. Han sitter på en sten i vattnet och spelar fiol, med vått tyg om höfterna, skägg, långt hår och näckrosor.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\nacken.py -- <hbm.blend> <ut.blend> <bildprefix> [bilder]
Fram är -Y. PROV = bildkvalitet, UTANTYG=1 hoppar över tygsimuleringen (för att prova ställningen)."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector, noise
import functools
print = functools.partial(print, flush=True)
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild
import figur as fg
from figur import Figur, bas, steg, objekt, mod, slinga
IN, BLEND, UT = sys.argv[sys.argv.index("--") + 1:][:3]
BILDER = (sys.argv[sys.argv.index("--") + 1:] + [""])[3].split(",")
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bild.scen((900, 1100), int(os.environ.get("PROV", 48)), .8)
S = bpy.context.scene
rng = random.Random(7)


def form(f):
    """Senig och mager, inte atlet."""
    V = f.V
    arm = (abs(V[:, 0]) > .20 + .10 * steg(1.36 - V[:, 2], 0, .5)) & (V[:, 2] > .60)
    bal = steg(V[:, 2], .84, 1.0) * (1 - steg(V[:, 2], 1.33, 1.42)) * ~arm
    V[:, 0] *= 1 - .07 * bal
    V[:, 1] = .012 + (V[:, 1] - .012) * (1 - .12 * bal)


f = Figur(IN, "male", form)
print("fingrar", {k: [tuple(round(float(x), 3) for x in p) for p in v] for k, v in f.F_.items()})
# ------------------------------------------------------------------ ställningen
R = {"pelvis": (0, .16, 1), "rygg": (.0, -.10, 1), "brost": (.0, -.30, 1), "hals": (.06, -.42, 1),
     "larV": (.30, -.93, -.10), "vadV": (.02, -.16, -1), "larH": (-.34, -.90, .16), "vadH": (.06, .06, -1),
     "nyckelV": (.90, -.32, .10), "nyckelH": (-.92, -.26, .02)}
f.pose(dict(R), {})
hr = f.R["brost"]
R["huvud"] = hr @ Matrix.Rotation(math.radians(13), 3, "Z") @ Matrix.Rotation(math.radians(13), 3, "Y") @ Matrix.Rotation(math.radians(6), 3, "X")
f.pose(dict(R), {})
haka = f.led("nyckelV", True).lerp(f.led("nyckelV"), .45) + Vector((.0, -.075, .062))
FX = Vector((.60, -.80, -.06)).normalized()
FZ = Vector((-.34, -.14, .93))
FZ = (FZ - FX * FZ.dot(FX)).normalized()
FY = FZ.cross(FX)
FB = Matrix((FX, FY, FZ)).transposed()
FS = .92
pf = lambda x, y, z: haka + FB @ (Vector((x, y, z)) * FS)                  # punkt på fiolen
SY = (FY + FX * .02).normalized()
SM = pf(.222, 0, .0615)                                                     # där taglet möter strängarna
HB = .45
frosch = SM - SY * HB
aV = (FZ * .90 - FY * .10 + FX * .10).normalized()


def vanster(d):
    """Halsen ligger mellan tummen och pekfingret, pekfingret närmast snäckan."""
    h, R["handV"] = f.grepp_vid("handV", aV, FX * .86 + FY * .50, (.389, -.146, .8115), pf(.415, 0, .010) + FB @ d)
    R["overV"], R["underV"] = f.na("overV", "underV", h, (.35, -.1, -1))
    f.pose(R, G)


def hoger(d):
    """Lätt grepp om stråken, handflatan nedåt."""
    a = FX
    for _ in range(4):
        h, R["handH"] = f.grepp_vid("handH", a, SY + FZ * .05, (.398, -.142, .784), frosch + SY * .070 + FZ * .012 + FB @ d)
        R["overH"], R["underH"] = f.na("overH", "underH", h, (-.8, .35, -.45))
        a = (R["underH"].normalized() * .55 + FX * .55 - FZ * .22).normalized()
    f.pose(R, G)


G = {"V": {"a": (34, 58, 40, 2), "b": (28, 62, 42, 2), "c": (32, 56, 40, 2), "d": (24, 50, 34, 2), "t": (-6, 8, -4)},
     "H": {"a": (22, 40, 22, 5), "b": (34, 46, 26, 4), "c": (36, 46, 26, 4), "d": (46, 54, 34, 4), "t": (8, 18, 12)}}
ST = lambda x, a, r=.0125: frosch + FZ * .018 + SY * x + (FX * math.cos(a) + FZ * math.sin(a)) * r      # runt stråkens pinne
f.sok_hand(vanster, [(g, pf(x, y, z), None) for g, x, y, z in (("aV", .428, .0045, .0405), ("bV", .404, -.0016, .0405), ("cV", .381, .0045, .0405), ("dV", .362, -.0045, .052))]
           + [("tV", pf(.418, .0185, .016), ((-40, 40), (-10, 50), (-45, 45)))], (.018, .009, .005))
f.sok_hand(hoger, [(g, ST(x, v), None) for g, x, v in (("aH", .092, -.5), ("bH", .068, -.5), ("cH", .046, -.5), ("dH", .020, .9))]
           + [("tH", ST(.066, math.pi + .5), ((-50, 50), (-10, 60), (-60, 60)))], (.022, .011, .006))
KV = f.stall(f.V, f.W)
OG = np.eye(len(f.NAMN))[[f.NAMN.index("huvud")]]
FOTZ = min(KV[f.vikt("fotV") > .5][:, 2].min(), KV[f.vikt("fotH") > .5][:, 2].min())
print("t", round(time.time() - t0), "s ställning klar"); print("fötter", KV[f.vikt("fotV") > .5].min(0).round(3), KV[f.vikt("fotH") > .5].min(0).round(3), "huvud", KV[:, 2].max().round(3))

# ------------------------------------------------------------------ material (skissens; spelets bakas senare)
import lom_spel as LS                                                       # samma brons och granit som Lommannen
VY = FOTZ + .11                                                             # vattnet: över tårna och fotknölarna


def lommat(namn, brons):
    m, N, kan, _, hojd = LS.kanaler(brons)
    m.name = namn
    farg, strav = kan["farg"], kan["stravt"]
    if not brons:                                                           # våt, mörkare rand vid vattnet
        g = N.n.new("ShaderNodeNewGeometry").outputs["Position"]
        z = N.n.new("ShaderNodeSeparateXYZ")
        N.l.new(g, z.inputs[0])
        v = N.ramp(N.ma("ADD", z.outputs[2], N.ma("MULTIPLY", N.brus(7, 4, g), .07)), VY + .135, VY + .075)
        farg, strav = N.mix(v, farg, N.mix(.60, farg, (.012, .015, .012))), N.mixf(v, strav, .30)
    b, ut, bu = N.n.new("ShaderNodeBsdfPrincipled"), N.n.new("ShaderNodeOutputMaterial"), N.n.new("ShaderNodeBump")
    bu.inputs["Distance"].default_value = 1
    for x, y in ((farg, b.inputs["Base Color"]), (strav, b.inputs["Roughness"]), (kan["metall"], b.inputs["Metallic"]), (hojd, bu.inputs["Height"]), (bu.outputs[0], b.inputs["Normal"]), (b.outputs[0], ut.inputs[0])):
        N.l.new(x, y)
    return m


BRONS, GRANIT = lommat("brons", True), lommat("granit", False)
BLANK = BRONS
VATTEN = bild.material("vatten", (.012, .020, .018), 0, .06)

# ------------------------------------------------------------------ stenen
bak = f.led("pelvis")
sits = min(KV[(f.vikt("pelvis") > .4)][:, 2].min(), KV[(f.vikt("lar") > .5) & (KV[:, 1] > -.12)][:, 2].min()) + .022
BOT = VY - .75


def sten(namn, c, r, topp, botten, fro, N=150, M=90, e=2.7):
    V_, F_ = [], []
    for j in range(M + 1):
        ph = math.pi * j / M
        for i in range(N):
            a = 2 * math.pi * i / N
            sp = max(0., math.sin(ph)) ** .72
            k = 1 / (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (1 / e)
            d = Vector((math.cos(a) * sp * k, math.sin(a) * sp * k, math.cos(ph)))
            p = Vector((c[0] + d.x * r[0], c[1] + d.y * r[1], (topp + botten) / 2 + d.z * (topp - botten) / 2))
            q = p + Vector((fro * 3.1, fro, 7 - fro))
            b = (noise.voronoi(q * 2.3)[0][0] - .35) * .16 + noise.fractal(q * 3, 1, 2, 5) * .035
            uppe = steg(p.z, topp - .10, topp)
            b *= 1 - .85 * uppe
            p += Vector((d.x, d.y, d.z * .5)) * b
            V_.append(p)
    F_ = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(M) for i in range(N)]
    return objekt(namn, V_, F_, GRANIT)


S_ = (bak.x - .01, bak.y + .16, 0), (.47, .44), sits, BOT, 3
sten("sten", *S_)
fh = KV[f.vikt("fotH") > .5]
sten("fotsten", (fh[:, 0].mean() - .03, fh[:, 1].mean() + .02, 0), (.20, .26), fh[:, 2].min() + .012, BOT, 9, N=90, M=60)

# ------------------------------------------------------------------ tyget: ett vått stycke om höfterna och över låren
V, W, F = f.V, f.W, f.F
def under_axeln(n):                                                         # hela armen med alla fingrar: annars mäts tyget ut mot händerna
    while n:
        if n.startswith("nyckel"):
            return True
        n = f.FAR[n]
    return False


arm = W[:, [i for i, n in enumerate(f.NAMN) if under_axeln(n)]].sum(1)
MZ = 1.0


def duk(*_):
    """En rak vävd duk som virats om honom: ringar från midjan ned, runt båda låren."""
    N, RAD = 60, 24
    v, w, kd = [], [], fg.KDTree(len(V))
    for i, p in enumerate(V):
        kd.insert(p, i)
    kd.balance()
    b = BVHTree.FromPolygons([tuple(p) for p in V], [q for q in F if arm[list(q)].max() < .3])
    eye = np.eye(len(f.NAMN))
    pel, lv, lh = (eye[f.NAMN.index(n)] for n in ("pelvis", "larV", "larH"))
    fri = np.zeros(N)
    for k in range(RAD + 1):
        z = MZ - .45 * k / RAD
        for i in range(N):
            a = 2 * math.pi * i / N
            d = Vector((math.sin(a), math.cos(a), 0))
            p = b.ray_cast(Vector((0, .01, z)) + d * .6, -d)[0]
            r = (p - Vector((0, .01, z))).length + (.012 if z < .95 else .006) if p and z > .74 else 0
            fri[i] = max(r, fri[i] + (.0040 if z < .93 else 0))             # vidare nedåt: måste räcka runt båda låren när han sitter, annars kryper tyget uppåt
            q = Vector((0, .01, z)) + d * fri[i]
            h = float(np.clip(.5 + q.x / .14, 0, 1))
            t = float(np.clip((.965 - z) / .17, 0, 1))
            u = float(np.clip((z - .945) / .02, 0, 1))                      # linningen följer kroppen exakt
            nara = W[kd.find(q)[1]]
            v.append(tuple(q)), w.append((pel * (1 - t) + (lv * h + lh * (1 - h)) * t) * (1 - u) + nara * u)
    fs = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(RAD) for i in range(N)]
    return np.array(v), np.array(w), fs


def faste(p, w):
    """Midjan sitter fast. Ovansidan av låren håller tyget lite grann, som vått tyg gör: annars glider det ned mellan benen."""
    if p[2] > .965:
        return 1.
    lar = w[f.NAMN.index("larV")], w[f.NAMN.index("larH")]
    if p[1] > -.03 or p[2] < .66 or max(lar) < .5:
        return 0.
    s = max(0., 1 - abs(abs(p[0]) - .105) / .075)
    return .35 * s * min(1., (p[2] - .66) / .06)


if os.environ.get("UTANTYG"):
    TY = None
else:
    midja = (V[:, 2] > .925) & (V[:, 2] < MZ + .012) & (arm < .3) & (abs(V[:, 0]) < .25)
    FIL = BLEND[:-6] + "_tyg.npz"
    if os.environ.get("TYGKLAR"):                                           # samma tyg som förra gången: snabbare när bara annat ändras
        z_ = np.load(FIL)
        TY = z_["v"], [tuple(q) for q in z_["f"].tolist()]
    else:
        TY = fg.tyg(f, midja, "tyg", .010, faste, -.09, .38, .03, extra=duk, bilder=60, sten=(GROV := sten("grov", *S_, N=44, M=26)))
        bpy.data.objects.remove(GROV)
        np.savez(FIL, v=TY[0], f=np.array(TY[1]))
    print("tyg", len(TY[0]), round(time.time() - t0), "s")

# ------------------------------------------------------------------ kroppen: det tyget täcker tas bort helt
dold = np.zeros(len(V), bool)
if TY:
    dold = (V[:, 2] < .985) & (V[:, 2] > .80) & (arm < .3) & (abs(V[:, 0]) < .30)
KF = [q for q in F if not dold[list(q)].all()] if TY else F
kropp = objekt("kropp", KV, KF, BRONS)
mod(kropp, "SUBSURF", levels=1, render_levels=2)
for i, (o, of) in enumerate(zip(f.OV, f.OF)):
    objekt(f"oga{i}", f.stall(o, np.repeat(OG, len(o), 0)), of, BRONS)
if TY:
    t = objekt("tyg", *TY, BRONS)
    t.data.attributes.new("tyg", "FLOAT", "POINT").data.foreach_set("value", np.ones(len(t.data.vertices), np.float32))      # fina veck i ytan, som på Lommannens rock
    mod(t, "SMOOTH", factor=.4, iterations=3)
    mod(t, "SOLIDIFY", thickness=.007, offset=1)
if TY:                                                                      # ett mjukt veck mellan låren, ned mot stenen: täcker från alla håll
    tb = BVHTree.FromPolygons([tuple(p) for p in TY[0]], [tuple(q) for q in TY[1]])
    st = BVHTree.FromPolygons([tuple(q.co) for q in bpy.data.objects["sten"].data.vertices], [tuple(q.vertices) for q in bpy.data.objects["sten"].data.polygons])
    YP, lar = -.255, []
    for n in ("larH", "larV"):
        q = KV[(f.vikt(n) > .5) & (abs(KV[:, 1] - YP) < .025)]
        lar.append(((q.min(0) + q.max(0)) / 2, np.ptp(q[:, 0]) / 2))
    (cH, rH), (cV, rV) = lar
    x0, x1 = cH[0] + .15 * rH, cV[0] - .15 * rV
    NU, NV = 56, 34
    print("förkläde", round(x0, 3), round(x1, 3), "lår", cH.round(3), cV.round(3))
    v, topp_ = [], []
    for i in range(NU):
        x = x0 + (x1 - x0) * i / (NU - 1)
        h_ = [tb.ray_cast(Vector((x, YP + d, 1.4)), Vector((0, 0, -1)))[0] for d in (0, .02, .04)]
        topp_.append(min((p.z for p in h_ if p), default=float(np.interp(x, [cH[0], cV[0]], [cH[2] + .08, cV[2] + .08]))) - .004)
    topp_ = np.convolve(np.pad(topp_, 3, mode="edge"), np.ones(7) / 7, "valid")
    for j in range(NV):
        t = j / (NV - 1)
        for i in range(NU):
            u = i / (NU - 1)
            x = x0 + (x1 - x0) * u
            m_ = (2 * u - 1) ** 6                                            # nästan rak fåll, bara hörnen rundas upp mot låren
            bot = (1 - m_) * (VY + .185 + .022 * math.sin(5.5 * u + .6)) + m_ * ((cH[2] - .03) * (1 - u) + (cV[2] - .03) * u)      # rund nederkant, ändarna inne i låren
            z = topp_[i] + (bot - topp_[i]) * t
            veck = (.016 * math.sin(2 * math.pi * (3.2 * u + .10 * t)) + .007 * math.sin(2 * math.pi * (7.3 * u + .3 - .25 * t))) * float(steg(t, .02, .45)) * (1 - m_)
            y = YP + .035 * math.sin(math.pi * min(1, t * 1.1)) * (1 - m_) + veck
            s0 = st.ray_cast(Vector((x, -1.2, z)), Vector((0, 1, 0)))[0]
            if s0:
                y = min(y, s0.y - .010 + veck * .3)
            v.append((x, y, z))
    o = objekt("forklade", v, [(j * NU + i, j * NU + i + 1, (j + 1) * NU + i + 1, (j + 1) * NU + i) for j in range(NV - 1) for i in range(NU - 1)], BRONS)
    o.data.attributes.new("tyg", "FLOAT", "POINT").data.foreach_set("value", np.ones(len(v), np.float32))
    import bmesh                                                            # det hopkorvade tyget innanför vecket syns inte: bort med dess trasiga kanter
    b_ = bmesh.new()
    b_.from_mesh(bpy.data.objects["tyg"].data)
    bmesh.ops.delete(b_, geom=[q for q in b_.faces if (lambda c: c.y < -.09 and c.z < .87 and cH[0] - .35 * rH < c.x < cV[0] + .35 * rV)(q.calc_center_median())], context="FACES")
    hb = BVHTree.FromPolygons([tuple(p) for p in KV], [q for q in F if arm[list(q)].max() < .3])
    for q in b_.verts:                                                      # det som är kvar går in om låret: slät kant, inga lösa flikar
        k = float(steg(-q.co.y, .05, .12) * steg(-q.co.z, -.93, -.86))
        if k > 0:
            h_, n_, _, _ = hb.find_nearest(q.co)
            q.co = q.co.lerp(h_ + n_ * .006, k)
    b_.to_mesh(bpy.data.objects["tyg"].data)
    b_.free()
    mod(o, "SMOOTH", factor=.5, iterations=4)
    mod(o, "SOLIDIFY", thickness=.007, offset=0)
    # tyget han sitter på: ett hopvikt stycke mellan låren och stenen, så att man inte ser in från sidan
    mx, NA, NB = (cH[0] + cV[0]) / 2, 64, 26
    v = []
    for j in range(NB + 1):
        ph = math.pi * j / NB
        for i in range(NA):
            a_ = 2 * math.pi * i / NA
            k = 1 + .045 * math.sin(9 * a_ + 3 * ph) * math.sin(ph) + .03 * math.sin(5 * ph + 2 * a_)
            v.append((mx + .205 * abs(math.sin(ph)) ** .7 * math.cos(a_) * k, -.075 + .125 * abs(math.sin(ph)) ** .7 * math.sin(a_) * k, (cH[2] + cV[2]) / 2 - .075 + .10 * math.cos(ph)))
    sit = objekt("sittyg", v, [(j * NA + i, (j + 1) * NA + i, (j + 1) * NA + (i + 1) % NA, j * NA + (i + 1) % NA) for j in range(NB) for i in range(NA)], BRONS)
    sit.data.attributes.new("tyg", "FLOAT", "POINT").data.foreach_set("value", np.ones(len(v), np.float32))
    mod(o, "BEVEL", width=.0025, segments=2)
bv, bf = fg.farvat(kropp)
BVH = BVHTree.FromPolygons([tuple(p) for p in bv], [tuple(q) for q in bf])
if TY:                                                                      # tygets övre kant är vriden till en valk om midjan
    hel = BVHTree.FromPolygons([tuple(p) for p in KV], [q for q in F if arm[list(q)].max() < .3])
    M3, mc = f.R["pelvis"], f.led("pelvis").lerp(f.led("pelvis", True), .72)
    ring = []
    for i in range(73):
        d = M3 @ Vector((math.sin(2 * math.pi * i / 72), -math.cos(2 * math.pi * i / 72), 0))
        p = hel.ray_cast(mc + d * .5, -d)[0]
        ring.append(((p - mc).length if p else .14, d))
    rr = [min(sum(ring[(i + k) % 72][0] for k in range(-2, 3)) / 5 + .004, .19) for i in range(73)]
    valk = [[mc + ring[i][1] * (rr[i % 72] + .006 + .0085 * math.cos(v)) + M3 @ Vector((0, 0, .0125 * math.sin(v) + .006 * math.sin(3 * i / 72 * 2 * math.pi))) for i in range(73) for v in (2 * math.pi * (k / 4 + i / 72 * 9),)] for k in range(4)]
    slinga("valk", valk, lambda t, k: .0105 + .0015 * math.sin(k + 40 * t), 8, BRONS)

# ------------------------------------------------------------------ fiol och stråke
M4 = Matrix.Translation(haka) @ FB.to_4x4() @ Matrix.Scale(FS, 4)
for o in fg.fiol(BRONS, BRONS, BLANK):
    o.matrix_world = M4 @ o.matrix_world
SB = Matrix((SY, FZ.cross(SY), FZ)).transposed()
for o in fg.strake(BRONS, BRONS):
    o.matrix_world = Matrix.Translation(frosch + FZ * .004) @ SB.to_4x4()

# ------------------------------------------------------------------ hår och skägg
HR, HT = f.R["huvud"], f.T["huvud"]
hv = lambda p: HR @ Vector(p) + HT
grund = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(q) for q in F])
rot_, NH = [], fg.normaler(V, F)
# hårbotten: ovanför en linje som går från pannan bakåt under öronen
hjassa = np.array([0, -.02, 1.66])
for i in range(1500):
    a, h = rng.uniform(-math.pi, math.pi), rng.random()
    d = Vector((math.sin(a) * math.sqrt(1 - h * h), -math.cos(a) * math.sqrt(1 - h * h), h * 1.0 - .55 * (1 - h) * (abs(a) > 1.5)))
    p, n, _, _ = grund.ray_cast(Vector((0, -.03, 1.59)) + d.normalized() * .5, -d.normalized())
    if p is None:
        continue
    fram = -p.y
    grans = 1.643 - .012 * abs(p.x) / .05 if fram > .085 else 1.632 - (.085 - fram) * 1.25 if fram > .02 else 1.52
    if p.z < max(1.505, grans) or abs(p.x) > .078 and p.z < 1.60 and fram > -.01 and fram < .06:
        continue
    s = 1 if p.x > .006 * math.sin(p.y * 60) else -1                        # mittbena
    ut = Vector((s * (.75 + abs(p.x) * 4), .75 + .4 * (fram < .03), .10))
    ut = (ut - n * ut.dot(n)).normalized()
    rot_.append((hv(p + n * .002), HR @ (ut + n * .22)))
print("hårrötter", len(rot_))


def ansikte(q):
    """Håret faller utanför ansiktet: på sidorna om kindbenen."""
    p = HR.transposed() @ (q - HT)
    if p.y < -.055 and 1.40 < p.z < 1.645:
        m = .080 - .026 * steg(p.z, 1.590, 1.645) - .010 * steg(-p.z, -1.50, -1.42)
        if abs(p.x) < m:
            p.x = math.copysign(abs(p.x) + min(.012, m - abs(p.x)), p.x)
            return HR @ p + HT
    return q


H = fg.har(BVH, rot_, lambda p, k: rng.uniform(.30, .46), rng, lock=.0075, avst=.007, bort=ansikte, falla=1.5)
H = fg.lockar(H, 95, rng)
objekt_har = slinga("har", H, lambda t, k: (.0060 + .0022 * (k % 3)) * (1 - .72 * t ** 2.4), 6, BRONS, .62)
sk, mu = [], []
for i in range(1000):                                                        # skägg
    x, z = rng.uniform(-.066, .066), rng.uniform(1.440, 1.535)
    p, n, _, _ = grund.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
    if p is None or z > 1.494 + max(0, abs(x) - .026) * 1.05:               # munnen och kinderna fria
        continue
    d = Vector((x * 2.2, -.25, -1))
    sk.append((hv(p + n * .001), HR @ (d + n * .30), z))
SK = fg.har(BVH, [q[:2] for q in sk], lambda p, k: .040 + .070 * (sk[k][2] < 1.488) * rng.uniform(.6, 1.1), rng, .006, .005, .5, .003)
SK = fg.lockar(SK, 130, rng, .42, .0045)
for i in range(170):                                                        # mustasch: delad på mitten, sveper ut och ned i skägget
    s_, u = rng.choice((-1, 1)), rng.random()
    x, z = s_ * (.0035 + .024 * u), 1.5225 - .006 * u + rng.uniform(-.0035, .0035)
    p, n, _, _ = grund.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
    if p:
        mu.append((hv(p + n * .001), HR @ (Vector((s_ * 1.0, -.05, -.30 - .35 * u)) + n * .12)))
MU = fg.har(BVH, mu, lambda p, k: .034 + .016 * rng.random(), rng, .004, .0035, .55, .001)
slinga("skagg", SK, lambda t, k: .0040 * (1 - .75 * t ** 1.6), 5, BRONS, .7)
slinga("mustasch", MU, lambda t, k: .0026 * (1 - .7 * t ** 2), 5, BRONS, .8)


# ------------------------------------------------------------------ näckrosor: krans i håret och på tyget
def nackros(c, n, r, v0=0.):
    B = bas(n, (1, .3, .1))
    V_, F_ = [], []
    for varv, (ant, lut, l) in enumerate(((9, 18, 1.), (8, 38, .88), (7, 58, .70), (5, 74, .48))):
        for i in range(ant):
            a = 2 * math.pi * (i + .5 * (varv % 2)) / ant + v0
            ut, b0 = Vector((0, math.cos(a), math.sin(a))), len(V_)
            tv = Vector((0, -math.sin(a), math.cos(a)))
            for j in range(6):
                t = j / 5
                e = math.radians(lut + 22 * t)
                q = ut * (r * .10 + r * l * t * math.cos(e)) + Vector((1, 0, 0)) * r * l * t * math.sin(e)
                w = r * .23 * l * math.sin(math.pi * min(1, .18 + .80 * t)) ** .8
                for k in (-1, 0, 1):
                    V_.append(Vector(c) + B @ (q + tv * w * k + Vector((1, 0, 0)) * w * .35 * k * k))
            F_ += [(b0 + 3 * j + k, b0 + 3 * j + k + 1, b0 + 3 * j + k + 4, b0 + 3 * j + k + 3) for j in range(5) for k in (0, 1)]
    return V_, F_


def ihop(namn, delar, mat, tj=.0025):
    V_, F_ = [], []
    for v, q in delar:
        F_ += [tuple(i + len(V_) for i in x) for x in q]
        V_ += v
    o = objekt(namn, V_, F_, mat)
    mod(o, "SOLIDIFY", thickness=tj, offset=0)
    return o


def blad(c, n, r, v0):
    """Näckrosblad med skåra och svagt uppvikt kant."""
    B = bas(n, (math.cos(v0), math.sin(v0), .1))
    V_, F_ = [Vector(c)], []
    N = 26
    for j in (1, 2, 3):
        for i in range(N + 1):
            a = .16 + (2 * math.pi - .32) * i / N
            q = r * j / 3
            V_.append(Vector(c) + B @ Vector((.05 * r * (j == 3) + .02 * r * math.sin(3 * a) * j / 3, math.cos(a) * q, math.sin(a) * q)))
    F_ += [(0, i + 1, i + 2) for i in range(N)]
    F_ += [(1 + j * (N + 1) + i, 1 + (j + 1) * (N + 1) + i, 2 + (j + 1) * (N + 1) + i, 2 + j * (N + 1) + i) for j in (0, 1) for i in range(N)]
    return V_, F_


HARB = BVHTree.FromPolygons([tuple(p.co) for p in objekt_har.data.vertices], [tuple(q.vertices) for q in objekt_har.data.polygons])
kr = []
for i, a in enumerate((-100, -74, -47, -20, 14, 44, 72, 98)):
    a = math.radians(a)
    d = HR @ Vector((math.sin(a), -math.cos(a), .50)).normalized()
    c = hv((0, -.025, 1.622))
    p, n, _, _ = HARB.ray_cast(c + d * .5, -d)
    q, m, _, _ = BVH.ray_cast(c + d * .5, -d)
    p = max((x for x in (p, q) if x), key=lambda x: (x - c).dot(d))
    if i % 2:
        kr.append(nackros(p + d * .004, d + Vector((0, 0, .3)), .033 if i != 3 else .040, i))
    else:
        kr.append(blad(p + d * .006, d + Vector((0, 0, .5)), .036, a + 1.5))
ihop("krans", kr, BRONS)

# näckrosor och blad på vattnet, en ros på tyget
vb, vr = [], []
for x, y, r in ((.46, -.66, .15), (.64, -.40, .12), (.30, -.86, .13), (-.50, -.62, .14), (-.72, -.34, .16), (.80, -.05, .13), (-.30, -.95, .11), (.55, -.75, .10)):
    vb.append(blad((x, y, VY + .006), (rng.uniform(-.05, .05), rng.uniform(-.05, .05), 1), r, rng.uniform(0, 6)))
for x, y in ((.50, -.55), (-.60, -.50), (.22, -.80)):
    vr.append(nackros((x, y, VY + .015), (.1, -.1, 1), .075, x))
if TY:
    tb = BVHTree.FromPolygons([tuple(p) for p in TY[0]], [tuple(q) for q in TY[1]])
    p, n, _, _ = tb.ray_cast(Vector((.02, bak.y - .20, 2)), Vector((0, 0, -1)))
    if p:
        vr.append(nackros(p + Vector((0, 0, .008)), n if n.z > 0 else -n, .062, 1))
ihop("vattenblad", vb, BRONS, .006)
ihop("vattenrosor", vr, BRONS)

bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
v = objekt("vatten", [(-30, -30, VY), (30, -30, VY), (30, 30, VY), (-30, 30, VY)], [(0, 1, 2, 3)], VATTEN, False)
c = Vector((0, -.12, (VY + KV[:, 2].max()) / 2))
hc = hv((0, -.06, 1.57))
VYER = {"fram": ((-.5, -3.9, c.z + .25), c, 82), "snett": ((2.5, -2.9, c.z + .35), c, 82), "hoger": ((-2.9, -2.4, c.z + .3), c, 82), "bak": ((-1.4, 3.6, c.z + .6), c, 82),
        "ansikte": (hc + Vector((-.55, -1.25, .10)), hc + Vector((0, 0, -.05)), 70), "handV": (pf(.42, 0, 0) + Vector((-.10, -.55, .45)), pf(.40, 0, 0), 65),
        "handV2": (pf(.42, 0, 0) + Vector((.8, -.1, .2)), pf(.40, 0, 0), 65), "handH": (frosch + Vector((-.6, -.6, .35)), frosch, 65), "lag": ((-.15, -2.6, VY + .30), (0, 0, .82), 62), "lagV": ((.9, -2.2, VY + .25), (0, 0, .80), 70), "lagH": ((-1.1, -2.1, VY + .25), (0, 0, .80), 70), "sidH": ((-1.5, -.9, VY + .55), (0, -.05, .82), 75), "sidV": ((1.5, -.9, VY + .55), (0, -.05, .82), 75), "ovan": (hc + Vector((-.1, -.7, 1.3)), hc + Vector((.05, -.15, -.12)), 50)}
for b in BILDER:
    if b:
        bild.ta(f"{UT}{b}.png", *(tuple(x) if not isinstance(x, (int, float)) else x for x in VYER[b]))
print("KLAR", round(time.time() - t0), "s")
