r"""Grundläggaren: eget verk, en påhittad 1600-talsman som märkte ut staden. Mätstång i vänster hand, hoprullad stadsplan i höger, hatt med fjäder, spetskrage, kyller, pösbyxor, kragstövlar och kappa.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\grundare.py -- <hbm.blend> <ut.blend> <bildprefix> [bilder]
Fram är -Y. PROV = bildkvalitet, TYGKLAR=1 använder förra tygerna."""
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
bild.scen((900, 1300), int(os.environ.get("PROV", 48)), .8)
S = bpy.context.scene
rng = random.Random(11)


def form(f):
    """Lite bredare om livet än grundkroppen."""
    V = f.V
    arm = (abs(V[:, 0]) > .20 + .10 * steg(1.36 - V[:, 2], 0, .5)) & (V[:, 2] > .60)
    bal = steg(V[:, 2], .86, 1.02) * (1 - steg(V[:, 2], 1.22, 1.38)) * ~arm
    V[:, 0] *= 1 + .05 * bal
    V[:, 1] -= .022 * bal * (V[:, 1] < 0)
    E = np.array([(q[i], q[(i + 1) % len(q)]) for q in f.F for i in range(len(q))])     # muskler syns inte genom en tjock rock: bål och armar slätas
    n = np.bincount(E.ravel(), minlength=len(V))[:, None]
    m = (steg(V[:, 2], .98, 1.06) * (1 - steg(V[:, 2], 1.36, 1.43)) * (1 - steg(abs(V[:, 0]), .40, .48)))[:, None]
    for _ in range(45):
        S_ = np.zeros_like(V)
        np.add.at(S_, E[:, 0], V[E[:, 1]])
        np.add.at(S_, E[:, 1], V[E[:, 0]])
        V += (S_ / np.maximum(n, 1) - V) * .5 * m
    hand = steg(-V[:, 2], -.885, -.850) * (abs(V[:, 0]) > .28)              # grövre händer
    V += fg.normaler(V, f.F) * (.0030 * hand + .0030 * steg(-V[:, 2], -.815, -.795) * (hand > 0))[:, None]


f = Figur(IN, "male", form)
V, W, F = f.V, f.W, f.F
ix = {n: i for i, n in enumerate(f.NAMN)}
N = fg.normaler(V, F)
# ------------------------------------------------------------------ ställningen: tyngden på höger ben, vänster ben fram
G = {"V": {"a": (48, 70, 40, 2), "b": (54, 72, 42, 0), "c": (58, 74, 42, 0), "d": (62, 74, 42, -2), "t": (22, 34, 18)},
     "H": {"a": (44, 62, 36, 2), "b": (48, 64, 38, 0), "c": (52, 66, 38, 0), "d": (56, 68, 38, -2), "t": (20, 30, 16)}}
R = {"pelvis": (.085, .0, 1), "rygg": (-.03, -.02, 1), "brost": (-.085, .025, 1), "hals": (-.01, -.16, 1), "larV": (.17, -.30, -1), "vadV": (.10, .10, -1), "larH": (-.06, .03, -1), "vadH": (-.04, .07, -1), "nyckelV": (.95, -.10, .06), "nyckelH": (-.95, -.16, -.02)}
f.pose(dict(R), G)
R["huvud"] = f.R["brost"] @ Matrix.Rotation(math.radians(24), 3, "Z") @ Matrix.Rotation(math.radians(5), 3, "X")
STANG = Vector((.44, -.27, 0))                                              # mätstången står på marken
RULLE = Vector((-.24, -.37, 1.075))
RR = Vector((.62, -.34, .72)).normalized()                                  # rullens riktning
f.pose(dict(R), G)
h, R["handV"] = f.grepp_vid("handV", (-.10, -.98, -.10), (0, -.05, 1), (.389, -.150, .8115), STANG + Vector((0, 0, 1.17)))
R["overV"], R["underV"] = f.na("overV", "underV", h, (.55, .45, -.75))
h, R["handH"] = f.grepp_vid("handH", (.62, -.70, -.30), RR, (.389, -.150, .8115), RULLE)
R["overH"], R["underH"] = f.na("overH", "underH", h, (-.55, .55, -.6))
FOTMAL = {"V": (.180, -.145), "H": (-.080, .030)}                           # höger ben bär: höften skjuter ut och upp, axlarna lutar åt andra hållet
f.pose(R, G)
for q in "VH":
    ank = Vector(f.B["fot" + q][0])
    R["lar" + q], R["vad" + q] = f.na("lar" + q, "vad" + q, (*FOTMAL[q], ank.z + .013), (.25 if q == "V" else -.18, -1, 0))
    R["fot" + q] = Matrix.Rotation(math.radians(16 if q == "V" else -14), 3, "Z") @ Matrix.Rotation(math.radians(9.5), 3, "X")   # klacken lyfter hälen
f.pose(R, G)
for q, c_, ax_, r_ in (("V", STANG, Vector((0, 0, 1)), .0165), ("H", RULLE, RR, .026)):      # fingrarna sluter om stången och rullen
    for g_ in "abcdt":
        led_ = [n for n in f.NAMN if n[0] == g_ and n[1].isdigit() and n[2] == q]
        kn, sp_ = f.led(led_[0]) - c_, f.led(led_[-1], True) - c_
        l_ = ax_.dot(kn) if g_ != "t" else ax_.dot(sp_)
        d_ = (sp_ - ax_ * ax_.dot(sp_)).normalized()
        f.tryck(g_ + q, c_ + ax_ * l_ + d_ * (r_ + .0085), **({} if g_ == "t" else {"grans": ((-12, 85), (6, 95), (4, 62), (-4, 4))}))
KV = f.stall(V, W)
fot = {q: KV[f.vikt("fot" + q) > .5] for q in "VH"}
print("fötter", {q: p.min(0).round(3).tolist() for q, p in fot.items()}, "topp", KV[:, 2].max().round(3))

# ------------------------------------------------------------------ material
import lom_spel as LS
LS.PRE = "grund"                                                        # samma brons och granit som Lommannen och Näcken


def lommat(namn, brons):
    m, N_, kan, _, hojd = LS.kanaler(brons)
    m.name = namn
    b, ut, bu = N_.n.new("ShaderNodeBsdfPrincipled"), N_.n.new("ShaderNodeOutputMaterial"), N_.n.new("ShaderNodeBump")
    bu.inputs["Distance"].default_value = 1
    for x, y in ((kan["farg"], b.inputs["Base Color"]), (kan["stravt"], b.inputs["Roughness"]), (kan["metall"], b.inputs["Metallic"]), (hojd, bu.inputs["Height"]), (bu.outputs[0], b.inputs["Normal"]), (b.outputs[0], ut.inputs[0])):
        N_.l.new(x, y)
    return m


BRONS, GRANIT = lommat("brons", True), lommat("granit", False)


# ------------------------------------------------------------------ kläderna
def under_axeln(n, rot="nyckel"):
    while n:
        if n.startswith(rot):
            return True
        n = f.FAR[n]
    return False


ARM = W[:, [i for n, i in ix.items() if under_axeln(n)]].sum(1)
BEN = f.vikt("lar", "vad", "fot")
UTANARM = BVHTree.FromPolygons([tuple(p) for p in V], [q for q in F if ARM[list(q)].max() < .3])
HELA = fg.KDTree(len(V))
for i, p in enumerate(V):
    HELA.insert(p, i)
HELA.balance()
bredd = np.clip((V[:, 2] - .45) / .10, 0, 1) * np.clip((1.02 - V[:, 2]) / .06, 0, 1) * (ARM < .3)


def ringar(z0, z1, n, vidga, ut, a0=0., a1=2 * math.pi, N_=72, ben=.75):
    """Vävda ringar runt kroppen från z0 ned till z1."""
    def extra(*_):
        hel = a1 - a0 > 6.28
        v, w = [], []
        r = np.zeros(N_)
        for k in range(n + 1):
            z = z0 + (z1 - z0) * k / n
            for i in range(N_):
                a = a0 + (a1 - a0) * i / (N_ if hel else N_ - 1)
                d = Vector((math.sin(a), -math.cos(a), 0))
                c = Vector((0, .01, z))
                p = UTANARM.ray_cast(c + d * .6, -d)[0]
                r[i] = max((p - c).length + ut if p and z > .74 else 0, r[i] + (vidga if k else 0))
                q = c + d * r[i]
                v.append(tuple(q))
                pw = np.zeros(len(f.NAMN))
                h_, t = float(np.clip(.5 + q.x / .16, 0, 1)), ben * float(np.clip((.92 - z) / .22, 0, 1))
                pw[ix["pelvis"]], pw[ix["larV"]], pw[ix["larH"]] = 1 - t, t * h_, t * (1 - h_)
                w.append(pw)
        fs = [(k * N_ + i, k * N_ + (i + 1) % N_, (k + 1) * N_ + (i + 1) % N_, (k + 1) * N_ + i) for k in range(n) for i in range(N_ if hel else N_ - 1)]
        return np.array(v), np.array(w), fs
    return extra


def kappa(*_):
    """Kappan: en halvcirkel över ryggen, från kragen ned till knävecket."""
    n, N_ = 34, 64
    v, w = [], []
    for k in range(n + 1):
        s = k / n
        for i in range(N_):
            a = math.radians(-104 + 208 * i / (N_ - 1))
            r = .078 + .150 * min(1, s / .16) + .17 * max(0, s - .16)
            z = 1.452 - .070 * min(1, s / .16) ** 1.5 - .86 * max(0, s - .16)
            veck = .016 * math.sin(a * 11) * steg(s, .12, .5)
            v.append((math.sin(a) * (r + veck) * 1.06, .012 + math.cos(a) * (r + veck), z))
            pw = np.zeros(len(f.NAMN))
            pw[ix["brost"]] = 1
            w.append(pw)
    return np.array(v), np.array(w), [(k * N_ + i, k * N_ + i + 1, (k + 1) * N_ + i + 1, (k + 1) * N_ + i) for k in range(n) for i in range(N_ - 1)]


ingen = np.zeros(len(V), bool)
ingen[[i for q in F[:2] for i in q]] = True                                  # tyg() vill ha några ytor att börja med; extra byter ut dem
PLAGG = {
    "byxor": dict(valj=(V[:, 2] > .425) & (V[:, 2] < 1.0) & (ARM < .3), ut=.014, krymp=-.20, styv=2.2, massa=.25, bilder=66, pinna=lambda p, w: 1. if p[2] > .955 or p[2] < .455 else 0.),
    "rock": dict(valj=((V[:, 2] > .94) & (V[:, 2] < 1.445) & (ARM < .5)) | ((ARM >= .3) & (V[:, 2] > .905) & (f.vikt("hand") < .5)), ut=.020, krymp=-.03, styv=2.0, massa=.3, bilder=66,
                 pinna=lambda p, w: 1. if (abs(p[0]) < .24 and (p[2] < 1.035 or p[2] > 1.40)) or (abs(p[0]) > .27 and p[2] < .945) else .04),
    "skort": dict(valj=ingen, ut=0, krymp=-.02, styv=1.6, massa=.3, bilder=76, kropp=V + N * (.040 * bredd)[:, None], extra=ringar(1.030, .735, 18, .0080, .026), pinna=lambda p, w: 1. if p[2] > 1.0 else 0.),
    "kappa": dict(valj=ingen, ut=0, krymp=-.02, styv=1.2, massa=.35, bilder=100, kropp=V + N * (.034 * np.clip((V[:, 2] - .45) / .1, 0, 1) * (V[:, 2] < 1.43))[:, None], extra=kappa, pinna=lambda p, w: 1. if p[2] > 1.425 else 0.),
}
TY = {}
for namn, k in PLAGG.items():
    FIL = f"{BLEND[:-6]}_{namn}.npz"
    if os.path.exists(FIL) and namn not in os.environ.get("NYTT", "").split(","):
        z_ = np.load(FIL)
        TY[namn] = z_["v"], [tuple(q) for q in z_["f"].tolist()]
        continue
    TY[namn] = fg.tyg(f, k["valj"], namn, k["ut"], k["pinna"], k["krymp"], k["styv"], k["massa"], k.get("kropp"), k["bilder"], extra=k.get("extra"))
    np.savez(FIL, v=TY[namn][0], f=np.array([(*q, -1)[:4] for q in TY[namn][1]]))
    print("plagg", namn, len(TY[namn][0]), round(time.time() - t0), "s")
for namn, (v, q) in TY.items():
    o = objekt(namn, v, q, BRONS)
    mod(o, "SMOOTH", factor=.4, iterations=2)
    mod(o, "SOLIDIFY", thickness=.007 if namn != "kappa" else .009, offset=1)

# ------------------------------------------------------------------ kroppen: bara händer, hals och huvud syns
syns = (f.vikt("hand") + W[:, [i for n, i in ix.items() if n[0] in "tabcd" and n[1:2].isdigit()]].sum(1) > .15) | (V[:, 2] > 1.405) & (ARM < .4)
kropp = objekt("kropp", KV, [q for q in F if syns[list(q)].any()], BRONS)
mod(kropp, "SUBSURF", levels=1, render_levels=2)
OG = np.eye(len(f.NAMN))[[ix["huvud"]]]
for i, (o, of) in enumerate(zip(f.OV, f.OF)):
    objekt(f"oga{i}", f.stall(o, np.repeat(OG, len(o), 0)), of, BRONS)


def ror(P, w=None):
    """Punkter i grundställningen till ställningen, med vikter från närmaste hud."""
    P = np.array([tuple(p) for p in P], float)
    if w is None:
        w = []
        for p in P:
            n = HELA.find_n(p, 6)
            k = np.array([1 / (d + 1e-4) ** 2 for _, _, d in n])
            w.append((W[[i for _, i, _ in n]] * k[:, None]).sum(0) / k.sum())
    return f.stall(P, np.array(w))


def rutnat(m, n, slut=False):
    return [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n if slut else n - 1)]


# ------------------------------------------------------------------ stövlar
for q in "VH":
    sg = 1 if q == "V" else -1
    mask = (f.vikt("fot" + q) + f.vikt("vad" + q) > .5) & (V[:, 2] < .44)
    P0 = V + N * (.014 + .010 * steg(-V[:, 2], -.10, -.03))[:, None]
    P0[:, 2] = np.maximum(P0[:, 2], .004)
    o = objekt("stovel" + q, f.stall(P0, W), [x for x in F if mask[list(x)].all()], BRONS)
    import bmesh
    bm_ = bmesh.new()
    bm_.from_mesh(o.data)
    bmesh.ops.holes_fill(bm_, edges=[e for e in bm_.edges if e.is_boundary], sides=0)
    bm_.to_mesh(o.data)
    bm_.free()
    mod(o, "SUBSURF", levels=1, render_levels=1)
    mod(o, "REMESH", mode="VOXEL", voxel_size=.006)
    mod(o, "SMOOTH", factor=.5, iterations=9)
    vs, fs_ = fg.farvat(o)                                                  # läderveck: djupa runt vristen, glesare rynkor upp mot kragen
    bpy.data.objects.remove(o)
    a0, a1 = f.led("vad" + q, True), f.led("vad" + q)
    ax = (a1 - a0).normalized()
    fr = (f.R["fot" + q] @ Vector((0, -1, 0)))
    fr = (fr - ax * fr.dot(ax)).normalized()
    sd = ax.cross(fr)
    r_ = vs - np.array(a0)
    s_, az = r_ @ np.array(ax), np.arctan2(r_ @ np.array(sd), r_ @ np.array(fr))
    br = np.array([noise.noise(Vector((p * 9).tolist())) for p in vs])
    fas = s_ / .052 * 2 * math.pi + 2.2 * np.sin(az + sg) + 5.5 * br
    amp = .0052 * steg(s_, -.035, .0) * (1 - steg(s_, .06, .15)) * (.65 + .35 * np.cos(az)) + .0011 * steg(s_, .08, .16)
    vs = vs + fg.normaler(vs, fs_) * (amp * (np.abs(np.sin(fas / 2)) ** .7 * 1.6 - .9) + .003 * br * steg(s_, .05, .15))[:, None]
    o = objekt("stovel" + q, vs, fs_, BRONS)
    mod(o, "SMOOTH", factor=.4, iterations=2)
    stb = BVHTree.FromPolygons([tuple(p) for p in vs], fs_)
    # sporrläder: rem runt vristen och en fjärilsformad läderlapp på vristens framsida
    cr = a0 + ax * .012 + fr * .012
    nv = (ax + fr * .55).normalized()
    e1 = (fr - nv * fr.dot(nv)).normalized()
    e2 = nv.cross(e1)
    def yta_(c_, d_, ut_):
        t_ = stb.ray_cast(c_ + d_ * .3, -d_)[0]
        return (t_ if t_ else c_ + d_ * .05) + d_ * ut_
    rem = []
    for b_, u_ in ((-.010, -.004), (-.010, .004), (.010, .004), (.010, -.004)):
        rem += [tuple(yta_(cr + nv * b_, e1 * math.cos(w_) + e2 * math.sin(w_), u_)) for w_ in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    objekt("sporrem" + q, rem, rutnat(4, 48, True), BRONS)
    lp = []
    for i in range(9):
        for j in range(15):
            u_, w_ = i / 8 * 2 - 1, j / 14 * 2 - 1
            halv = .030 + .013 * abs(w_) ** 1.3                              # smalast på mitten, breda flikar
            lp.append(tuple(yta_(cr + nv * u_ * halv, e1 * math.cos(w_ * .92) + e2 * math.sin(w_ * .92), .0075)))
    o = objekt("sporrlader" + q, lp, rutnat(9, 15), BRONS)
    mod(o, "SMOOTH", factor=.5, iterations=3)
    mod(o, "SOLIDIFY", thickness=.004, offset=0)
    T = f.R["fot" + q].to_4x4()
    fp = V[mask & (V[:, 2] < .05)]
    # sula och klack
    hal = np.array([(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    kant = [max(fp[:, :2], key=lambda p: p @ d) for d in hal]
    c = np.mean(kant, 0)
    kant = np.array([c + (k - c) * 1.0 + d * .017 for k, d in zip(kant, hal)])
    wf = np.zeros((1, len(f.NAMN)))
    wf[0, ix["fot" + q]] = 1
    v = [(x, y, z) for z in (-.016, .006, .012) for x, y in kant]
    objekt("sula" + q, f.stall(np.array(v), np.repeat(wf, len(v), 0)), rutnat(3, 40, True) + [tuple(range(40))[::-1], tuple(range(80, 120))], BRONS, False)
    hk = kant[kant[:, 1] > np.quantile(kant[:, 1], .62)]
    n_ = len(hk)
    hk = hk[np.argsort(np.arctan2(hk[:, 1] - hk[:, 1].mean(), hk[:, 0] - hk[:, 0].mean()))]
    v = [(x, y, z) for z in (-.052, -.014) for x, y in hk]
    objekt("klack" + q, f.stall(np.array(v), np.repeat(wf, len(v), 0)), rutnat(2, n_, True) + [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))], BRONS, False)
    # den nedvikta kragen under knät
    c0 = Vector(f.mitt(.42, *sorted((sg * .02, sg * .3))))
    prof = [(.36, .066), (.40, .074), (.435, .088), (.450, .104), (.446, .118), (.425, .122), (.395, .118), (.365, .112), (.352, .108), (.352, .100), (.38, .100)]
    v = []
    for z, r in prof:
        for i in range(48):
            a = 2 * math.pi * i / 48
            k = r * (1 + (.05 * math.sin(3 * a + 1) + .035 * math.sin(7 * a + sg)) * steg(r, .08, .11))
            v.append((c0.x + math.cos(a) * k, c0.y + .004 + math.sin(a) * k * 1.04, z + .008 * math.sin(2 * a + 1 + sg) * steg(r, .09, .11)))
    wv = np.zeros((1, len(f.NAMN)))
    wv[0, ix["vad" + q]] = 1
    o = objekt("stovelkrage" + q, f.stall(np.array(v), np.repeat(wv, len(v), 0)), rutnat(len(prof), 48, True), BRONS)
    mod(o, "SUBSURF", levels=1, render_levels=1)

# ------------------------------------------------------------------ skärp och spetskrage
MR, MT = f.R["pelvis"], f.T["pelvis"]
rockb = BVHTree.FromPolygons([tuple(p) for p in TY["rock"][0]], [q for q in TY["rock"][1]])
skortb = BVHTree.FromPolygons([tuple(p) for p in TY["skort"][0]], [q for q in TY["skort"][1]])
ring = []
c = MR @ Vector((0, .0, 1.028)) + MT
for i in range(72):
    d = MR @ Vector((math.sin(2 * math.pi * i / 72), -math.cos(2 * math.pi * i / 72), 0))
    tr = [p for b in (rockb, skortb) for p in [b.ray_cast(c + d * .245, -d)[0]] if p]
    ring.append(max(((p - c).length for p in tr), default=.16))
ring = [sum(sorted(ring[(i + k) % 72] for k in range(-3, 4))[2:5]) / 3 for i in range(72)]
v = [tuple(c + (MR @ Vector((math.sin(a), -math.cos(a), 0))) * (ring[i] + ut) + MR @ Vector((0, 0, z))) for z, ut in ((-.030, -.004), (-.030, .013), (-.024, .017), (.024, .017), (.030, .013), (.030, -.004)) for i in range(72) for a in [2 * math.pi * i / 72]]
objekt("skarp", v, rutnat(6, 72, True), BRONS)
pc = c + (MR @ Vector((0, -1, 0))) * (ring[0] + .020)
sp = [pc + MR @ Vector((x, 0, z)) for x, z in ((-.034, -.036), (.034, -.036), (.034, .036), (-.034, .036), (-.034, -.036))]
slinga("spanne", [sp, [pc + MR @ Vector((0, -.004, -.036)), pc + MR @ Vector((0, -.004, .036))]], lambda t, k: .0055, 8, BRONS)
KN, KM = 132, 10
BR, BT = f.R["brost"], f.T["brost"]
kappb = BVHTree.FromPolygons([tuple(p) for p in TY["kappa"][0]], [q for q in TY["kappa"][1]])
XY, Z = np.zeros((KM, KN, 2)), np.zeros((KM, KN))
for i in range(KN):                                                         # från halsen ut över axlarna, öppen fram, uddkant
    a = 2 * math.pi * (.022 + .956 * i / (KN - 1))
    for j in range(KM):
        t = j / (KM - 1)
        r = (.062 + .112 * t) * (1 + .30 * abs(math.sin(a)) * t)
        p = BR @ Vector((math.sin(a) * r, -.010 - math.cos(a) * r * .92, 1.47)) + BT
        n = [q.z for b in (rockb, kappb) for q in [b.ray_cast(p + Vector((0, 0, .12)), Vector((0, 0, -1)))[0]] if q and q.z < p.z + .04]
        XY[j, i], Z[j, i] = p.xy, max(n, default=np.nan)
hals_ = (BR @ Vector((0, -.01, 1.472)) + BT).z
for j in range(KM):                                                         # luckor fylls, sedan en stel slät yta som ligger ovanpå alla veck
    m_ = np.isnan(Z[j])
    Z[j, m_] = np.interp(np.flatnonzero(m_), np.flatnonzero(~m_), Z[j, ~m_]) if (~m_).any() else hals_ - .10 * j / KM
T2 = np.linspace(0, 1, KM)[:, None]
for _ in range(30):
    Zp = np.pad(Z, ((1, 1), (2, 2)), mode="edge")
    Z = np.maximum(Z, (Zp[:-2, 2:-2] + Zp[2:, 2:-2] + Zp[1:-1, :-4] + Zp[1:-1, 4:] + Zp[1:-1, 1:-3] + Zp[1:-1, 3:-1]) / 6) if _ < 12 else (Zp[:-2, 2:-2] + Zp[2:, 2:-2] + Zp[1:-1, 1:-3] + Zp[1:-1, 3:-1]) / 4
Z = Z + .016
Z = Z * steg(T2, 0, .35) + (hals_ + (Z[-1] - hals_) * T2 ** .8) * (1 - steg(T2, 0, .35))
kr = []
for j in range(KM):
    for i in range(KN):
        a = 2 * math.pi * (.022 + .956 * i / (KN - 1))
        udd = .011 * abs(math.sin(a * 11)) if j == KM - 1 else 0
        c_ = np.array((BR @ Vector((0, -.01, 1.47)) + BT).xy)
        d_ = (XY[j, i] - c_) / (np.linalg.norm(XY[j, i] - c_) + 1e-9)
        kr.append((*(XY[j, i] + d_ * udd), Z[j, i] - udd * .5 + .003 * math.sin(a * 22) * T2[j, 0]))
o = objekt("krage", kr, rutnat(KM, KN), BRONS)
mod(o, "SMOOTH", factor=.35, iterations=2)
mod(o, "SOLIDIFY", thickness=.006, offset=1)
w = np.zeros((1, len(f.NAMN)))
w[0, ix["brost"]] = 1
# uppvikta manschetter med uddkant
for q in "VH":
    p0, p1 = f.led("under" + q), f.led("under" + q, True)
    d = (p1 - p0).normalized()
    B_ = bas(d, (0, 0, 1))
    v = []
    for s_, r in ((-.004, .034), (.000, .040), (-.020, .047), (-.050, .055), (-.078, .062)):
        for i in range(72):
            a = 2 * math.pi * i / 72
            v.append(tuple(p1 + B_ @ Vector((s_ - (.008 * abs(math.sin(a * 6)) if r > .06 else 0) - .006, math.cos(a) * r, math.sin(a) * r * 1.08))))
    o = objekt("manschett" + q, v, rutnat(5, 72, True), BRONS)
    mod(o, "SOLIDIFY", thickness=.0045, offset=1)
    v = []                                                                  # skjortans manschett innanför: fyller ut mot handleden
    for s_, r, vk in ((-.012, .020, 0), (.006, .031, 0), (.014, .037, .0015), (.012, .043, .003), (-.002, .046, .003), (-.030, .048, .002), (-.055, .046, 0)):
        for i in range(72):
            a = 2 * math.pi * i / 72
            k_ = r + vk * math.sin(a * 12)
            v.append(tuple(p1 + B_ @ Vector((s_, math.cos(a) * k_, math.sin(a) * k_ * 1.10))))
    o = objekt("skjorta" + q, v, rutnat(7, 72, True), BRONS)
    mod(o, "SUBSURF", levels=1, render_levels=1)
bm = [f.stall(np.array([p]), w)[0] for p in ((-.012, -.085, 1.440), (.012, -.085, 1.440))]
# knappar i rocken
kn = []
for i in range(9):
    z = 1.385 - .038 * i
    p = f.stall(np.array([(0, -.30, z)]), w)[0]
    t, n, _, _ = rockb.ray_cast(Vector(p), (f.R["brost"] @ Vector((0, 1, 0))).normalized())
    if t and (t - Vector(p)).length < .3:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.0085, segments=14, ring_count=8, location=t + n * (.009 if n.dot(Vector((0, -1, 0))) > 0 else -.009))
        k = bpy.context.object
        k.name = f"knapp{i}"
        k.data.materials.append(BRONS)
        k.data.shade_smooth()

# ------------------------------------------------------------------ mätstång och stadsplan
slinga("stang", [[STANG + Vector((0, 0, z)) for z in np.linspace(-.04, 1.98, 60)]], lambda t, k: .0165, 20, BRONS)
for i, z in enumerate(np.arange(.15, 1.96, .15)):                           # måttringar: raka och jämna, var femtonde centimeter, bredare varannan
    if abs(z - 1.17) > .07:
        b_ = .010 if i % 2 else .005
        slinga(f"matt{i}", [[STANG + Vector((0, 0, z + e)) for e in (-b_, b_)]], lambda t, k: .0202, 20, BRONS, 1.).data.shade_flat()
slinga("spets", [[STANG + Vector((0, 0, z)) for z in (1.97, 1.985, 2.00, 2.03, 2.06, 2.09, 2.12)]], lambda t, k: (.026, .028, .015, .022, .019, .010, .002)[round(t * 6)], 16, BRONS)
sv = []
for i in range(150):                                                        # rullen: ett ark lindat fyra varv
    a = 2 * math.pi * 3.7 * i / 149
    r = .0135 + .0024 * a / (2 * math.pi) * 1.6
    sv.append((r * math.cos(a), r * math.sin(a)))
RB = bas(RR, (1, 0, 0))
v = [tuple(RULLE + RB @ Vector((l, x, y))) for l in np.linspace(-.17, .21, 14) for x, y in sv]
o = objekt("rulle", v, rutnat(14, 150), BRONS)
mod(o, "SOLIDIFY", thickness=.0022, offset=0)
slinga("snore", [[RULLE + RB @ Vector((.115 + .002 * math.sin(a * 3), math.cos(a) * .0245, math.sin(a) * .0245)) for a in np.linspace(0, 4 * math.pi, 50)]], lambda t, k: .0024, 6, BRONS)

# ------------------------------------------------------------------ hår, mustasch och pipskägg
HR, HT = f.R["huvud"], f.T["huvud"]
hv = lambda p: HR @ Vector(p) + HT
bv, bf = fg.farvat(kropp)
kv = [np.array(kr_) for kr_ in ()]
allt = [(bv, bf), (np.array([v_.co for v_ in bpy.data.objects["krage"].data.vertices]), [tuple(p.vertices) for p in bpy.data.objects["krage"].data.polygons]), TY["kappa"], TY["rock"]]
vv, ff, n0 = [], [], 0
for a, b in allt:
    vv += [tuple(p) for p in a]
    ff += [tuple(int(i) + n0 for i in q) for q in b]
    n0 += len(a)
BVH = BVHTree.FromPolygons(vv, ff)
grund = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(q) for q in F])
rot_ = []
for i in range(1300):
    a, h = rng.uniform(-math.pi, math.pi), rng.random() ** 1.6
    d = Vector((math.sin(a) * math.sqrt(1 - h * h), -math.cos(a) * math.sqrt(1 - h * h), h - .55 * (1 - h) * (abs(a) > 1.5)))
    p, n, _, _ = grund.ray_cast(Vector((0, -.03, 1.59)) + d.normalized() * .5, -d.normalized())
    if p is None:
        continue
    fram = -p.y
    grans = 1.650 if fram > .085 else 1.632 - (.085 - fram) * 1.25 if fram > .02 else 1.52
    if p.z < max(1.505, grans) or abs(p.x) > .078 and p.z < 1.60 and -.01 < fram < .06:
        continue
    s = 1 if p.x > 0 else -1
    ut = Vector((s * (.75 + abs(p.x) * 4), .5, .10))
    rot_.append((hv(p + n * .002), HR @ ((ut - n * ut.dot(n)).normalized() + n * .25)))


def ansikte(q):
    p = HR.transposed() @ (q - HT)
    if p.y < -.055 and 1.40 < p.z < 1.645:
        m = .080 - .010 * steg(-p.z, -1.50, -1.42)
        if abs(p.x) < m:
            p.x = math.copysign(abs(p.x) + min(.012, m - abs(p.x)), p.x)
            return HR @ p + HT
    return q


H = fg.har(BVH, rot_, lambda p, k: rng.uniform(.22, .33), rng, lock=.020, avst=.012, bort=ansikte, falla=1.4)
H = fg.lockar(H, 52, rng, .80, .012)
slinga("har", H, lambda t, k: (.0058 + .0022 * (k % 3)) * (1 - .62 * t ** 3), 6, BRONS, .62)
sk, mu = [], []
for i in range(420):                                                        # pipskägg på hakan
    x, z = rng.uniform(-.024, .024), rng.uniform(1.452, 1.494)
    p, n, _, _ = grund.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
    if p:
        sk.append((hv(p + n * .001), HR @ (Vector((-x * 5, -.45, -1)) + n * .35)))
SK = [[p.lerp(hv((0, -.135, 1.398)), .55 * (j / (len(P) - 1)) ** 1.5) for j, p in enumerate(P)] for P in fg.har(BVH, sk, lambda p, k: rng.uniform(.045, .075), rng, .003, .004, .5, .002)]
for i in range(300):
    s_, u = rng.choice((-1, 1)), rng.random()
    x, z = s_ * (.0025 + .025 * u), 1.5235 - .006 * u + rng.uniform(-.0045, .0045)
    p, n, _, _ = grund.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))
    if p:
        P, d, q = [p + n * .001], Vector((s_, -.10, -.50)), p + n * .001
        for j in range(rng.randint(9, 12)):                                                  # spetsarna vrids uppåt, som modet var
            d = (d + Vector((0, .03, .16 * (j > 3)))).normalized()
            q = q + d * .0040
            h_, no, _, _ = grund.find_nearest(q)
            q = h_ + no * max(.0030 + .0035 * (1 - u) * (j < 7), min(.007, (q - h_).dot(no)))
            P.append(q.copy())
        mu.append([hv(q) for q in P])
slinga("skagg", SK, lambda t, k: .0038 * (1 - .75 * t ** 1.6), 5, BRONS, .7)
slinga("mustasch", mu, lambda t, k: .0027 * (1 - .75 * t ** 2), 5, BRONS, .9)

# ------------------------------------------------------------------ hatten: bred brätte, ena sidan uppvikt, strutsfjäder
HM = Matrix.Translation(HT) @ HR.to_4x4() @ Matrix.Translation((0, -.020, 1.662)) @ Matrix.Rotation(math.radians(-13), 4, "X") @ Matrix.Rotation(math.radians(5), 4, "Y")
prof = [(.086, -.010), (.090, .004), (.150, .006), (.215, .004), (.262, .0), (.268, .004), (.262, .009), (.205, .014), (.150, .016), (.100, .017), (.093, .026), (.091, .060), (.087, .100), (.080, .128), (.066, .139), (.035, .142), (.001, .143)]
v = []
for r, z in prof:
    for i in range(96):
        a = 2 * math.pi * i / 96
        b = float(steg(r, .10, .26))
        upp = .125 * b * max(0, math.cos(a - math.radians(20))) ** 2.2       # åt hans vänstra sida
        rr = r * (1 - .30 * b * max(0, math.cos(a - math.radians(20))) ** 2.2)
        v.append(tuple(HM @ Vector((math.cos(a) * rr, math.sin(a) * rr * 1.12, z + upp + b * (.014 * math.sin(3 * a + 1) - .020 * max(0, -math.cos(a)) + .008 * math.sin(5 * a)) - .014 * (r < .07) * math.cos(a) ** 2))))
objekt("hatt", v, rutnat(len(prof), 96, True), BRONS)
slinga("band", [[HM @ Vector((math.cos(a) * .0945, math.sin(a) * .0945 * 1.12, .030 + dz)) for a in np.linspace(0, 2 * math.pi, 60)] for dz in (0, .009, .018)], lambda t, k: .0058, 8, BRONS)
ax = fg.kurva([(.085, -.05, .035), (.125, .02, .125), (.130, .12, .185), (.105, .23, .175), (.070, .315, .100), (.052, .345, .020)], 10)
strn = []
for i, p in enumerate(ax):
    t = i / (len(ax) - 1)
    d = (Vector(ax[min(i + 1, len(ax) - 1)]) - Vector(ax[max(i - 1, 0)])).normalized()
    s = d.cross(Vector((.75, 0, .66))).normalized()
    for sida in (-1, 1):
        for j in range(3):
            l = (.030 + .040 * math.sin(math.pi * min(1, t * 1.05 + .08))) * rng.uniform(.8, 1.1)
            q = Vector(p) + d * rng.uniform(-.004, .004)
            P = [q]
            rkt = (s * sida + d * .55).normalized()
            for m_ in range(6):
                rkt = (rkt + d * .10 - Vector((.75, 0, .66)) * .16 * (1 if j else .4)).normalized()
                P.append(P[-1] + rkt * l / 6)
            strn.append([HM @ x for x in P])
slinga("fjader", strn, lambda t, k: .0042 * (1 - .55 * t), 5, BRONS, .55)
slinga("fjaderskaft", [[HM @ Vector(p) for p in ax]], lambda t, k: .0045 * (1 - .7 * t), 6, BRONS)

# ------------------------------------------------------------------ sockeln
LAG = {n + q: min(x.co.z for x in bpy.data.objects[n + q].data.vertices) for n in ("sula", "klack") for q in "VH"}
print("mot plattan", {k: round(x, 4) for k, x in LAG.items()})
Z0 = max(LAG.values()) - .001                                               # sulorna sjunker några mm i plattan, som gjutet i ett
o = objekt("platta", [(x, y, z) for z in (Z0 - .055, Z0) for x, y in ((-.40, -.42), (.52, -.42), (.52, .34), (-.40, .34))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BRONS, False)
mod(o, "BEVEL", width=.010, segments=3)


def block(namn, z0, z1, b, d, fas):
    o = objekt(namn, [(.06 + x * b, -.04 + y * d, z) for z in (z0, z1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], GRANIT, False)
    mod(o, "BEVEL", width=fas, segments=3)
    for n_, w_ in (("rinn", [0.] * 4 + [1.] * 4), ("hojd", [z0 - (Z0 - .055 - 1.32)] * 4 + [z1 - (Z0 - .055 - 1.32)] * 4)):      # 1 under listen, 0 nertill; höjd över marken
        o.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", w_)


T_ = Z0 - .055
block("sockel1", T_ - .12, T_, .56, .50, .022)
block("sockel2", T_ - .95, T_ - .12, .50, .44, .012)
block("sockel3", T_ - 1.15, T_ - .95, .60, .54, .022)
block("sockel4", T_ - 1.75, T_ - 1.15, .74, .68, .015)
yf = -.04 - .44
o = objekt("skylt", [(.06 + x * .30, y, T_ - .52 + z * .125) for y in (yf + .01, yf - .012) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], BRONS, False)
mod(o, "BEVEL", width=.006, segments=2)
for txt, z, st_ in (("MÅNS STAKE", .035, .078), ("STADENS GRUNDLÄGGARE", -.030, .036), ("1641", -.090, .042)):   # påhittat namn
    bpy.ops.object.text_add(location=(.06, yf - .012, T_ - .52 + z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.body, o.data.size, o.data.align_x, o.data.extrude, o.data.bevel_depth, o.data.resolution_u = txt, st_, "CENTER", .003, .0008, 4
    bpy.ops.object.convert(target="MESH")
    o.name = "text" + txt[:4]
    o.data.materials.clear()
    o.data.materials.append(BRONS)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
mark = bild.material("mark", (.20, .20, .19), 0, .9)
objekt("mark", [(-30, -30, T_ - 1.32), (30, -30, T_ - 1.32), (30, 30, T_ - 1.32), (-30, 30, T_ - 1.32)], [(0, 1, 2, 3)], mark, False)
m = Vector((.05, -.05, .45))
fm = Vector((.05, -.05, .95))
hc = hv((0, -.06, 1.60))
VYER = {"hel": ((-1.2, -6.6, .4), m, 62), "fram": ((-.7, -5.0, 1.2), fm, 72), "snett": ((3.0, -3.9, 1.3), fm, 72), "hoger": ((-3.6, -3.3, 1.3), fm, 72), "bak": ((1.4, 4.8, 1.5), fm, 72),
        "ansikte": (hc + Vector((.35, -1.6, .02)), hc, 75), "kropp": ((-.5, -3.4, 1.2), (0, -.1, 1.05), 75), "skylt": ((.5, -2.6, T_ - .3), (.06, -.4, T_ - .5), 75), "ben": ((-.8, -3.0, .5), (.05, -.1, .32), 70), "handV": (STANG + Vector((-.3, -1.3, 1.35)), STANG + Vector((0, 0, 1.15)), 75), "handH": (RULLE + Vector((-.5, -1.2, .2)), RULLE, 75)}
for b in BILDER:
    if b:
        bild.ta(f"{UT}{b}.png", *(tuple(x) if not isinstance(x, (int, float)) else x for x in VYER[b]))
print("KLAR", round(time.time() - t0), "s")
