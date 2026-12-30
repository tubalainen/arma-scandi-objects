r"""Torgtanten: eget verk, en påhittad äldre kvinna på torget. Hon synar ett äpple i vänster hand och har en välfylld tygkasse i höger. Kappa med skärp, basker, glasögon och knut i nacken.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\torgtant.py -- <hbm.blend> <ut.blend> <bildprefix> [bilder]
Fram är -Y. PROV = bildkvalitet, NYTT = plagg som ska simuleras om."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Matrix, Vector, noise
import functools
print = functools.partial(print, flush=True)
from mathutils.bvhtree import BVHTree
import bmesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild
import figur as fg
from figur import Figur, bas, steg, objekt, mod, slinga
IN, BLEND, UT = sys.argv[sys.argv.index("--") + 1:][:3]
BILDER = (sys.argv[sys.argv.index("--") + 1:] + [""])[3].split(",")
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bild.scen((900, 1300), int(os.environ.get("PROV", 48)), .8)
rng = random.Random(23)


def form(f):
    """Rundare om livet, axlarna och kinderna än grundkroppen."""
    V = f.V
    arm = (abs(V[:, 0]) > .19 + .10 * steg(1.36 - V[:, 2], 0, .5)) & (V[:, 2] > .60)
    bal = steg(V[:, 2], .70, .95) * (1 - steg(V[:, 2], 1.24, 1.40)) * ~arm
    V[:, 0] *= 1 + .13 * bal
    V[:, 1] -= .040 * bal * steg(-V[:, 1], -.02, .06)
    V[:, 1] += .015 * bal * steg(V[:, 1], .0, .06)
    E = np.array([(q[i], q[(i + 1) % len(q)]) for q in f.F for i in range(len(q))])
    n = np.bincount(E.ravel(), minlength=len(V))[:, None]
    m = (steg(V[:, 2], .92, 1.0) * (1 - steg(V[:, 2], 1.34, 1.40)) * (1 - steg(abs(V[:, 0]), .36, .42)))[:, None]
    for _ in range(40):
        S_ = np.zeros_like(V)
        np.add.at(S_, E[:, 0], V[E[:, 1]])
        np.add.at(S_, E[:, 1], V[E[:, 0]])
        V += (S_ / np.maximum(n, 1) - V) * .5 * m
    N = fg.normaler(V, f.F)
    hand = steg(-V[:, 2], -.875, -.840) * (abs(V[:, 0]) > .26)              # knubbiga händer
    V += N * (.0028 * hand + .0016 * steg(-V[:, 2], -.785, -.765) * (hand > 0))[:, None]
    for x, z, s, a in KINDER:                                               # kinder, haka och påsar som hör åldern till
        for sg in (-1, 1):
            d2 = ((V[:, 0] - sg * x) / s) ** 2 + ((V[:, 2] - z) / s) ** 2
            V += N * (a * np.exp(-d2) * (V[:, 1] < -.05) * (V[:, 2] > 1.38))[:, None]


KINDER = ((.040, 1.480, .020, .0045), (.034, 1.447, .016, .0040), (.0, 1.425, .020, .0025), (.030, 1.522, .007, .0012))
f = Figur(IN, "female", form)
V, W, F = f.V, f.W, f.F
ix = {n: i for i, n in enumerate(f.NAMN)}
N = fg.normaler(V, F)
# ------------------------------------------------------------------ ställningen: lugn, lite framåtböjd, blicken på äpplet
G = {"V": {"a": (10, 26, 18, 4), "b": (12, 28, 18, 0), "c": (14, 30, 20, 0), "d": (18, 32, 20, -4), "t": (6, 14, 8)},
     "H": {"a": (52, 84, 46, 0), "b": (54, 86, 46, 0), "c": (56, 86, 46, 0), "d": (58, 86, 46, 0), "t": (24, 34, 26)}}
R = {"pelvis": (.03, .0, 1), "rygg": (-.01, -.05, 1), "brost": (-.03, -.11, 1), "hals": (.0, -.34, 1), "nyckelV": (.95, -.14, .02), "nyckelH": (-.95, -.06, -.10)}
f.pose(dict(R), G)
R["huvud"] = f.R["brost"] @ Matrix.Rotation(math.radians(13), 3, "Z") @ Matrix.Rotation(math.radians(9), 3, "X")
APPLE, HANDTAG = Vector((.085, -.375, 1.165)), Vector((-.352, -.055, .800))
f.pose(dict(R), G)
h, R["handV"] = f.grepp_vid("handV", (-.93, -.30, .10), (.26, -.95, -.10), (.330, -.075, .782), APPLE)   # handflatan uppåt, fingrarna in mot kroppen: äpplet syns framifrån
R["overV"], R["underV"] = f.na("overV", "underV", h, (.55, .35, -.75))
h, R["handH"] = f.grepp_vid("handH", (-.06, -.06, -1), (0, -1, 0), (.368, -.068, .772), HANDTAG)
R["overH"], R["underH"] = f.na("overH", "underH", h, (-.55, .75, -.1))
f.pose(R, G)
for q, x, y, vr in (("V", .105, -.050, 13), ("H", -.080, .015, -12)):
    ank = Vector(f.B["fot" + q][0])
    R["lar" + q], R["vad" + q] = f.na("lar" + q, "vad" + q, (x, y, ank.z + .010), (.1 if q == "V" else -.1, -1, 0))
    R["fot" + q] = Matrix.Rotation(math.radians(vr), 3, "Z") @ Matrix.Rotation(math.radians(6), 3, "X")
f.pose(R, G)
for g_ in "abcdt":                                                          # fingrarna sluter om äpplet och om kassens handtag
    n_ = [n for n in f.NAMN if n[0] == g_ and n[1].isdigit()]
    s_ = (f.led([n for n in n_ if n[2] == "V"][-1], True) - APPLE).normalized()
    s_ = Vector((s_.x, s_.y, 0)).normalized() * .985 + Vector((0, 0, -.17 if g_ != "t" else -.30))
    f.tryck(g_ + "V", APPLE + s_.normalized() * .0455, **({} if g_ == "t" else {"grans": ((-12, 85), (6, 95), (4, 62), (-8, 8))}))
for g_ in "abcd":
    kn = f.led(g_ + "0H")
    f.tryck(g_ + "H", Vector((HANDTAG.x + .020, kn.y, HANDTAG.z + .006)), grans=((30, 85), (30, 105), (10, 70), (-3, 3)))
f.tryck("tH", Vector((HANDTAG.x + .012, f.led("a0H").y + .004, HANDTAG.z - .014)), grans=((-12, 70), (0, 80), (-20, 62), (0, 0)))
KV = f.stall(V, W)
import lom_spel as LS
LS.PRE = "grund"


def lommat(namn, brons):
    m, N_, kan, _, hojd = LS.kanaler(brons)
    m.name = namn
    b, ut, bu = N_.n.new("ShaderNodeBsdfPrincipled"), N_.n.new("ShaderNodeOutputMaterial"), N_.n.new("ShaderNodeBump")
    bu.inputs["Distance"].default_value = 1
    for x, y in ((kan["farg"], b.inputs["Base Color"]), (kan["stravt"], b.inputs["Roughness"]), (kan["metall"], b.inputs["Metallic"]), (hojd, bu.inputs["Height"]), (bu.outputs[0], b.inputs["Normal"]), (b.outputs[0], ut.inputs[0])):
        N_.l.new(x, y)
    return m


BRONS, GRANIT = lommat("brons", True), lommat("granit", False)


# ------------------------------------------------------------------ kappan
def under_axeln(n, rot="nyckel"):
    while n:
        if n.startswith(rot):
            return True
        n = f.FAR[n]
    return False


ARM = W[:, [i for n, i in ix.items() if under_axeln(n)]].sum(1)
UTANARM = BVHTree.FromPolygons([tuple(p) for p in V], [q for q in F if ARM[list(q)].max() < .3])
HELA = fg.KDTree(len(V))
for i, p in enumerate(V):
    HELA.insert(p, i)
HELA.balance()
MIDJA = 1.045
bredd = np.clip((V[:, 2] - .45) / .10, 0, 1) * np.clip((MIDJA - V[:, 2]) / .06, 0, 1) * (ARM < .3)


def ringar(z0, z1, n, vidga, ut, N_=96):
    def extra(*_):
        v, w, r = [], [], np.zeros(N_)
        for k in range(n + 1):
            z = z0 + (z1 - z0) * k / n
            for i in range(N_):
                a = 2 * math.pi * i / N_
                d = Vector((math.sin(a), -math.cos(a), 0))
                c = Vector((0, .01, z))
                p = UTANARM.ray_cast(c + d * .6, -d)[0]
                r[i] = max((p - c).length + ut if p and z > .74 else 0, r[i] + (vidga if k else 0))
                q = c + d * (r[i] + .010 * math.sin(a * 9 + 1) * steg(k / n, .1, .8))
                v.append(tuple(q))
                pw = np.zeros(len(f.NAMN))
                pw[ix["pelvis"]] = 1
                w.append(pw)
        return np.array(v), np.array(w), [(k * N_ + i, k * N_ + (i + 1) % N_, (k + 1) * N_ + (i + 1) % N_, (k + 1) * N_ + i) for k in range(n) for i in range(N_)]
    return extra


ingen = np.zeros(len(V), bool)
ingen[[i for q in F[:2] for i in q]] = True
PLAGG = {
    "kappa": dict(valj=((V[:, 2] > .95) & (V[:, 2] < 1.40) & (ARM < .5)) | ((ARM >= .3) & (V[:, 2] > .885) & (f.vikt("hand") < .5)), ut=.021, krymp=-.03, styv=2.6, massa=.3, bilder=66,
                  pinna=lambda p, w: 1. if (abs(p[0]) < .24 and (p[2] < MIDJA + .008 or p[2] > 1.365)) or (abs(p[0]) > .25 and p[2] < .925) else .05),
    "skort": dict(valj=ingen, ut=0, krymp=-.02, styv=1.8, massa=.35, bilder=80, kropp=V + N * (.030 * bredd)[:, None], extra=ringar(MIDJA, .40, 26, .0042, .024), pinna=lambda p, w: 1. if p[2] > MIDJA - .025 else 0.),
}
TY = {}
for namn, k in PLAGG.items():
    FIL = f"{BLEND[:-6]}_{namn}.npz"
    if os.path.exists(FIL) and namn not in os.environ.get("NYTT", "").split(","):
        z_ = np.load(FIL)
        TY[namn] = z_["v"], [tuple(i for i in q if i >= 0) for q in z_["f"].tolist()]
        continue
    TY[namn] = fg.tyg(f, k["valj"], namn, k["ut"], k["pinna"], k["krymp"], k["styv"], k["massa"], k.get("kropp"), k["bilder"], extra=k.get("extra"))
    np.savez(FIL, v=TY[namn][0], f=np.array([(*q, -1)[:4] for q in TY[namn][1]]))
    print("plagg", namn, len(TY[namn][0]), round(time.time() - t0), "s")
def armveck(v, q):
    """Småknottret vid armbågarna slätas och ersätts av några få större tygveck."""
    for h in "VH":
        a, e, b = f.led("over" + h), f.led("under" + h), f.led("under" + h, True)
        L, vikt, S_, AZ = [1e9] * len(v), np.zeros(len(v)), np.zeros(len(v)), np.zeros(len(v))
        inn = ((a - e).normalized() + (b - e).normalized()).normalized()    # armvecket: där trycks tyget ihop
        for p0, p1, sg in ((e, a, -1), (e, b, 1)):
            d = p1 - p0
            for i, x in enumerate(v):
                w = Vector(x) - p0
                t = w.dot(d) / d.length_squared
                r_ = (w - d * max(0, min(1, t))).length
                if r_ < .085 and t > -.05 and t < 1.02 and r_ < L[i]:
                    L[i], S_[i], AZ[i] = r_, sg * max(0, t) * d.length, (w - d * t).normalized().dot(inn)
                    vikt[i] = float(steg(1.0 - t if sg > 0 else .80 - t, .0, .15))
        v = fg.slata(v, q, vikt, 26, .6)
        n = fg.normaler(v, q)
        A = .0070 * np.exp(-(S_ / .085) ** 2) * (.45 + .55 * np.clip(AZ, -.3, 1)) * vikt
        v = v + n * (A * np.sin(2 * math.pi * S_ / .052 + 1.3 * AZ) + .004 * vikt)[:, None]
    return v


TY["kappa"] = armveck(*TY["kappa"]), TY["kappa"][1]
for namn, (v, q) in TY.items():
    o = objekt(namn, v, q, BRONS)
    mod(o, "SMOOTH", factor=.45, iterations=3)
    mod(o, "SOLIDIFY", thickness=.008, offset=1)
bpy.context.view_layer.update()
TV = {n: fg.farvat(bpy.data.objects[n]) for n in TY}
BV = {n: BVHTree.FromPolygons([tuple(p) for p in v], q) for n, (v, q) in TV.items()}

# ------------------------------------------------------------------ kroppen: händer, hals, huvud och vader syns
syns = (f.vikt("hand") + W[:, [i for n, i in ix.items() if n[0] in "tabcd" and n[1:2].isdigit()]].sum(1) > .15) | (V[:, 2] > 1.36) & (ARM < .4) | (V[:, 2] < .60) & (ARM < .3)
kropp = objekt("kropp", KV, [q for q in F if syns[list(q)].any()], BRONS)
mod(kropp, "SUBSURF", levels=2, render_levels=2)
vila_ = objekt("vila", V, [tuple(p.vertices) for p in kropp.data.polygons])
mod(vila_, "SUBSURF", levels=2)
kv_, kf_ = fg.farvat(kropp)
P_ = fg.farvat(vila_)[0]
bpy.data.objects.remove(vila_), bpy.data.objects.remove(kropp)
MUN = 1.4735                                                                # munnens höjd i grundställningen
x_, z_ = np.abs(P_[:, 0]), P_[:, 2]
ansikte_ = (P_[:, 1] < -.050) & (z_ > 1.40)
djup = np.zeros(len(P_))


def rynka(pkt, djup_, bredd_):
    """Mjuk fåra längs en linje i ansiktet (speglad), med en liten valk på utsidan."""
    global djup
    K = np.array(fg.kurva([(a, 0, b) for a, b in pkt], 8))[:, [0, 2]]
    d = np.sqrt((x_[:, None] - K[:, 0]) ** 2 + (z_[:, None] - K[:, 1]) ** 2)
    i, d = d.argmin(1), d.min(1)
    t = np.sin(np.pi * np.clip((i + .5) / len(K), .06, .94))
    djup += (-djup_ * np.exp(-(d / bredd_) ** 2) + .45 * djup_ * np.exp(-((d - 2.0 * bredd_) / (1.2 * bredd_)) ** 2)) * t * ansikte_


rynka([(.0165, 1.500), (.0235, 1.489), (.0300, 1.474), (.0315, 1.462)], .0026, .0024)      # näsa till mungipa
rynka([(.0265, 1.466), (.0290, 1.455), (.0285, 1.445)], .0016, .0022)                      # mungipan ned
rynka([(.018, 1.5195), (.032, 1.5135), (.046, 1.5190)], .0016, .0020)                      # påsar under ögonen
for k in (-1, 0, 1):
    rynka([(.0560, 1.535 + .003 * k), (.0620, 1.536 + .007 * k), (.0670, 1.537 + .012 * k)], .0011, .0013)     # skrattrynkor
for k in range(3):
    rynka([(.0, 1.575 + .0095 * k), (.018, 1.5775 + .0095 * k), (.036, 1.574 + .0095 * k)], .0009, .0015)      # panna
kn_v = fg.normaler(kv_, kf_)
upp_ = np.exp(-((x_ - .024) / .010) ** 2 - ((z_ - MUN) / .010) ** 2) * ansikte_      # mungiporna lite uppåt och utåt
RH = np.array(f.R["huvud"])
flytt = np.stack([np.sign(P_[:, 0]) * .0016 * upp_, .0012 * upp_, .0042 * upp_], 1) @ RH.T
kropp = objekt("kropp", kv_ + kn_v * djup[:, None] + flytt, kf_, BRONS)
OG = np.eye(len(f.NAMN))[[ix["huvud"]]]
for i, (o, of) in enumerate(zip(f.OV, f.OF)):
    objekt(f"oga{i}", f.stall(o, np.repeat(OG, len(o), 0)), of, BRONS)


def rutnat(m, n, slut=False):
    return [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n if slut else n - 1)]


# ------------------------------------------------------------------ låga kängor med snörning
for q in "VH":
    sg = 1 if q == "V" else -1
    mask = (f.vikt("fot" + q) + f.vikt("vad" + q) > .5) & (V[:, 2] < .165)
    P0 = V + N * (.010 + .006 * steg(-V[:, 2], -.10, -.03))[:, None]
    P0[:, 2] = np.maximum(P0[:, 2], .004)
    o = objekt("kanga" + q, f.stall(P0, W), [x for x in F if mask[list(x)].all()], BRONS)
    bm_ = bmesh.new()
    bm_.from_mesh(o.data)
    bmesh.ops.holes_fill(bm_, edges=[e for e in bm_.edges if e.is_boundary], sides=0)
    bm_.to_mesh(o.data)
    bm_.free()
    mod(o, "SUBSURF", levels=1, render_levels=1)
    mod(o, "REMESH", mode="VOXEL", voxel_size=.005)
    mod(o, "SMOOTH", factor=.5, iterations=8)
    vs, fs_ = fg.farvat(o)
    kb = BVHTree.FromPolygons([tuple(p) for p in vs], fs_)
    fp = V[mask & (V[:, 2] < .05)]
    hal = np.array([(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    kant = [max(fp[:, :2], key=lambda p: p @ d) for d in hal]
    c = np.mean(kant, 0)
    kant = np.array([c + (k - c) + d * .012 for k, d in zip(kant, hal)])
    wf = np.zeros((1, len(f.NAMN)))
    wf[0, ix["fot" + q]] = 1
    v = [(x, y, z) for z in (-.014, .006, .011) for x, y in kant]
    objekt("sula" + q, f.stall(np.array(v), np.repeat(wf, len(v), 0)), rutnat(3, 40, True) + [tuple(range(40))[::-1], tuple(range(80, 120))], BRONS, False)
    hk = kant[kant[:, 1] > np.quantile(kant[:, 1], .62)]
    n_ = len(hk)
    hk = hk[np.argsort(np.arctan2(hk[:, 1] - hk[:, 1].mean(), hk[:, 0] - hk[:, 0].mean()))]
    v = [(x, y, z) for z in (-.034, -.012) for x, y in hk]
    objekt("klack" + q, f.stall(np.array(v), np.repeat(wf, len(v), 0)), rutnat(2, n_, True) + [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))], BRONS, False)
    # pälskant upptill och snörning på vristen
    a1 = f.led("fot" + q)
    ax = (f.led("vad" + q) - a1).normalized()
    fr = f.R["fot" + q] @ Vector((0, -1, 0))
    fr = (fr - ax * fr.dot(ax)).normalized()
    sd = ax.cross(fr)
    ring = []
    for i in range(40):
        w_ = 2 * math.pi * i / 40
        d = fr * math.cos(w_) + sd * math.sin(w_)
        t_ = kb.ray_cast(a1 + ax * .060 + d * .25, -d)[0]
        ring.append((t_ or a1 + ax * .060 + d * .05) + d * .002)
    o = slinga("skoskaft" + q, [ring + ring[:1]], lambda t, k: .0095 + .0012 * math.sin(t * 90), 10, BRONS)
    sn = []
    for i in range(4):
        for k in (-1, 1):
            P = []
            for j in range(7):
                u, s_ = (j / 6 * 2 - 1) * k, .012 * (i + (j / 6))
                c_ = a1 + ax * (.042 - s_) + fr * (.02 + s_ * .4)
                n_v = (fr + ax * (.35 + s_ * 12)).normalized()
                p_ = c_ + sd * u * .014
                t_ = kb.ray_cast(p_ + n_v * .2, -n_v)[0]
                if t_:
                    P.append(t_ + n_v * .0018)
            if len(P) > 3:
                sn.append(P)
    slinga("snoren" + q, sn, lambda t, k: .0022, 6, BRONS)

# ------------------------------------------------------------------ skärp, knappar, slag, fickor
MR, MT = f.R["pelvis"], f.T["pelvis"]
c = MR @ Vector((0, .0, MIDJA)) + MT
ring = []
for i in range(72):
    d = MR @ Vector((math.sin(2 * math.pi * i / 72), -math.cos(2 * math.pi * i / 72), 0))
    tr = [p for b in BV.values() for p in [b.ray_cast(c + d * .265, -d)[0]] if p]
    ring.append(max(((p - c).length for p in tr), default=.18))
ring = [sum(sorted(ring[(i + k) % 72] for k in range(-3, 4))[2:5]) / 3 for i in range(72)]
v = [tuple(c + (MR @ Vector((math.sin(a), -math.cos(a), 0))) * (ring[i] + ut) + MR @ Vector((0, 0, z))) for z, ut in ((-.022, -.006), (-.022, .007), (-.017, .010), (.017, .010), (.022, .007), (.022, -.006)) for i in range(72) for a in [2 * math.pi * i / 72]]
objekt("skarp", v, rutnat(6, 72, True), BRONS)
pc = c + (MR @ Vector((0, -1, 0))) * (ring[0] + .013)
sp = [pc + MR @ Vector((x, 0, z)) for x, z in ((-.024, -.028), (.024, -.028), (.024, .028), (-.024, .028), (-.024, -.028))]
slinga("spanne", [sp, [pc + MR @ Vector((0, -.003, -.028)), pc + MR @ Vector((0, -.003, .028))]], lambda t, k: .0042, 8, BRONS)


def fram(x, z, namn=None):
    """Punkt och normal på kappans framsida."""
    for n in ([namn] if namn else ("kappa", "skort")):
        p, no, _, _ = BV[n].ray_cast(Vector((x, -.9, z)), Vector((0, 1, 0)))
        if p:
            return p, no if no.y < 0 else -no
    return None, None


for namn, z0, z1 in (("kappa", MIDJA + .03, 1.335), ("skort", .415, MIDJA - .03)):      # framkanten: en ås där höger sida ligger över vänster
    P = [p + n * .001 for z in np.linspace(z0, z1, 60) for p, n in [fram(.030, z, namn)] if p]
    if len(P) > 4:
        P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
        slinga("kant" + namn, [P], lambda t, k: .0042, 8, BRONS)
for i, z in enumerate((1.300, 1.215, 1.130, .965, .860, .755, .650)):
    p, n = fram(.004, z)
    if p:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.0145, segments=20, ring_count=10, location=p + n * .002)
        k = bpy.context.object
        k.name, k.scale, k.rotation_euler = f"knapp{i}", (1, 1, .42), n.to_track_quat("Z", "Y").to_euler()
        k.data.materials.append(BRONS)
        k.data.shade_smooth()
for sg in (-1, 1):                                                          # ficklock på kjolen
    v = []
    for j in range(8):
        for i in range(16):
            p, n = fram(sg * (.085 + .105 * i / 15), .905 - .055 * j / 7 - .010 * i / 15, "skort")
            v.append(tuple(p + n * (.004 + .003 * (j > 0))) if p else (0, 0, .9))
    o = objekt(f"ficka{sg}", v, rutnat(8, 16), BRONS)
    mod(o, "SMOOTH", factor=.5, iterations=3)
    mod(o, "SOLIDIFY", thickness=.006, offset=0)

# ------------------------------------------------------------------ kragen: bred, rundad, ligger över axlarna
KN, KM = 120, 10
BR, BT = f.R["brost"], f.T["brost"]
XY, Z = np.zeros((KM, KN, 2)), np.zeros((KM, KN))
HC = Vector(((f.led("hals") + f.led("huvud")) / 2))
for i in range(KN):
    a = 2 * math.pi * (.040 + .920 * i / (KN - 1))
    for j in range(KM):
        t = j / (KM - 1)
        r = (.062 + (.078 - .034 * max(0, -math.cos(a))) * t) * (1 + .20 * abs(math.sin(a)) * t)
        p = BR @ Vector((math.sin(a) * r, .004 - math.cos(a) * r * .95, 1.42)) + BT
        n = BV["kappa"].ray_cast(p + Vector((0, 0, .15)), Vector((0, 0, -1)))[0]
        XY[j, i], Z[j, i] = p.xy, n.z if n else np.nan
hals_ = (BR @ Vector((0, .0, 1.432)) + BT).z
for j in range(KM):
    m_ = np.isnan(Z[j])
    Z[j, m_] = np.interp(np.flatnonzero(m_), np.flatnonzero(~m_), Z[j, ~m_]) if (~m_).any() else hals_ - .08 * j / KM
T2 = np.linspace(0, 1, KM)[:, None]
for _ in range(24):
    Zp = np.pad(Z, ((1, 1), (2, 2)), mode="edge")
    Z = np.maximum(Z, (Zp[:-2, 2:-2] + Zp[2:, 2:-2] + Zp[1:-1, 1:-3] + Zp[1:-1, 3:-1]) / 4) if _ < 3 else (Zp[:-2, 2:-2] + Zp[2:, 2:-2] + Zp[1:-1, 1:-3] + Zp[1:-1, 3:-1]) / 4
Z = Z + .009
Z = Z * steg(T2, 0, .45) + (hals_ + (Z[-1] - hals_) * T2 ** .9) * (1 - steg(T2, 0, .45))
o = objekt("krage", [(*XY[j, i], Z[j, i]) for j in range(KM) for i in range(KN)], rutnat(KM, KN), BRONS)
mod(o, "SMOOTH", factor=.4, iterations=3)
mod(o, "SOLIDIFY", thickness=.010, offset=1)
mod(o, "BEVEL", width=.003, segments=2)
# halsduk innanför kragen, knuten fram
hn = []
for i in range(60):
    a = 2 * math.pi * i / 60
    d = BR @ Vector((math.sin(a), -math.cos(a), 0))
    hn.append(BR @ Vector((0, -.006, 1.418)) + BT + d * (.066 + .004 * math.sin(3 * a)) + Vector((0, 0, .012 * math.cos(a) * -1)))
o = slinga("halsduk", [hn + hn[:1], [p + Vector((0, 0, .020)) - (p - HC).normalized() * .004 for p in hn + hn[:1]]], lambda t, k: .0150 + .0018 * math.sin(t * 60 + k), 12, BRONS)
# ärmslut: uppslag med kant
for q in "VH":
    p0, p1 = f.led("under" + q), f.led("under" + q, True)
    B_ = bas((p1 - p0).normalized(), (0, 0, 1))
    v = []
    for s_, r in ((-.004, .026), (.002, .036), (.004, .043), (-.004, .047), (-.040, .049), (-.062, .050), (-.066, .046), (-.066, .038)):
        for i in range(56):
            a = 2 * math.pi * i / 56
            v.append(tuple(p1 + B_ @ Vector((s_ - .006, math.cos(a) * r, math.sin(a) * r * 1.06))))
    objekt("uppslag" + q, v, rutnat(8, 56, True), BRONS)

# ------------------------------------------------------------------ huvudet: hår, knut, basker, glasögon
HR, HT = f.R["huvud"], f.T["huvud"]
hv = lambda p: HR @ Vector(p) + HT
grund = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(q) for q in F])
KNUT = Vector((0, .075, 1.545))
stra = []
for i in range(1700):                                                       # kammat bakåt mot knuten, alltid tätt mot skallen
    a, hj = rng.uniform(-math.pi, math.pi), rng.uniform(-.25, .95)
    d = Vector((math.sin(a) * math.sqrt(1 - hj * hj), -math.cos(a) * math.sqrt(1 - hj * hj), hj))
    p, n, _, _ = grund.ray_cast(Vector((0, -.045, 1.555)) + d * .5, -d)
    if not p:
        continue
    fr = -p.y
    grans = 1.590 if fr > .100 else 1.590 - (.100 - fr) * 1.15 if fr > .045 else 1.522 if fr > .005 else 1.488      # hårfäste, tinning, öra, nacke
    if p.z < grans:
        continue
    P, l = [p + n * .004], rng.uniform(.13, .24)
    for j in range(int(l / .009)):
        q = P[-1]
        rk = (KNUT - q)
        if rk.length < .024:
            break
        rk = rk.normalized() + Vector((0, 0, .25 * math.sin(j * .7 + a * 3) * .4))
        if j < 7 and -q.y > .0:                                             # vågen läggs ned över örat innan den går bakåt
            rk = Vector((math.copysign(.35, q.x), .55, -.62 + .10 * j))
        q = q + rk.normalized() * .009
        h_, no, _, _ = grund.find_nearest(q)
        if (q - h_).dot(no) < .009:
            q = h_ + no * (.0085 + .0035 * math.sin(a * 17 + j * .55))
        P.append(q)
    if len(P) > 3:
        stra.append([hv(q) for q in P])
stra = fg.lockar(stra, 70, rng, .55, .005)
slinga("har", stra, lambda t, k: (.0046 + .0016 * (k % 3)) * (1 - .35 * t ** 3), 6, BRONS, .62)
kn_ = []
for k in range(26):                                                         # knuten: lindad fläta av slingor
    a0, br = rng.uniform(0, 6.28), rng.uniform(-1, 1)
    r = .034 * math.sqrt(1 - .75 * br * br)
    kn_.append([hv(KNUT + Vector((math.cos(a0 + 4.2 * t) * r, .010 + br * .022 + .006 * math.sin(3 * t), math.sin(a0 + 4.2 * t) * r))) for t in np.linspace(0, 1, 22)])
slinga("harknut", kn_, lambda t, k: .0066 * (1 - .4 * abs(2 * t - 1) ** 3), 7, BRONS, .7)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.031, segments=20, ring_count=12, location=hv(KNUT + Vector((0, .008, 0))))
bpy.context.object.name = "knutkarna"
bpy.context.object.data.materials.append(BRONS)
# basker: mjuk, lite på sned, med ett litet skaft
HM = Matrix.Translation(HT) @ HR.to_4x4() @ Matrix.Translation((.006, -.030, 1.606)) @ Matrix.Rotation(math.radians(-17), 4, "X") @ Matrix.Rotation(math.radians(9), 4, "Y")
prof = [(.074, -.004), (.083, -.006), (.087, .002), (.087, .012), (.096, .017), (.116, .024), (.125, .036), (.121, .050), (.104, .062), (.075, .070), (.040, .074), (.010, .075), (.0045, .078), (.0040, .092), (.0005, .094)]
v = []
for j, (r, z) in enumerate(prof):
    for i in range(96):
        a = 2 * math.pi * i / 96
        b = float(steg(r, .088, .12))
        rr = r * (1 + b * (.035 * math.sin(2 * a + .6) + .018 * math.sin(5 * a + 1) + .009 * math.sin(11 * a)))
        v.append(tuple(HM @ Vector((math.cos(a) * rr, math.sin(a) * rr * 1.14 + .008 * b, z - .014 * b * max(0, math.cos(a)) + .004 * b * math.sin(3 * a + j)))))
o = objekt("basker", v, rutnat(len(prof), 96, True), BRONS)
mod(o, "SUBSURF", levels=1, render_levels=1)
# glasögon
OGA = [np.mean(o, 0) for o in f.OV]
OGA = sorted(([o[o[:, 0] < 0].mean(0), o[o[:, 0] > 0].mean(0)] if len(f.OV) == 1 else OGA) if (o := f.OV[0]) is not None else OGA, key=lambda p: p[0])
gl, YF = [], min(o[:, 1].min() for o in f.OV) - .011
for p in OGA:
    x = math.copysign(abs(p[0]) + .002, p[0])
    gl.append([hv((x + math.cos(a) * .0225, YF + .006 * abs(math.cos(a)) * (math.cos(a) * x > 0), p[2] - .004 + math.sin(a) * .0205)) for a in np.linspace(0, 2 * math.pi, 33)])
zg = OGA[0][2]
xi, xy_ = abs(OGA[1][0]) + .002 - .0225, abs(OGA[1][0]) + .002 + .0225
gl.append([hv((xi * math.cos(a), YF - .002 - .002 * math.sin(a), zg + .001 + .005 * math.sin(a))) for a in np.linspace(math.pi, 0, 10)])
for sg in (-1, 1):
    gl.append([hv((sg * x, y, z)) for x, y, z in ((xy_, YF + .006, zg + .002), (.074, YF + .022, zg + .003), (.079, -.055, zg + .001), (.080, -.035, zg - .006))])
slinga("glasogon", gl, lambda t, k: .0019, 8, BRONS)
print("ogon", [tuple(np.round(p, 3)) for p in OGA])

# ------------------------------------------------------------------ äpplet
v = []
for j in range(25):
    u = math.pi * j / 24
    r = .038 * math.sin(u) ** .85 * (1 + .05 * math.cos(u))
    z = .034 * math.cos(u) - .012 * math.exp(-(r / .010) ** 2) * (1 if math.cos(u) > 0 else -.7)
    for i in range(32):
        a = 2 * math.pi * i / 32
        v.append(tuple(APPLE + Vector((math.cos(a) * r, math.sin(a) * r, z + .002 * math.cos(5 * a) * (j > 18)))))
objekt("apple", v, rutnat(25, 32, True), BRONS)
slinga("skaft", [[APPLE + Vector((0, 0, .020)), APPLE + Vector((.002, 0, .034)), APPLE + Vector((.006, -.002, .048))]], lambda t, k: .0018, 6, BRONS)

# ------------------------------------------------------------------ tygkassen: tung nedtill, bukar ut av varorna
KC = HANDTAG + Vector((-.006, .0, 0))
ZT, ZB, NK = KC.z - .185, KC.z - .505, 88
v = []
rader = [(0, 1.), (.004, 1.012), (.030, 1.0), (.034, .985), (.12, .97), (.24, 1.0), (.40, 1.05), (.58, 1.09), (.76, 1.10), (.90, 1.04), (.97, .93), (1., .78)]
for j, (t, s_) in enumerate(rader):
    for i in range(NK):
        a = 2 * math.pi * i / NK
        ca, sa = math.cos(a), math.sin(a)
        e = 2 / 3.4
        y, x = math.copysign(abs(ca) ** e, ca) * .172, math.copysign(abs(sa) ** e, sa) * (.056 + .030 * steg(t, .0, .55))
        bk = noise.noise(Vector((y * 11, x * 11 + 3, t * 3.2)))
        vk = .0055 * math.sin(y * 46 + 5 * bk) * (1 - t) ** .7 + .012 * bk * steg(t, .15, .5)
        k_ = s_ + vk / .1
        z = ZT + (ZB - ZT) * t - .012 * math.cos(math.pi * min(1, abs(y) / .172)) * (1 - t) * .8
        v.append((KC.x + x * k_, KC.y + y * k_, z))
o = objekt("kasse", v, rutnat(len(rader), NK, True) + [tuple(range((len(rader) - 1) * NK, len(rader) * NK))], BRONS)
mod(o, "SUBSURF", levels=1, render_levels=2)
mod(o, "SOLIDIFY", thickness=.005, offset=-1)
hb = []
for sx in (-1, 1):                                                          # två handtag från kassens kant upp i handen
    P = [(KC.x + sx * .058, KC.y + y, ZT + z) for y, z in ((-.082, -.035), (-.081, .0), (-.070, .06))] + [(HANDTAG.x + sx * .010, HANDTAG.y + y, HANDTAG.z + z) for y, z in ((-.056, -.040), (-.040, -.006), (.0, .002), (.040, -.006), (.056, -.040))] + [(KC.x + sx * .058, KC.y + y, ZT + z) for y, z in ((.070, .06), (.081, .0), (.082, -.035))]
    hb.append(fg.kurva(P, 6))
slinga("handtag", hb, lambda t, k: .0115, 10, BRONS, .36)
# varorna: purjolök, limpa, äpplen, ett paket
var = []
for k, (y, x, lut) in enumerate(((-.112, -.016, -.03), (-.078, .016, .02), (-.118, .020, -.05))):
    b0, d = Vector((KC.x + x, KC.y + y, ZT - .12)), Vector((x * .25, lut, 1)).normalized()
    slinga(f"purjo{k}", [[b0 + d * l for l in np.linspace(0, .185, 8)]], lambda t, n: .0165 + .003 * t, 14, BRONS)
    for m in range(9):
        a = 2.4 * m
        ut_ = Vector((math.cos(a), math.sin(a), 0))
        q, rk, P = b0 + d * (.165 + .004 * m) + ut_ * .008, (d + ut_ * .10).normalized(), []
        for j in range(12):
            P.append(q.copy())
            rk = (rk + ut_ * .055 - Vector((0, 0, .020 * j * (.6 + .5 * rng.random())))).normalized()
            q = q + rk * .0125
        var.append(P)
slinga("purjoblad", var, lambda t, k: .0135 * (1 - .80 * t ** 1.8), 8, BRONS, .20)
lb = Vector((KC.x - .004, KC.y + .070, ZT - .10))
ld = Vector((.05, .20, 1)).normalized()
slinga("limpa", [[lb + ld * l for l in np.linspace(0, .235, 26)]], lambda t, k: .041 * max(.05, 1 - max(0, (t - .80) / .20) ** 2.4) ** .5 + .0022 * math.sin(t * 34), 24, BRONS, .84)
for k, (y, x, z) in enumerate(((-.030, -.018, .002), (.005, .022, -.004), (-.045, .030, -.012), (.018, -.030, -.012))):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.036, segments=24, ring_count=14, location=(KC.x + x, KC.y + y, ZT + z))
    o = bpy.context.object
    o.name, o.scale = f"frukt{k}", (1, 1, .92)
    o.data.materials.append(BRONS)
    o.data.shade_smooth()

# ------------------------------------------------------------------ sockeln: låg häll, så att hon står bland folk
LAG = {n + q: min(x.co.z for x in bpy.data.objects[n + q].data.vertices) for n in ("sula", "klack") for q in "VH"}
print("mot plattan", {k: round(x, 4) for k, x in LAG.items()}, "topp", round(max(p[2] for p in v), 3))
Z0 = max(LAG.values()) - .001
CX, CY = -.06, -.06
HJ = .22                                                                    # hällens höjd över marken
o = objekt("hall", [(CX + x * b, CY + y * b, z) for z, b in ((Z0 - HJ - .40, .47), (Z0, .44)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], GRANIT, False)
mod(o, "BEVEL", width=.016, segments=3)
for n_, w_ in (("rinn", [0.] * 4 + [1.] * 4), ("hojd", [-.40] * 4 + [HJ] * 4)):
    o.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", w_)
yf = CY - .4475
o = objekt("skylt", [(CX + x * .21, y, Z0 - .105 + z * .052) for y in (yf + .012, yf - .010) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], BRONS, False)
mod(o, "BEVEL", width=.004, segments=2)
for txt, z, st_ in (("LÖRDAG PÅ TORGET", -.010, .036),):
    bpy.ops.object.text_add(location=(CX, yf - .010, Z0 - .105 + z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.body, o.data.size, o.data.align_x, o.data.extrude, o.data.bevel_depth, o.data.resolution_u = txt, st_, "CENTER", .003, .0006, 4
    bpy.ops.object.convert(target="MESH")
    o.name = "text"
    o.data.materials.clear()
    o.data.materials.append(BRONS)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
mark = bild.material("mark", (.20, .20, .19), 0, .9)
objekt("mark", [(-30, -30, Z0 - HJ), (30, -30, Z0 - HJ), (30, 30, Z0 - HJ), (-30, 30, Z0 - HJ)], [(0, 1, 2, 3)], mark, False)
fm = Vector((-.04, -.05, .72))
hc = hv((0, -.06, 1.56))
VYER = {"hel": ((-1.4, -4.9, 1.25), fm, 68), "snett": ((2.8, -3.9, 1.3), fm, 68), "hoger": ((-3.9, -2.6, 1.2), fm, 68), "bak": ((1.4, 4.7, 1.4), fm, 68),
        "ansikte": (hc + Vector((.35, -1.5, -.05)), hc, 75), "profil": (hc + Vector((1.4, -.5, .05)), hc, 75), "kropp": ((-.4, -3.2, 1.2), (-.02, -.1, 1.05), 75), "kasse": ((-1.5, -1.9, .95), KC + Vector((0, 0, -.22)), 75),
        "apple": (APPLE + Vector((-.25, -1.1, .25)), APPLE, 75), "handH": (HANDTAG + Vector((-.9, -.7, .15)), HANDTAG, 75), "fot": ((-.7, -2.3, .55), (0, -.1, .15), 75)}
for b in BILDER:
    if b:
        bild.ta(f"{UT}{b}.png", *(tuple(x) if not isinstance(x, (int, float)) else x for x in VYER[b]))
print("KLAR", round(time.time() - t0), "s")
