r"""Näcken: eget verk. Han sitter på en sten i vattnet och spelar fiol, med vått tyg om höfterna, skägg, långt hår och näckrosor.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\nacken.py -- <hbm.blend> <ut.blend> <bildprefix> [bilder]
Fram är -Y. PROV = bildkvalitet, UTANTYG=1 hoppar över tygsimuleringen (för att prova ställningen)."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector, noise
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
# vänster hand: halsen ligger mellan tummen och pekfingret, pekfingret närmast snäckan
aV = (FZ * .90 - FY * .10 + FX * .10).normalized()
hV, R["handV"] = f.grepp_vid("handV", aV, FX * .86 + FY * .50, (.389, -.146, .8115), pf(.415, 0, .010))
R["overV"], R["underV"] = f.na("overV", "underV", hV, (.35, -.1, -1))
# höger hand: lätt grepp om stråken, handflatan nedåt
SY = (FY + FX * .02).normalized()
SM = pf(.222, 0, .0615)                                                     # där taglet möter strängarna
HB = .45
frosch = SM - SY * HB
aH = FX
for _ in range(4):
    hH, R["handH"] = f.grepp_vid("handH", aH, SY + FZ * .05, (.398, -.142, .784), frosch + SY * .088 + FZ * .012)
    R["overH"], R["underH"] = f.na("overH", "underH", hH, (-.8, .35, -.45))
    aH = (R["underH"].normalized() * .55 + FX * .55 - FZ * .22).normalized()
G = {"V": {"a": (34, 58, 40, 2), "b": (28, 62, 42, 2), "c": (32, 56, 40, 2), "d": (24, 50, 34, 2), "t": (-6, 8, -4)},
     "H": {"a": (22, 40, 22, 5), "b": (34, 46, 26, 4), "c": (36, 46, 26, 4), "d": (44, 50, 30, 2), "t": (8, 18, 12)}}
f.pose(R, G)
KV = f.stall(f.V, f.W)
OG = np.eye(len(f.NAMN))[[f.NAMN.index("huvud")]]
FOTZ = min(KV[f.vikt("fotV") > .5][:, 2].min(), KV[f.vikt("fotH") > .5][:, 2].min())
print("fötter", KV[f.vikt("fotV") > .5].min(0).round(3), KV[f.vikt("fotH") > .5].min(0).round(3), "huvud", KV[:, 2].max().round(3))

# ------------------------------------------------------------------ material (skissens; spelets bakas senare)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lommannen.py"), encoding="utf-8").read().split("def objekt(")[0].split("FIG = []")[1])
VATTEN = bild.material("vatten", (.012, .020, .018), 0, .06)

# ------------------------------------------------------------------ tyget: ett vått stycke om höfterna och över låren
V, W, F = f.V, f.W, f.F
arm = f.vikt("over", "under", "hand", "nyckel")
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
            r = (p - Vector((0, .01, z))).length + .012 if p and z > .74 else 0
            fri[i] = max(r, fri[i] + (.0010 if z < .93 else 0))             # faller rakt ned från höften, lite vidare nedåt
            q = Vector((0, .01, z)) + d * fri[i]
            h = float(np.clip(.5 + q.x / .14, 0, 1))
            t = float(np.clip((.965 - z) / .17, 0, 1))
            v.append(tuple(q)), w.append(pel * (1 - t) + (lv * h + lh * (1 - h)) * t)
    fs = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(RAD) for i in range(N)]
    return np.array(v), np.array(w), fs


if os.environ.get("UTANTYG"):
    TY = None
else:
    midja = (V[:, 2] > .925) & (V[:, 2] < MZ + .012) & (arm < .3) & (abs(V[:, 0]) < .25)
    FIL = BLEND[:-6] + "_tyg.npz"
    if os.environ.get("TYGKLAR"):                                           # samma tyg som förra gången: snabbare när bara annat ändras
        z_ = np.load(FIL)
        TY = z_["v"], [tuple(q) for q in z_["f"].tolist()]
    else:
        TY = fg.tyg(f, midja, "tyg", .010, lambda p, w: 1. if p[2] > .965 else 0., -.09, .30, .06, extra=duk, bilder=85)
        np.savez(FIL, v=TY[0], f=np.array(TY[1]))
    print("tyg", len(TY[0]), round(time.time() - t0), "s")

# ------------------------------------------------------------------ kroppen: det tyget täcker tas bort helt
dold = np.zeros(len(V), bool)
if TY:
    dold = (V[:, 2] < .985) & (V[:, 2] > .70) & (arm < .3) & (abs(V[:, 0]) < .30)
KF = [q for q in F if not dold[list(q)].all()] if TY else F
kropp = objekt("kropp", KV, KF, BRONS)
mod(kropp, "SUBSURF", levels=1, render_levels=2)
for i, (o, of) in enumerate(zip(f.OV, f.OF)):
    objekt(f"oga{i}", f.stall(o, np.repeat(OG, len(o), 0)), of, BRONS)
if TY:
    t = objekt("tyg", *TY, BRONS)
    mod(t, "SMOOTH", factor=.4, iterations=3)
    mod(t, "SOLIDIFY", thickness=.007, offset=1)
bv, bf = fg.farvat(kropp)
BVH = BVHTree.FromPolygons([tuple(p) for p in bv], [tuple(q) for q in bf])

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
objekt_har = slinga("har", H, lambda t, k: (.0062 + .0022 * (k % 3)) * (1 - .78 * t ** 2.2), 6, BRONS, .62)
sk = []
for i in range(520):                                                        # skägg och mustasch
    x, z = rng.uniform(-.062, .062), rng.uniform(1.442, 1.535)
    p, n, _, _ = grund.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
    if p is None:
        continue
    lapp = abs(x) < .026 and 1.496 < z < 1.516
    kind = z > 1.500 + max(0, abs(x) - .028) * 1.0 and not (abs(x) < .034 and 1.516 <= z < 1.528)
    if lapp or kind:
        continue
    d = Vector((x * 6 if z > 1.512 else x * 1.5, -.25, -1))
    sk.append((hv(p + n * .001), HR @ (d + n * .35), z))
SK = fg.har(BVH, [q[:2] for q in sk], lambda p, k: .035 + .075 * (sk[k][2] < 1.49) * rng.uniform(.5, 1.1), rng, .007, .005, .5, .004)
slinga("skagg", SK, lambda t, k: .0040 * (1 - .8 * t ** 1.6), 5, BRONS, .7)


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

# ------------------------------------------------------------------ stenen
bak = f.led("pelvis")
sits = min(KV[(f.vikt("pelvis") > .4)][:, 2].min(), KV[(f.vikt("lar") > .5) & (KV[:, 1] > -.12)][:, 2].min()) + .022
VY = FOTZ + .11                                                             # vattnet: över tårna och fotknölarna
BOT = VY - .75


def sten(namn, c, r, topp, botten, fro, flat=.35, N=150, M=90, e=2.7):
    V_, F_ = [], []
    for j in range(M + 1):
        ph = math.pi * j / M
        for i in range(N):
            a = 2 * math.pi * i / N
            sp = math.sin(ph) ** .72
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


sten("sten", (bak.x - .01, bak.y + .16, 0), (.47, .44), sits, BOT, 3)
fh = KV[f.vikt("fotH") > .5]
sten("fotsten", (fh[:, 0].mean() - .03, fh[:, 1].mean() + .02, 0), (.20, .26), fh[:, 2].min() + .012, BOT, 9, N=90, M=60)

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
        "ansikte": (hc + Vector((-.55, -1.25, .10)), hc + Vector((0, 0, -.05)), 70), "handV": (pf(.42, 0, 0) + Vector((-.25, -.85, .30)), pf(.40, 0, 0), 65),
        "handV2": (pf(.42, 0, 0) + Vector((.8, -.1, .2)), pf(.40, 0, 0), 65), "handH": (frosch + Vector((-.6, -.6, .35)), frosch, 65), "ovan": (hc + Vector((-.1, -.7, 1.3)), hc + Vector((.05, -.15, -.12)), 50)}
for b in BILDER:
    if b:
        bild.ta(f"{UT}{b}.png", *(tuple(x) if not isinstance(x, (int, float)) else x for x in VYER[b]))
print("KLAR", round(time.time() - t0), "s")
