r"""Sjöjungfru på sten (ärende 17): eget verk. Hon spanar ut över havet med handen över ögonen, en vuxen kvinna klädd i fjäll från nyckelbenen ned till stjärten.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\sjojungfru.py -- [bilder]
Fram är -Y. Inga bilder av andras verk är använda som mall. Ställningen är vald för att inte likna Den lille havfrue: upprätt, blicken uppåt utåt, armen lyft."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import saga as s  # noqa: E402
import saga_delar as sd  # noqa: E402
import figur as fg  # noqa: E402
from figur import Figur, bas, steg, objekt, mod, slinga  # noqa: E402
from form import Falt, brus3  # noqa: E402
V_ = (sys.argv[sys.argv.index("--") + 1:] + ["fram,snett,sida,narbild"])[0].split(",")
t0 = time.time()
S = s.scen(mark=False)
rng, rg = random.Random(23), np.random.default_rng(23)
import glob  # noqa: E402
HBM = glob.glob(s.TMP + "/hbm/**/human_base_meshes_bundle.blend", recursive=True)[0]
def form(f):
    """Subdivisionen krymper fingrarna: händerna görs kraftigare först."""
    f.V += fg.normaler(f.V, f.F) * (.0030 * steg(-f.V[:, 2], -.875, -.830) * (abs(f.V[:, 0]) > .26))[:, None]


f = Figur(HBM, "female", form)
V, W, F = f.V, f.W, f.F
ix = {n: i for i, n in enumerate(f.NAMN)}


def under_axeln(n, rot):
    while n:
        if n.startswith(rot):
            return True
        n = f.FAR[n]
    return False


ARM = W[:, [i for n, i in ix.items() if under_axeln(n, "nyckel")]].sum(1)
OVER = W[:, [i for n, i in ix.items() if under_axeln(n, "over")]].sum(1)
BEN = W[:, [i for n, i in ix.items() if under_axeln(n, "lar")]].sum(1)
# ---------------------------------------------------------------- stenens form: klippt av plan, rundad av vågorna
SIT = .728                                                                  # stenens översida
B = Falt((-1.25, -1.35, -.45), (.95, .95, .95), .017)
B.boll((.02, .16, .20), (.78, .74, .86), .01), B.boll((-.46, -.50, -.10), (.58, .52, .30), .10)
X = np.stack(np.meshgrid(*[B.lo[k] + B.h * np.arange(B.n[k]) for k in range(3)], indexing="ij"), -1)


def plan(n, p, k=.05):
    n = np.array(n, float) / np.linalg.norm(n)
    d = ((X - np.array(p)) @ n).astype(np.float32)
    h_ = np.clip(.5 + .5 * (B.d - d) / k, 0, 1)
    B.d = B.d * h_ + d * (1 - h_) + k * h_ * (1 - h_)


for n, p in (((.05, .04, 1), (0, .0, SIT)), ((.10, -1, .20), (0, -.50, .60)), ((1, -.2, .22), (.60, 0, .40)), ((.4, 1, .30), (.1, .66, .4)), ((-1, .25, .35), (-.52, .15, .55)), ((.8, -.8, .2), (.46, -.34, .3)), ((-.7, .7, .3), (-.55, .40, .3))):
    plan(n, p)
B.boll((.375, .20, .66), (.24, .24, .235), .16)                            # en högre klack där vänster hand vilar
B.slata(2)
Pb, Fb = B.nat()
Pb = np.asarray(Pb, float)
Fb = s.vanda(Pb, Fb)
Nb = fg.normaler(Pb, Fb)
flat = steg(Pb[:, 2], SIT - .06, SIT - .01)
Pb = Pb + Nb * ((brus3(Pb, 2.0, 2, 4) * .020 + brus3(Pb, 7, 4, 4) * .011) * (1 - .8 * flat))[:, None]
u_ = np.clip(-.10 - Pb[:, 2], 0, None)                                       # under vattnet: samma sten fortsätter ned till 1,9 m djup och blir bredare
Pb[:, :2] = Pb[:, :2] * (1 + .55 * u_)[:, None]
Pb[:, 2] -= u_ * 4.2
print("stenens botten", Pb[:, 2].min().round(2))
STENB = BVHTree.FromPolygons([tuple(p) for p in Pb], [tuple(x) for x in Fb])
# ---------------------------------------------------------------- ställningen
R = {"pelvis": (.02, .10, 1), "rygg": (.03, .06, 1), "brost": (.0, -.06, 1), "hals": (.03, -.20, 1), "nyckelV": (.94, .02, .02), "nyckelH": (-.90, -.10, .30), "larV": (.10, -1, -.10), "larH": (-.10, -1, -.10)}
G = {"V": {g: (10, 16, 12, 2) for g in "abcd"}, "H": {"a": (4, 10, 6, 0), "b": (6, 12, 8, 0), "c": (9, 15, 10, 0), "d": (13, 18, 12, 0)}}
G["V"]["t"], G["H"]["t"] = (4, 6, -14), (6, 12, 4)
f.pose(dict(R), G)
R["huvud"] = f.R["brost"] @ Matrix.Rotation(math.radians(16), 3, "Z") @ Matrix.Rotation(math.radians(5), 3, "X")
f.pose(dict(R), G)
HU = lambda p: f.R["huvud"] @ Vector(p) + f.T["huvud"]
HR = f.R["huvud"]
a = HR @ Vector((.93, -.30, .16))                                           # höger hand: skärm över ögonen
h, R["handH"] = f.grepp_vid("handH", a, HR @ Vector((.25, .75, .45)), (.392, -.070, .735), HU((-.035, -.158, 1.628)))
R["overH"], R["underH"] = f.na("overH", "underH", h, (-1, -.25, -.35))
p0, n0, _, _ = STENB.ray_cast(Vector((.335, .13, 1.4)), Vector((0, 0, -1)))      # vänster hand vilar på stenen: handflatan längs ytan
t = Vector((.72, -.52, 0))
t = (t - n0 * t.dot(n0)).normalized()
h, R["handV"] = f.grepp_vid("handV", t, n0.cross(t) * -1, (.388, -.055, .790), p0 + n0 * .004)
R["overV"], R["underV"] = f.na("overV", "underV", h, (.55, .9, .1))
f.pose(R, G)
print("handens ovansida mot stenens normal", round((f.R["handV"] @ Vector((1, 0, 0))).dot(n0), 2), "tumme", round((f.led("t0V", True) - f.led("handV")).dot(n0), 3))
for g in "abcdt":                                                           # varje finger läggs mot ytan
    B3 = [n for n in f.NAMN if n[0] == g and n[1].isdigit() and n[2] == "V"][-1]
    e = f.led(B3, True)
    q, n, _, _ = STENB.ray_cast(e + n0 * .15, -n0)
    if q:
        f.tryck(g + "V", q + n * .010, grans=((-22, 26), (0, 16), (0, 12), (-5, 6)))
f.pose(R, G)
KV = f.stall(V, W)
print("sittyta", KV[f.vikt("pelvis") > .5][:, 2].min().round(3), "hjässa", KV[:, 2].max().round(3), flush=True)

# ---------------------------------------------------------------- fjälldräkten och stjärten: ett enda skal
P0 = [f.led("hals"), f.led("brost"), f.led("rygg"), f.led("pelvis") + Vector((0, -.005, .02))]
STJ = [(.0, -.17, .872), (-.005, -.36, .852), (-.045, -.545, .765), (-.140, -.665, .590), (-.265, -.690, .390), (-.390, -.640, .215), (-.520, -.620, .110), (-.660, -.690, .085), (-.760, -.800, .125)]
RAD = [.150, .140, .124, .108, .090, .070, .052, .038, .028]
SP = s.spline([tuple(p) for p in P0] + STJ, 16)
TV = s.spline([(0, .010, 1.10), (0, .030, 1.00), (0, .015, .900)] + STJ, 14)
TR = np.interp(np.linspace(0, 1, len(TV)), np.linspace(0, 1, len(RAD) + 3), [.098, .122, .150] + RAD)
v, q, _ = s.ror(TV, TR, 48)
v = np.array(v)
k = steg(-v[:, 1], .55, .10) * steg(v[:, 2], 1.25, .95)                                                # bredare än hög över höfterna
v[:, 0] *= 1 + .16 * k
q += [tuple(range(48))[::-1], tuple(range(len(v) - 48, len(v)))]
stj = objekt("stj", v, q)
hals_ = 1.385 - .030 * np.clip(1 - (V[:, 0] / .11) ** 2, 0, 1) * (V[:, 1] < 0)      # ringningen strax under nyckelbenen
val = (OVER < .30) & (V[:, 2] < hals_) & (BEN < .75)
VS = fg.slata(V, F, ((V[:, 2] > 1.10) & (V[:, 2] < 1.36) & (V[:, 1] < .0) & (ARM < .35)).astype(float), 26, .6)      # slätt som ett livstycke
nv = np.where(~val & (ARM < .98) & (V[:, 2] > 1.12))[0]
kd = fg.KDTree(len(nv))
for i in nv:
    kd.insert(V[i], int(i))
kd.balance()
KANT = np.array([kd.find(p)[2] for p in V])                                 # avstånd till dräktens kant
VS = V + (VS - V) * steg(KANT, .008, .038)[:, None]
KH = f.stall(VS, W)                                                         # huden vid kanten, lika slät som dräkten
VS = VS + fg.normaler(VS, F) * (-.0045 + .0130 * steg(KANT, .0, .030))[:, None]      # går in under huden vid kanten
KS = f.stall(VS, W)
nr = -np.ones(len(V), int)
fs = [x for x in F if val[list(x)].all()]
an = sorted({i for x in fs for i in x})
nr[an] = range(len(an))
bal = objekt("bal", KS[an], [tuple(nr[i] for i in x) for x in fs])
import bmesh  # noqa: E402
b = bmesh.new()
b.from_mesh(bal.data)
bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(b, faces=[x for x in b.faces if len(x.verts) > 4])
b.to_mesh(bal.data)
b.free()
bpy.ops.object.select_all(action="DESELECT")
stj.select_set(True), bal.select_set(True)
bpy.context.view_layer.objects.active = bal
bpy.ops.object.join()
mod(bal, "REMESH", mode="VOXEL", voxel_size=float(os.environ.get("VOX", .0042)))
P, Fc = fg.farvat(bal)
bpy.data.objects.remove(bal)
P = np.asarray(P, float)
hoft = np.exp(-((P[:, 2] - 1.00) / .14) ** 2) * (P[:, 1] > -.32)
P = fg.slata(P, Fc, np.clip(.02 + hoft, 0, 1), 420, .6)
print("skal", len(P), round(time.time() - t0), "s", flush=True)
# fjäll: varv och plats runt om från ryggradens kurva
D = np.gradient(SP, axis=0)
D /= np.linalg.norm(D, axis=1, keepdims=True)
U, u = [], np.array((1., 0, 0))
for d in D:
    u = u - d * (u @ d)
    u /= np.linalg.norm(u)
    U.append(u)
U = np.array(U)
def narmast(m, val):
    kd = fg.KDTree(len(val))
    for i in val:
        kd.insert(SP[i], int(i))
    kd.balance()
    return np.array([kd.find(p)[1] for p in P[m]])


I = np.zeros(len(P), int)                                                   # bålen mäts mot ryggraden, inte mot stjärten som ligger framför
bal_ = P[:, 2] > 1.02
I[bal_], I[~bal_] = narmast(bal_, np.where(SP[:, 2] > .97)[0]), narmast(~bal_, np.arange(len(SP)))
ds = np.r_[0, np.linalg.norm(np.diff(SP, axis=0), axis=1)]
x = P - SP[I]
lg = (x * D[I]).sum(1)
x = x - lg[:, None] * D[I]
r_ = np.linalg.norm(x, axis=1)
med = np.array([np.median(r_[I == i]) if (I == i).sum() > 8 else np.nan for i in range(len(SP))])
med = np.interp(np.arange(len(SP)), np.where(~np.isnan(med))[0], med[~np.isnan(med)])
med = np.convolve(np.pad(med, 6, mode="edge"), np.ones(13) / 13, "valid")
NF = 34
br = 2 * math.pi * med / NF                                                 # fjällens bredd
rad_ = np.cumsum(ds / (br * .62))
va = rad_[I] + lg / (br[I] * .62)
th = np.arctan2((x * np.cross(D, U)[I]).sum(1), (x * U[I]).sum(1)) / (2 * math.pi) * NF


def fjall(u, v):
    """Överlappande fjäll: varje rad täcker nästa. Ger höjd 0..1 och avstånd till kanten."""
    k = np.floor(v)
    t = v - k
    ut, kant = np.zeros_like(v), np.zeros_like(v)
    a = u + .5 * ((k - 1) % 2)
    xa = a - np.round(a)
    slut = .95 * np.sqrt(np.clip(1 - (2 * np.abs(xa)) ** 2, 0, 1))
    over = t < slut
    b_ = u + .5 * (k % 2)
    xb = b_ - np.round(b_)
    ho = lambda tt, xx: .25 + .42 * tt - .5 * xx * xx - .10 * np.exp(-(xx / .05) ** 2)      # tippar ut mot spetsen, svag köl
    return np.where(over, ho(t + 1, xa), ho(t, xb))


hj = fjall(th, va)
ov = steg(-SP[I][:, 2] * 0 + va, 0, 3)
N = fg.normaler(P, Fc)
kd = fg.KDTree(len(KS))
for i in np.where(val)[0]:
    kd.insert(KS[i], int(i))
kd.balance()
tunn = np.array([steg(KANT[kd.find(p)[1]], .006, .055) if p[2] > 1.06 else 1. for p in P], float)
P = P + N * ((hj - .6) * br[I] * .20 * tunn)[:, None]
sys.argv = [sys.argv[0], "--", s.UTB, "", "", "", "", ""]              # lom_spel läser argumenten vid import
import lom_spel as LS  # noqa: E402
LS.PRE = "sj"


def brons():
    m, N_, kan, _, hojd = LS.kanaler(True)
    m.name = "brons"
    b_, ut, bu = N_.n.new("ShaderNodeBsdfPrincipled"), N_.n.new("ShaderNodeOutputMaterial"), N_.n.new("ShaderNodeBump")
    bu.inputs["Distance"].default_value = 1
    # utomhus vid havet: grön ärg i rinnmärken och på ovansidor, saltrand nederst på fenan. Fin, men inte nyputsad
    M_ = s.Nod.__new__(s.Nod)
    M_.m, M_.t, M_.p = m, m.node_tree, b_
    Pw = M_.pos()
    arg = M_.ma("MULTIPLY", sd.drag(M_, Pw, (30, 30, 2.2), .50, .68), M_.ramp(M_.brus(Pw, 3.2, 4), .40, .62))
    arg = M_.ma("MAXIMUM", M_.ma("MULTIPLY", arg, .55), M_.ma("MULTIPLY", M_.ma("MULTIPLY", M_.ramp(M_.upp(), .35, .85), M_.ramp(M_.brus(Pw, 11, 6), .47, .64)), .46))
    arg = M_.ma("MULTIPLY", arg, M_.ma("SUBTRACT", 1., M_.ma("MULTIPLY", M_.ramp(sd.zled(M_, Pw), 1.44, 1.50), .55)))      # mindre i ansiktet
    salt = M_.ma("MULTIPLY", M_.ramp(M_.ma("ADD", sd.zled(M_, Pw), M_.ma("MULTIPLY", M_.brus(Pw, 8, 5), .20, k=False), k=False), .36, .10), M_.ma("MULTIPLY", M_.ramp(M_.brus(Pw, 13, 6), .38, .66), .50))
    kan = dict(kan)
    kan["farg"] = M_.mix(salt, M_.mix(arg, kan["farg"], M_.mix(M_.brus(Pw, 40, 4), (.060, .125, .105), (.130, .215, .180))), (.105, .130, .112))
    kan["stravt"] = M_.ma("MAXIMUM", kan["stravt"], M_.ma("MULTIPLY", M_.ma("MAXIMUM", arg, salt), .85))
    kan["metall"] = M_.ma("MULTIPLY", kan["metall"], M_.ma("SUBTRACT", 1., M_.ma("MULTIPLY", M_.ma("MAXIMUM", arg, salt), .8)))
    for p, q_ in ((kan["farg"], b_.inputs["Base Color"]), (kan["stravt"], b_.inputs["Roughness"]), (kan["metall"], b_.inputs["Metallic"]), (hojd, bu.inputs["Height"]), (bu.outputs[0], b_.inputs["Normal"]), (b_.outputs[0], ut.inputs[0])):
        N_.l.new(p, q_)
    return m


BR = brons()
objekt("skal", P, Fc, BR)
kropp = objekt("kropp", KH, [x for x in F if (BEN[list(x)].max() < .3 and (V[list(x)][:, 2] - hals_[list(x)]).min() > -.022) or OVER[list(x)].max() > .275 or KANT[list(x)].max() < .036 and V[list(x)][:, 2].min() > 1.15], BR)
mod(kropp, "SUBSURF", levels=1, render_levels=2)
OG = np.eye(len(f.NAMN))[[ix["huvud"]]]
for i, (o, of) in enumerate(zip(f.OV, f.OF)):
    objekt(f"oga{i}", f.stall(o, np.repeat(OG, len(o), 0)), of, BR)
# kanten på dräkten: en smal valk av små musslor längs ringningen
# ---------------------------------------------------------------- stjärtfenan: två lober med strålar
T = Vector(SP[-1] - SP[-5]).normalized()
UPP = (Vector((.10, -.25, 1)) - T * Vector((.10, -.25, 1)).dot(T)).normalized()
SI = T.cross(UPP)
NA, NR, v, q = 121, 26, [], []
for i in range(NA):
    a = math.radians(-82 + 164 * i / (NA - 1))
    L = .40 * (.30 + .70 * abs(math.sin(1.12 * a)) ** .85) * (1 - .30 * max(0, abs(a) - 1.15) / .28) * (1 + .035 * math.sin(a * 24))
    for j in range(NR + 1):
        t = j / NR
        r = .012 + L * t
        vik = .0075 * math.sin(a * 24) * min(1, t * 2.5) + .016 * math.sin(a * 5 + 1.2) * t
        a2 = a * (.40 + .60 * min(1, t * 1.8))                              # smal vid roten
        p = Vector(SP[-1]) - T * .03 + T * (r * math.cos(a2)) + SI * (r * math.sin(a2)) + UPP * (vik + .30 * r * r * (1 if a < 0 else 1.5) - .02 * t)
        v.append(p)
q = [(i * (NR + 1) + j, i * (NR + 1) + j + 1, (i + 1) * (NR + 1) + j + 1, (i + 1) * (NR + 1) + j) for i in range(NA - 1) for j in range(NR)]
fe = objekt("fena", v, q, BR)
mod(fe, "SOLIDIFY", thickness=.009, offset=0), mod(fe, "SUBSURF", levels=1, render_levels=1)
# ---------------------------------------------------------------- stenen: klippt av plan, rundad av vågorna
m = s.Nod("sten")
Ps = m.pos()
g = m.mix(m.ramp(m.brus(Ps, 190, 3), .40, .60), (.125, .120, .115), (.215, .205, .190))
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(Ps, 330, 2), .60, .66), .7), g, (.045, .043, .042))
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(Ps, 270, 2), .62, .68), .6), g, (.36, .32, .28))
g = m.mix(m.ramp(m.brus(Ps, 2.4, 7, .62), .36, .64), g, m.mix(1, g, (.54, .51, .45), "MULTIPLY"))
g = m.mix(m.ma("MULTIPLY", m.ramp(m.brus(Ps, 7, 7, .7), .52, .66), .5), g, m.mix(1, g, (.62, .60, .55), "MULTIPLY"))
z = m.n("SeparateXYZ")
m.l(Ps, z.inputs[0])
zz = m.ma("ADD", z.outputs[2], m.ma("MULTIPLY", m.brus(Ps, 5, 4), .10, k=False), k=False)
vat = m.ramp(zz, .26, .16)
g = m.mix(vat, g, m.mix(m.brus(Ps, 25), (.012, .014, .010), (.045, .050, .026)))
lav = m.ma("MULTIPLY", m.ramp(m.brus(Ps, 21, 7, .66), .555, .60), m.ma("MULTIPLY", m.ramp(m.brus(Ps, 3.2, 3), .46, .60), m.ramp(zz, .42, .55)))
g = m.mix(lav, g, m.mix(m.ramp(m.brus(Ps, 1.8, 2), .48, .54), (.33, .34, .29), (.36, .23, .045)))      # vit och orange kustlav
band = m.ma("MULTIPLY", m.ma("MULTIPLY", m.ramp(zz, .27, .31), m.ramp(zz, .43, .36)), .55)      # ljus saltrand där vattnet brukar stå
g = m.mix(band, g, m.mix(m.brus(Ps, 30, 5), (.17, .17, .15), (.27, .27, .24)))
g = m.mix(m.ma("MULTIPLY", m.ma("MULTIPLY", sd.drag(m, Ps, (11, 11, .9), .48, .66), m.ramp(zz, .34, .55)), .55), g, m.mix(1, g, (.42, .42, .36), "MULTIPLY"))      # rinnmärken
sp_ = m.ma("MAXIMUM", sd.spillning(m, Ps, 6, .20, .16), m.ma("MULTIPLY", m.ma("MULTIPLY", sd.drag(m, Ps, (34, 34, 1.6), .60, .66), m.ramp(m.brus(Ps, 2.7, 2), .60, .64)), m.ramp(zz, .55, .75)))      # fågelspillning, även lite som runnit
g = m.mix(m.ma("MULTIPLY", sp_, .78), g, (.36, .355, .32))
hh = m.ma("ADD", m.ma("MULTIPLY", m.brus(Ps, 14, 8, .6), .8, k=False), m.ma("MULTIPLY", m.brus(Ps, 90, 3), .25, k=False), k=False)
m.ut(g, m.ma("SUBTRACT", .86, m.ma("MULTIPLY", vat, .5)), hh, .016)
objekt("sten", Pb, Fb, m.m)
m = s.Nod("tang")                                                           # blåstång vid vattenlinjen
TANG = m.ut(m.mix(m.brus(m.pos(), 30, 4), (.016, .014, .005), (.052, .040, .013)), .34, m.brus(m.pos(), 120, 3), .002)
tr_ = []
for _ in range(1300):
    a = rng.uniform(-math.pi, math.pi)
    o = Vector((math.cos(a) * 1.6 - .1, math.sin(a) * 1.6 - .05, rng.uniform(.0, .13) + .035 * math.sin(a * 4) + .02 * math.sin(a * 9)))
    q, n, _, _ = STENB.ray_cast(o, (Vector((-.10, .0, o.z)) - o).normalized())
    if q is None or math.sin(a * 3 + 1) + rng.uniform(-.8, .8) < -.35:
        continue
    side = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * .55
    L_, W_ = [q - n * .004], rng.uniform(.08, .24)
    for i in range(9):
        p = L_[-1] + (Vector((0, 0, -1)) + side).normalized() * W_ / 9
        side = side * .8 + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * .22
        h_, n_, _, _ = STENB.find_nearest(p)
        if (p - h_).dot(n_) < .006:
            p = h_ + n_ * rng.uniform(.004, .010)
        L_.append(p)
    tr_.append(L_)
    for _ in range(2):                                                      # tången grenar sig
        j = rng.randint(3, 6)
        d_ = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * .022
        tr_.append([L_[i] + d_ * (i - j) / 5 for i in range(j, 10)])
slinga("tang", tr_, lambda t, k: (.0042 + .0028 * (k % 3)) * (.55 + .45 * abs(math.sin(9 * t + k))) * (1 - .5 * t ** 3), 6, TANG, .35)
# ---------------------------------------------------------------- håret: långt, bakåtstruket, delvis fram över vänster axel
grund = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(x) for x in F])
KROPP = BVHTree.FromPolygons([tuple(p) for p in np.vstack([KV, P])], [tuple(x) for x in F if BEN[list(x)].max() < .3 and OVER[list(x)].max() < .6] + [tuple(int(i) + len(KV) for i in x) for x in Fc])
BR_ = lambda p: f.R["brost"] @ Vector(p) + f.T["brost"]


def utanfor(q, av):
    h, n, _, a = KROPP.find_nearest(q)
    ute = (q - h).dot(n)
    return h + n * av if ute < av else q


H = []
for k in range(1500):
    a, h = rng.uniform(-math.pi, math.pi), rng.random()                     # fästet på huvudet
    d = Vector((math.sin(a) * math.sqrt(1 - h * h), -math.cos(a) * math.sqrt(1 - h * h), h - .8 * (1 - h) * min(1, max(0, (abs(a) - .5) / .6)))).normalized()
    p, n, _, _ = grund.ray_cast(Vector((0, -.01, 1.60)) + d * .5, -d)
    if p is None or p.z < (1.624 if p.y < -.112 else 1.624 - (p.y + .112) * 1.15 if p.y < -.025 else 1.50) or p.z < 1.50:
        continue
    sx = 1 if p.x > .012 else -1                                            # benan sitter strax till vänster om mitten
    bak = steg(p.y, -.06, .07)
    fram = sx > 0 and bak < .75 and rng.random() < .62 or sx < 0 and bak < .4 and rng.random() < .25
    b1, b2 = rng.uniform(-1, 1), rng.uniform(-1, 1)
    djup = rng.uniform(0, 1)
    Q = [HU(p - n * .002)]
    malr = Vector((sx * .95, .28 + .2 * b1, .05 - .15 * djup)).normalized()      # hårets väg längs skallen, bakåt och åt sidan
    for w_ in (.12, .38, .68):
        pp, nn, _, _ = grund.ray_cast(Vector((0, -.01, 1.60)) + d.lerp(malr, w_).normalized() * .5, -d.lerp(malr, w_).normalized())
        if pp is not None:
            Q.append(HU(pp + nn * (.003 + .012 * w_ + .006 * djup * w_)))
    if fram:                                                                # fram över axeln
        Q += [HU((sx * (.090 + .012 * djup), -.005 + .018 * b1, 1.555)), HU((sx * (.088 + .012 * djup), .0 + .022 * b1, 1.478)),
              BR_((sx * (.098 + .016 * b1), -.050 + .022 * b2, 1.405)), BR_((sx * (.100 + .026 * b1), -.150, 1.300)), BR_((sx * (.105 + .026 * b1), -.180, 1.190 + .035 * b2)), BR_((sx * (.100 + .022 * b1), -.170, 1.100 + .06 * b2))]
        slut_ = rng.choice((.80, .88, .94, 1.))
    else:                                                                   # ned över ryggen
        x = p.x * .6 + sx * .035
        Q += [HU((x * 1.15 + .012 * b1, .092 + .016 * djup - abs(x) * .35, 1.555)), HU((x * 1.2 + .015 * b1, .082 + .020 * djup, 1.475)),
              BR_((x * 1.5 + .02 * b1, .105 + .016 * djup, 1.385)), BR_((x * 1.8 + .03 * b1, .125 + .016 * djup, 1.250)), BR_((x * 1.8 + .04 * b1, .120, 1.120)), BR_((x * 1.6 + .04 * b1, .115, 1.030 + .06 * b2))]
        slut_ = rng.choice((.76, .84, .92, 1.))
    Q = [Vector(q_) for q_ in s.spline([tuple(q_) for q_ in Q], 8)]
    Q = Q[:max(10, int(len(Q) * slut_))]
    fas = 1.6 * p.x / .08 + 1.3 * p.y / .08 + rng.uniform(-.45, .45)          # grannar vågar sig tillsammans
    for j in range(7):                                                      # sju trådar i varje lock
        v0 = 2 * math.pi * j / 6
        ny_ = []
        for i, q_ in enumerate(Q):
            t = i / (len(Q) - 1)
            T_ = (Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]).normalized()
            u = T_.cross(Vector((.2, .9, .3))).normalized()
            w = T_.cross(u)
            rr = (0 if j == 6 else 1) * (.0080 * (1 - t ** 1.6) * (.35 + .65 * steg(t, .0, .18)) + .0004)
            vv = v0 + 7 * t
            va_ = .019 * steg(t, .22, .62)
            q2 = q_ + (u * math.cos(vv) + w * math.sin(vv)) * rr + u * math.sin(fas + 17 * t) * va_ + w * math.cos(fas + 17 * t) * va_ * .7
            ny_.append(utanfor(q2, .0035 + (.004 * (j % 3) + .010 * djup) * steg(t, .0, .12)))
        for _ in range(2):
            ny_ = [ny_[0]] + [(ny_[i - 1] + ny_[i] * 2 + ny_[i + 1]) / 4 for i in range(1, len(ny_) - 1)] + [ny_[-1]]
        H.append(ny_[:len(ny_) - rng.randint(0, 5)])
print("hår", len(H), round(time.time() - t0), "s", flush=True)
slinga("har", H, lambda t, k: (.0030 + .0011 * (k % 3)) * (1 - .93 * t ** 3.0) * min(1, .18 + 11 * t), 5, BR, .8)
# ---------------------------------------------------------------- vattnet
m = s.Nod("vatten")
Pv = m.pos()
m.ut((.012, .030, .032), .07, m.ma("ADD", m.brus(Pv, 1.6, 5), m.ma("MULTIPLY", m.brus(Pv, 7, 4), .3, k=False), k=False), .10)
bpy.ops.mesh.primitive_plane_add(size=400)
bpy.context.object.data.materials.append(m.m)
bpy.ops.wm.save_as_mainfile(filepath=s.UTB + "/sjojungfru.blend", compress=True)
K = {"fram": ((-.35, -5.2, 1.35), (-.10, 0, .78), 58), "snett": ((-3.2, -4.0, 1.4), (-.12, -.1, .76), 58), "sida": ((4.4, -2.4, 1.35), (-.05, -.1, .78), 58), "narbild": ((-.15, -2.0, 1.50), (-.02, 0, 1.33), 62), "bak": ((1.4, 4.8, 1.5), (0, 0, .8), 58), "fena": ((-1.4, -2.6, .9), (-.5, -.6, .3), 50)}
for x in V_:
    s.bild.ta(f"{s.UTB}/sj_{x}.png", *K[x])
s.ark([f"{s.UTB}/sj_{x}.png" for x in V_], s.UTB + "/sjojungfru.jpg", 2)
print("KLAR", round(time.time() - t0), "s")
