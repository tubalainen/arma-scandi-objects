r"""Svärdsbryterskan: eget verk. En kvinna i arbetskläder från tidigt 1900-tal står på ett knä och bryter ett svärd över det andra. Blus med uppkavlade ärmar, lång kjol, sjal, uppsatt hår, en trasa om bladet.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\svardsbryterskan.py -- <hbm.blend> <ut.blend> <bildprefix> [bilder]
Fram är -Y. PROV = bildkvalitet, NYTT = plagg som ska simuleras om, UTANTYG=1 = bara ställningen. Inga bilder av andras verk är använda som mall."""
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
bild.scen((900, 1100), int(os.environ.get("PROV", 48)), .8)
rng = random.Random(41)
UTANTYG = os.environ.get("UTANTYG")


def form(f):
    """Arbetsvana händer: lite kraftigare än grundkroppens."""
    V = f.V
    N = fg.normaler(V, f.F)
    V += N * (.0014 * steg(-V[:, 2], -.875, -.840) * (abs(V[:, 0]) > .26))[:, None]


f = Figur(IN, "female", form)
V, W, F = f.V, f.W, f.F
ix = {n: i for i, n in enumerate(f.NAMN)}
N = fg.normaler(V, F)
# ------------------------------------------------------------------ ställningen
MARK = .452                                                                 # marken i figurens mått: höften ligger kvar på 0,90, höger knä vilar på stenen
BROTT = Vector((.085, -.425, 1.012))                                        # där bladet har gått av, strax över vänster knä
HV, HH = Vector((.405, -.450, .925)), Vector((-.235, -.455, .930))          # där händerna håller: om bladet (vänster) och om fästet (höger)
DV, DH = (HV - BROTT).normalized(), (HH - BROTT).normalized()
G = {"V": {g: (44, 74, 42, 0) for g in "abcd"}, "H": {g: (52, 84, 46, 0) for g in "abcd"}}
G["V"]["t"], G["H"]["t"] = (20, 30, 22), (24, 34, 26)
R = {"pelvis": (.0, -.06, 1), "rygg": (.0, -.30, 1), "brost": (.02, -.50, 1), "hals": (.02, -.62, 1), "nyckelV": (.93, -.34, -.04), "nyckelH": (-.93, -.34, -.04)}
f.pose(dict(R), G)
R["huvud"] = f.R["brost"] @ Matrix.Rotation(math.radians(5), 3, "Z") @ Matrix.Rotation(math.radians(9), 3, "X")
f.pose(dict(R), G)
R["larV"], R["vadV"] = f.na("larV", "vadV", (.105, -.440, MARK + .097), (.12, -1, .55))
R["fotV"] = Matrix.Rotation(math.radians(7), 3, "Z")
R["larH"] = (-.03, -.02, -1)
R["vadH"] = (.05, 1, .075)
R["fotH"] = (.02, .80, -.60)
f.pose(R, G)
for q, mal, d, sg in (("V", HV, DV, 1), ("H", HH, DH, -1)):                 # handryggen uppåt, tummen in mot brottet: hon trycker nedåt
    a = Vector((0, -1, -.28))
    a = (a - d * a.dot(d)).normalized()
    b = -d
    vila = (.360, -.070, .797) if q == "V" else (.363, -.069, .797)       # tätt in i handflatan, vid fingrarnas rot
    h, R["hand" + q] = f.grepp_vid("hand" + q, a, b, vila, mal)
    R["over" + q], R["under" + q] = f.na("over" + q, "under" + q, h, (sg * .9, .45, -.10))
    f.pose(R, G)
    n = a.cross(b) * sg                                                     # ut ur handflatan
    r = .021 if q == "V" else .017
    for g_ in "abcd":
        kn = f.led(g_ + "0" + q)
        f.tryck(g_ + q, mal + b * (kn - mal).dot(b) + n * (r + .004) - a * (r * .85), grans=((20, 90), (25, 105), (8, 70), (-3, 3)))
    f.tryck("t" + q, mal + b * ((f.led("a0" + q) - mal).dot(b) + .010) + n * (r + .002) + a * .012, grans=((-20, 70), (0, 80), (-30, 62), (0, 0)))
f.pose(R, G)
KV = f.stall(V, W)
kn_h = KV[(f.vikt("larH") + f.vikt("vadH") > .5)]
print("lägst höger ben", kn_h[:, 2].min().round(3), "höger fot", KV[f.vikt("fotH") > .5][:, 2].min().round(3), "vänster fot", KV[f.vikt("fotV") > .5][:, 2].min().round(3), "vänster knä topp", KV[(f.vikt("larV") + f.vikt("vadV") > .5)][:, 2].max().round(3), "huvud", KV[:, 2].max().round(3))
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


def rutnat(m, n, slut=False):
    return [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n if slut else n - 1)]


# ------------------------------------------------------------------ blus, kjol och sjal
def under_axeln(n, rot="nyckel"):
    while n:
        if n.startswith(rot):
            return True
        n = f.FAR[n]
    return False


ARM = W[:, [i for n, i in ix.items() if under_axeln(n)]].sum(1)
UTANARM = BVHTree.FromPolygons([tuple(p) for p in V], [q for q in F if ARM[list(q)].max() < .3])
HEL = BVHTree.FromPolygons([tuple(p) for p in V], F)
HELA = fg.KDTree(len(V))
for i, p in enumerate(V):
    HELA.insert(p, i)
HELA.balance()
MIDJA = 1.055
ingen = np.zeros(len(V), bool)
ingen[[i for q in F[:2] for i in q]] = True


def kjol(z1=.17, n=33, N_=120, vidga=.0062):
    def extra(*_):
        v, w, r = [], [], np.zeros(N_)
        pw = np.zeros(len(f.NAMN))
        pw[ix["pelvis"]] = 1
        for k in range(n + 1):
            z = MIDJA + (z1 - MIDJA) * k / n
            for i in range(N_):
                a = 2 * math.pi * i / N_
                d, c = Vector((math.sin(a), -math.cos(a), 0)), Vector((0, .01, z))
                p = UTANARM.ray_cast(c + d * .6, -d)[0]
                r[i] = max((p - c).length + .016 if p and z > .74 else 0, r[i] + (vidga if k else 0))
                v.append(tuple(c + d * (r[i] + .012 * math.sin(a * 13 + 1) * steg(k / n, .02, .6)))), w.append(pw)
        return np.array(v), np.array(w), rutnat(n + 1, N_, True)
    return extra


def platta(z, r=.95, n=26):
    v = [(-r + 2 * r * i / n, -r + 2 * r * j / n, z) for j in range(n + 1) for i in range(n + 1)]
    return objekt("platta", v, rutnat(n + 1, n + 1))


PLAGG = {
    "blus": dict(valj=((V[:, 2] > .985) & (V[:, 2] < 1.415) & (ARM < .5)) | ((ARM >= .3) & (V[:, 2] > 1.135) & (V[:, 2] < 1.42)), ut=.013, krymp=-.07, styv=.5, massa=.2, bilder=60,
                 pinna=lambda p, w: 1. if (abs(p[0]) < .20 and p[2] < MIDJA - .02) or (abs(p[0]) < .085 and p[2] > 1.385) or (abs(p[0]) > .20 and p[2] < 1.165) else .02),
    "kjol": dict(valj=ingen, ut=0, krymp=-.02, styv=.9, massa=.35, bilder=92, extra=kjol(), pinna=lambda p, w: 1. if p[2] > MIDJA - .03 else 0., sten=True),
}
TY = {}
BARA = os.environ.get('BARA')                                                # räkna bara ett plagg och sluta: flera kan gå samtidigt
for namn, k in ({} if UTANTYG else PLAGG if not BARA else {BARA: PLAGG[BARA]}).items():
    FIL = f"{BLEND[:-6]}_{namn}.npz"
    if os.path.exists(FIL) and namn not in os.environ.get("NYTT", "").split(","):
        z_ = np.load(FIL)
        TY[namn] = z_["v"], [tuple(i for i in q if i >= 0) for q in z_["f"].tolist()]
        continue
    st = platta(MARK) if k.get("sten") else None
    TY[namn] = fg.tyg(f, k["valj"], namn, k["ut"], k["pinna"], k["krymp"], k["styv"], k["massa"], k.get("kropp"), k["bilder"], extra=k.get("extra"), sten=st)
    if st:
        bpy.data.objects.remove(st)
    np.savez(FIL, v=TY[namn][0], f=np.array([(*q, -1)[:4] for q in TY[namn][1]]))
    print("plagg", namn, len(TY[namn][0]), round(time.time() - t0), "s")
if BARA:
    sys.exit(0)
SJ_N, SJ_M = 120, 44


def sjal():
    """Trekantig sjal på den färdigklädda figuren: spets på ryggen, över axlarna, möts i en knut på bröstet. Vecken löper runt halsen mot knuten."""
    BR_, BT_ = f.R["brost"], f.T["brost"]
    C = BR_ @ Vector((0, .01, 1.27)) + BT_
    kropp_ = [q for q in F if ARM[list(q)].max() < .3 and V[list(q), 2].min() > 1.05 and V[list(q), 2].max() < 1.53]
    tr = [BVHTree.FromPolygons([tuple(p) for p in a], b) for a, b in (TY["blus"], (KV, kropp_))]
    L_, D_ = np.zeros((SJ_M + 1, SJ_N + 1)), np.zeros((SJ_M + 1, SJ_N + 1, 3))
    for j in range(SJ_M + 1):
        for i in range(SJ_N + 1):
            t, u = j / SJ_M, 2 * i / SJ_N - 1
            a, au = u * math.radians(174), abs(u)
            topp = np.interp(au, [0, .20, .40, .58, .75, .90, 1], [33, 29, 25, 33, 32, 8, -4])
            bott = np.interp(au, [0, .10, .25, .42, .60, .80, .92, 1], [-60, -50, -28, -6, -4, -12, -16, -14])
            e = math.radians(topp + (bott - topp) * t)
            d = BR_ @ Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
            r = [(p - C).length for b in tr for p in [b.ray_cast(C + d * .6, -d)[0]] if p]
            L_[j, i], D_[j, i] = min(max(r), .30, np.interp(au, [0, .17, .25, .33, .42, .50, .58, .67], [.085, .095, .105, .120, .150, .20, .25, .30])) if r else np.nan, d
    for j in range(SJ_M + 1):
        m = np.isnan(L_[j])
        L_[j, m] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), L_[j, ~m])
    if os.environ.get('MAT'):
        for j in range(0, SJ_M + 1, 6):
            print('SJ', j, *(int(1000 * x) for x in L_[j, ::5]))
    L0 = L_.copy()
    for varv in range(60):                                                  # spänt tyg: slätt över gropar, aldrig innanför blusen
        P = np.pad(L_, 1, mode="edge")
        L_ = np.maximum((P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 4, L0 if varv < 45 else L0 - .004)
    T_, U_ = np.mgrid[0:SJ_M + 1, 0:SJ_N + 1]
    T_, U_ = T_ / SJ_M, 2 * U_ / SJ_N - 1
    vag = np.sin(2 * math.pi * (3.4 * T_ + .22 * np.sin(4 * U_ + 1)) + .8 * np.sin(9 * U_)) + .5 * np.sin(2 * math.pi * 6.3 * T_ + 5 * U_)
    L_ += .016 + .0065 * vag * (.45 + .55 * steg(abs(U_), .15, .6)) + .010 * steg(T_, .75, 1) * (.5 + .5 * np.sin(17 * U_)) * steg(-abs(U_), -.55, -.2)
    G_ = np.array(C) + D_ * L_[..., None]
    return G_.reshape(-1, 3), rutnat(SJ_M + 1, SJ_N + 1)


if TY:
    TY["sjal"] = sjal()
for namn, (v, q) in TY.items():
    o = objekt(namn, v, q, BRONS)
    o.data.attributes.new("tyg", "FLOAT", "POINT").data.foreach_set("value", np.ones(len(v), np.float32))
    mod(o, "SMOOTH", factor=.45, iterations=3)
    mod(o, "SOLIDIFY", thickness=.007 if namn != "sjal" else .009, offset=1)
bpy.context.view_layer.update()
TV = {n: fg.farvat(bpy.data.objects[n]) for n in TY}
BV = {n: BVHTree.FromPolygons([tuple(p) for p in v], q) for n, (v, q) in TV.items()}

# ------------------------------------------------------------------ kroppen: händer, underarmar, hals och huvud syns
FING = f.vikt("hand") + W[:, [i for n, i in ix.items() if n[0] in "tabcd" and n[1:2].isdigit()]].sum(1)
syns = np.ones(len(V), bool) if UTANTYG else (FING > .15) | (f.vikt("under") > .3) | (ARM > .5) & (V[:, 2] < 1.17) | (V[:, 2] > 1.33) & (ARM < .4) | (V[:, 2] < .50) & (ARM < .3)
kropp = objekt("kropp", KV, [q for q in F if syns[list(q)].any()], BRONS)
mod(kropp, "SUBSURF", levels=2, render_levels=2)
vila_ = objekt("vila", V, [tuple(p.vertices) for p in kropp.data.polygons])
mod(vila_, "SUBSURF", levels=2)
kv_, kf_ = fg.farvat(kropp)
P_ = fg.farvat(vila_)[0]
bpy.data.objects.remove(vila_), bpy.data.objects.remove(kropp)
x_, z_ = np.abs(P_[:, 0]), P_[:, 2]
ans_ = (P_[:, 1] < -.050) & (z_ > 1.40)
djup = np.zeros(len(P_))


def rynka(pkt, djup_, bredd_):
    global djup
    K = np.array(fg.kurva([(a, 0, b) for a, b in pkt], 8))[:, [0, 2]]
    d = np.sqrt((x_[:, None] - K[:, 0]) ** 2 + (z_[:, None] - K[:, 1]) ** 2)
    i, d = d.argmin(1), d.min(1)
    t = np.sin(np.pi * np.clip((i + .5) / len(K), .06, .94))
    djup += (-djup_ * np.exp(-(d / bredd_) ** 2) + .45 * djup_ * np.exp(-((d - 2.0 * bredd_) / (1.2 * bredd_)) ** 2)) * t * ans_


rynka([(.0175, 1.498), (.0240, 1.488), (.0290, 1.476)], .0012, .0024)       # svag linje från näsan: vuxen, inte gammal
rynka([(.0055, 1.548), (.0065, 1.558), (.0060, 1.566)], .0014, .0018)       # sammandragna ögonbryn
RH = np.array(f.R["huvud"])
bryn = np.exp(-((x_ - .014) / .012) ** 2 - ((z_ - 1.549) / .008) ** 2) * ans_      # brynens innerände ned och ihop
mung = np.exp(-((x_ - .024) / .008) ** 2 - ((z_ - 1.4735) / .007) ** 2) * ans_
flytt = np.stack([np.sign(P_[:, 0]) * -.0016 * bryn, -.0014 * bryn, -.0034 * bryn - .0010 * mung], 1) @ RH.T
kropp = objekt("kropp", kv_ + fg.normaler(kv_, kf_) * djup[:, None] + flytt, kf_, BRONS)
OG = np.eye(len(f.NAMN))[[ix["huvud"]]]
for i, (o, of) in enumerate(zip(f.OV, f.OF)):
    objekt(f"oga{i}", f.stall(o, np.repeat(OG, len(o), 0)), of, BRONS)

# ------------------------------------------------------------------ kängor
for q in "VH":
    mask = (f.vikt("fot" + q) + f.vikt("vad" + q) > .5) & (V[:, 2] < .20)
    P0 = V + N * (.009 + .005 * steg(-V[:, 2], -.10, -.03))[:, None]
    P0[:, 2] = np.maximum(P0[:, 2], .004)
    o = objekt("kanga" + q, f.stall(P0, W), [x for x in F if mask[list(x)].all()], BRONS)
    bm_ = bmesh.new()
    bm_.from_mesh(o.data)
    bmesh.ops.holes_fill(bm_, edges=[e for e in bm_.edges if e.is_boundary], sides=0)
    bm_.to_mesh(o.data)
    bm_.free()
    mod(o, "SUBSURF", levels=1, render_levels=1), mod(o, "REMESH", mode="VOXEL", voxel_size=.005), mod(o, "SMOOTH", factor=.5, iterations=8)
    fp = V[mask & (V[:, 2] < .05)]
    hal = np.array([(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    kant = [max(fp[:, :2], key=lambda p: p @ d) for d in hal]
    c = np.mean(kant, 0)
    kant = np.array([c + (k - c) + d * .010 for k, d in zip(kant, hal)])
    wf = np.zeros((1, len(f.NAMN)))
    wf[0, ix["fot" + q]] = 1
    v = [(x, y, z) for z in (-.012, .006, .010) for x, y in kant]
    objekt("sula" + q, f.stall(np.array(v), np.repeat(wf, len(v), 0)), rutnat(3, 40, True) + [tuple(range(40))[::-1], tuple(range(80, 120))], BRONS, False)
    hk = kant[kant[:, 1] > np.quantile(kant[:, 1], .62)]
    n_ = len(hk)
    hk = hk[np.argsort(np.arctan2(hk[:, 1] - hk[:, 1].mean(), hk[:, 0] - hk[:, 0].mean()))]
    v = [(x, y, z) for z in (-.034, -.010) for x, y in hk]
    objekt("klack" + q, f.stall(np.array(v), np.repeat(wf, len(v), 0)), rutnat(2, n_, True) + [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))], BRONS, False)

# ------------------------------------------------------------------ uppkavlade ärmar, linning, krage, sjalens knut och fransar
if TY:
    for q in "VH":
        p0, p1 = f.led("over" + q), f.led("under" + q)
        d = (p1 - p0).normalized()
        c = p1 - d * .045
        B_ = bas(d, (0, 0, 1))
        kb = BVHTree.FromPolygons([tuple(p) for p in KV], [x for x in F if f.vikt("over" + q)[list(x)].max() > .2 or f.vikt("under" + q)[list(x)].max() > .4])
        varv = []
        for s_, r_ in ((-.026, .017), (-.006, .020), (.014, .018)):         # tre omslag på varandra
            P = []
            for i in range(49):
                a = 2 * math.pi * i / 48
                u = B_ @ Vector((0, math.cos(a), math.sin(a)))
                h = kb.ray_cast(c + d * s_ + u * .16, -u)[0]
                P.append((h if h else c + d * s_ + u * .045) + u * (r_ - .008) + d * (.004 * math.sin(3 * a + s_ * 90)))
            varv.append(P)
        o = slinga("kavel" + q, varv, lambda t, k: .0135 + .0016 * math.sin(t * 25 + k * 2) + .0010 * math.sin(t * 61 + k), 12, BRONS, 1.)
    MR, MT = f.R["pelvis"], f.T["pelvis"]
    c = MR @ Vector((0, .01, MIDJA - .012)) + MT
    ring = []
    for i in range(72):
        d = MR @ Vector((math.sin(2 * math.pi * i / 72), -math.cos(2 * math.pi * i / 72), 0))
        ring.append(max(((p - c).length for n in ("blus", "kjol") for p in [BV[n].ray_cast(c + d * .30, -d)[0]] if p), default=.16))
    ring = [sum(sorted(ring[(i + k) % 72] for k in range(-3, 4))[2:5]) / 3 for i in range(72)]
    v = [tuple(c + (MR @ Vector((math.sin(a), -math.cos(a), 0))) * (ring[i] + ut) + MR @ Vector((0, 0, z))) for z, ut in ((-.020, -.006), (-.020, .005), (-.016, .008), (.016, .008), (.020, .005), (.020, -.006)) for i in range(72) for a in [2 * math.pi * i / 72]]
    objekt("linning", v, rutnat(6, 72, True), BRONS)
    BR, BT = f.R["hals"].lerp(f.R["brost"], .5) if hasattr(f.R["hals"], "lerp") else f.R["brost"], f.T["brost"]
    hc_, hr = f.led("hals").lerp(f.led("huvud"), .22), f.R["brost"]
    kr = []
    for z, r in ((0, .064), (.006, .070), (.020, .067), (.034, .063), (.036, .059)):       # ståndkrage
        for i in range(56):
            a = 2 * math.pi * i / 56
            kr.append(tuple(hc_ + hr @ Vector((math.sin(a) * r, -math.cos(a) * r * 1.02 + .004, z - .008 * math.cos(a)))))
    objekt("krage", kr, rutnat(5, 56, True), BRONS)
    G_ = TY["sjal"][0].reshape(SJ_M + 1, SJ_N + 1, 3)
    RP = [Vector(p) for p in G_[-1]]
    fr = []
    blusb = [BV[n] for n in ("blus", "kjol")]
    for i in range(4, SJ_N - 4):
        for h in (0, .5):
            p = RP[i].lerp(RP[i + 1], h)
            P, rk = [p], Vector((rng.uniform(-.15, .15), rng.uniform(-.15, .15), -1))
            for m_ in range(6):
                x = P[-1] + rk.normalized() * .0085
                for b_ in blusb:
                    y, no, _, dd = b_.find_nearest(x)
                    if y is not None and ((x - y).dot(no) < .004 and dd < .03):
                        x = y + no * .004
                P.append(x)
            fr.append(P)
    slinga("frans", fr, lambda t, k: .0030 * (1 + .25 * math.sin(k)) * (1 - .3 * t), 5, BRONS)
    KNUT_ = (Vector(G_[SJ_M // 2, 0]) + Vector(G_[SJ_M // 2, -1])) / 2 + Vector((0, -.012, 0))
    print("sjalens knut", [round(x, 3) for x in KNUT_])
    ho = f.R["brost"] @ Vector((0, 0, 1))
    fo = f.R["brost"] @ Vector((0, -1, 0))
    sl = []
    for sg in (-1, 1):                                                      # knuten: två öglor om varandra, två flikar som hänger
        sl.append([KNUT_ + Vector((sg * .020 * math.cos(a), 0, 0)) + ho * (.017 * math.sin(a)) + fo * (.010 + .008 * math.cos(a * 2 + sg)) for a in np.linspace(0, 2 * math.pi, 20)])
    slinga("knut", sl, lambda t, k: .0125 + .002 * math.sin(9 * t + k), 10, BRONS, .8)
    for k, sg in enumerate((-1, 1)):
        v_, NJ, NI = [], 14, 11
        for j in range(NJ):
            t = j / (NJ - 1)
            for i in range(NI):
                s_ = 2 * i / (NI - 1) - 1
                b_ = (.013 + .020 * t ** .7) * (1 - .55 * max(0, t - .75) / .25)
                p = KNUT_ + fo * .012 + Vector((sg * (.010 + (.030, .016)[k] * t) + s_ * b_ + .006 * math.sin(t * 6 + k * 2), 0, -(.205, .150)[k] * t * (1 - .06 * s_ * sg)))
                p.y += -.007 * math.sin(s_ * 5 + k + 2 * t)
                for bb in blusb + [BV["sjal"]]:
                    h = bb.ray_cast(Vector((p.x, -1.2, p.z)), Vector((0, 1, 0)))[0]
                    if h:
                        p.y = min(p.y, h.y - .009 - .006 * math.sin(s_ * 5 + k + 2 * t))
                v_.append(tuple(p))
        o = objekt(f"flik{k}", v_, rutnat(NJ, NI), BRONS)
        mod(o, "SMOOTH", factor=.4, iterations=2), mod(o, "SOLIDIFY", thickness=.008, offset=0)

# ------------------------------------------------------------------ huvudet: uppsatt hår med knut
HR, HT = f.R["huvud"], f.T["huvud"]
hv = lambda p: HR @ Vector(p) + HT
grund = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(q) for q in F])
KNUT = Vector((0, .078, 1.578))
stra = []
for i in range(3000):
    a, hj = rng.uniform(-math.pi, math.pi), rng.uniform(-.35, 1)
    d = Vector((math.sin(a) * math.sqrt(1 - hj * hj), -math.cos(a) * math.sqrt(1 - hj * hj), hj))
    p, n, _, _ = grund.ray_cast(Vector((0, -.045, 1.555)) + d * .5, -d)
    if not p:
        continue
    fr = -p.y
    grans = 1.600 if fr > .100 else 1.600 - (.100 - fr) * 1.30 if fr > .045 else 1.522 if fr > .005 else 1.478
    if p.z < grans:
        continue
    P, l = [p + n * .004], rng.uniform(.10, .26)
    for j in range(int(l / .009)):
        q = P[-1]
        rk = KNUT - q
        if rk.length < .026:
            break
        rk = rk.normalized() + Vector((0, 0, .10 * math.sin(j * .7 + a * 3)))
        q = q + rk.normalized() * .009
        h_, no, _, _ = grund.find_nearest(q)
        lyft = .0085 + .010 * float(steg(-q.y, .02, .09)) * float(steg(q.z, 1.56, 1.61)) + .0035 * math.sin(a * 17 + j * .55)      # lite volym över pannan
        if (q - h_).dot(no) < lyft:
            q = h_ + no * lyft
        P.append(q)
    if len(P) > 3:
        stra.append([hv(q) for q in P])
stra = fg.lockar(stra, 90, rng, .55, .005)
slinga("har", stra, lambda t, k: (.0048 + .0016 * (k % 3)) * (1 - .35 * t ** 3), 6, BRONS, .62)
kn_ = []
for k in range(34):
    a0, br = rng.uniform(0, 6.28), rng.uniform(-1, 1)
    r = .040 * math.sqrt(1 - .75 * br * br)
    kn_.append([hv(KNUT + Vector((math.cos(a0 + 4.2 * t) * r, .012 + br * .024 + .006 * math.sin(3 * t), .010 + math.sin(a0 + 4.2 * t) * r))) for t in np.linspace(0, 1, 22)])
slinga("harknut", kn_, lambda t, k: .0070 * (1 - .4 * abs(2 * t - 1) ** 3), 7, BRONS, .7)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.036, segments=20, ring_count=12, location=hv(KNUT + Vector((0, .010, .010))))
bpy.context.object.name = "knutkarna"
bpy.context.object.data.materials.append(BRONS)
los = []
for sg, y0, z0, l in ((-1, -.062, 1.556, .085), (1, -.060, 1.560, .070), (-1, -.050, 1.548, .060), (1, .030, 1.478, .055), (-1, .035, 1.476, .05)):      # några slingor som lossnat
    p, n, _, _ = grund.ray_cast(Vector((sg * .3, y0, z0)), Vector((-sg, 0, 0)))
    if not p:
        continue
    P, x = [], hv(p + n * .006)
    for j in range(12):
        P.append(x.copy())
        x = x + (Vector((sg * .10 * math.sin(j * .8), -.10, -1))).normalized() * l / 11
    los.append(P)
slinga("los", los, lambda t, k: .0026 * (1 - .6 * t), 5, BRONS)

# ------------------------------------------------------------------ svärdet, avbrutet
UPP = Vector((0, 0, 1))


def blad(namn, a, d, L, b0, b1, spets, fro):
    """Klinga med mittrygg från a längs d. spets = smalnar till en udd, annars rakt till fästet. Brottet vid a är taggigt."""
    sid = Vector((0, -1, 0))
    sid = (sid - d * sid.dot(d)).normalized()                               # klingans bredd ligger framåt och bakåt, platt över knät
    nor = d.cross(sid)
    v, M_ = [], 30
    TV_ = (-1, -.62, 0, .62, 1)
    TJ = (.0008, .0032, .0052, .0032, .0008)
    for sg in (1, -1):
        for j in range(M_ + 1):
            t = j / M_
            b = b0 + (b1 - b0) * t
            if spets and t > .86:
                b *= max(.02, 1 - ((t - .86) / .14) ** 1.6)
            for i, (k, tj) in enumerate(zip(TV_, TJ)):
                l = L * t + (1 - t) ** 8 * (.013 * math.sin(i * 2.3 + fro) + .010 * (i % 2))
                v.append(tuple(a + d * l + sid * (k * b) + nor * (sg * tj * (1 if not spets or t < .86 else b / b1 + .1))))
    m, n = (M_ + 1) * 5, 5
    q = rutnat(M_ + 1, 5) + [tuple(i + m for i in x)[::-1] for x in rutnat(M_ + 1, 5)]
    for j in range(M_):
        for i in (0, 4):
            x = (j * n + i, (j + 1) * n + i, m + (j + 1) * n + i, m + j * n + i)
            q.append(x if i else x[::-1])
    for j in (0, M_):
        for i in range(4):
            x = (j * n + i, j * n + i + 1, m + j * n + i + 1, m + j * n + i)
            q.append(x[::-1] if j else x)
    return objekt(namn, v, q, BRONS, False)


LG = (HH - BROTT).length - .068                                             # brottet till parerstången
blad("klingaH", BROTT + DH * .012 + UPP * .010, DH, LG, .0245, .0275, False, 1.)
LB_ = (HV - BROTT).length + .20
blad("klingaV", BROTT + DV * .016 + UPP * .002, DV, LB_, .0240, .0205, True, 2.6)
g0 = BROTT + DH * (LG + .012) + UPP * .010 * 0
sid = Vector((0, -1, 0))
sid = (sid - DH * sid.dot(DH)).normalized()
slinga("parer", [[g0 + sid * s_ - DH * (.022 * (abs(s_) / .10) ** 2) for s_ in np.linspace(-.100, .100, 15)]], lambda t, k: .0082 + .0045 * abs(2 * t - 1) ** 6, 10, BRONS, 1.)
gp = [g0 + DH * s_ for s_ in np.linspace(0, .118, 40)]
slinga("grepp", [gp], lambda t, k: .0142 + .0022 * math.sin(math.pi * t) + .0010 * math.sin(t * 95), 12, BRONS)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0235, segments=24, ring_count=14, location=g0 + DH * .134)
kp = bpy.context.object
kp.name, kp.scale, kp.rotation_euler = "knapp", (1, 1, .72), DH.to_track_quat("Y", "Z").to_euler()
kp.data.materials.append(BRONS)
kp.data.shade_smooth()
# trasan om bladet: lindad, med en ände som hänger
sidV = Vector((0, -1, 0))
sidV = (sidV - DV * sidV.dot(DV)).normalized()
norV = DV.cross(sidV)
v, NJ, NI = [], 44, 40
for j in range(NJ):
    s_ = -.085 + .170 * j / (NJ - 1)
    for i in range(NI):
        a = 2 * math.pi * i / NI
        kn_t = float(steg(abs(s_), .040, .075))
        r = 1 + .16 * math.sin(3 * a + s_ * 60) * kn_t + .10 * math.sin(7 * a - s_ * 110 + 1) * kn_t + .05 * math.sin(s_ * 190 + 2 * a)
        rx, ry = (.0265 + .010 * kn_t) * r, (.0150 + .009 * kn_t) * r
        v.append(tuple(HV + DV * (s_ + .006 * math.sin(2 * a + 1) * kn_t) + sidV * math.cos(a) * rx + norV * math.sin(a) * ry))
o = objekt("trasa", v, rutnat(NJ, NI, True), BRONS)
mod(o, "SMOOTH", factor=.4, iterations=1), mod(o, "SOLIDIFY", thickness=.004, offset=0)
v, NJ, NI = [], 22, 13
for j in range(NJ):
    t = j / (NJ - 1)
    for i in range(NI):
        s_ = 2 * i / (NI - 1) - 1
        b_ = .020 + .034 * t
        v.append(tuple(HV + DV * (.066 + .030 * t + s_ * b_ * .75) + Vector((0, -.018 - .012 * t + .013 * math.sin(s_ * 5 + 3 * t) * (.3 + t), -.006 - .155 * t * (1 + .10 * s_)))))
o = objekt("trasande", v, rutnat(NJ, NI), BRONS)
mod(o, "SMOOTH", factor=.4, iterations=2), mod(o, "SOLIDIFY", thickness=.004, offset=0)

# ------------------------------------------------------------------ stenen: ett grovt block, plan ovansida
Z0 = MARK - .004
CX, CY, BX, BY, HJ = .03, -.03, .49, .72, .62                               # mitt, halva bredden och djupet, höjden över marken
v, NA, NB = [], 220, 90
for j in range(NB + 1):
    t = j / NB
    if t < .22:                                                             # ovansidan
        k, z = t / .22, Z0
    else:
        k, z = 1, Z0 - (HJ + .35) * (t - .22) / .78
    for i in range(NA):
        a = 2 * math.pi * i / NA
        e = 7.
        s_ = 1 / (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (1 / e)
        d = Vector((math.cos(a) * s_, math.sin(a) * s_, 0))
        p = Vector((CX + d.x * BX * k, CY + d.y * BY * k, z))
        sida = 0 if t < .22 else 1
        nk = float(steg(Z0 - z, .0, .05)) if sida else 0.
        q = p * 2.6 + Vector((3.1, 7.7, 1.3))
        hugg = (noise.voronoi(q)[0][0] - .32) * .10 + noise.fractal(p * 6, 1, 2, 4) * .016
        skylt = sida and p.y < CY - BY * .9 and abs(p.x - CX) < .26 and Z0 - .34 < z < Z0 - .10
        ut_ = (.030 * (Z0 - z) / HJ + hugg * nk) * (0 if skylt else 1)
        kant = -.014 * float(steg(k, .93, 1)) if not sida else -.006 * (1 - nk)
        p += Vector((d.x, d.y, 0)) * (ut_ + (kant if sida else 0))
        if not sida:
            p.z += kant * .8 + noise.fractal(p * 7, 1, 2, 4) * .0018 * (1 if k < .93 else .3)
        v.append(tuple(p))
o = objekt("block", v, [(j * NA + i, (j + 1) * NA + i, (j + 1) * NA + (i + 1) % NA, j * NA + (i + 1) % NA) for j in range(NB) for i in range(NA)], GRANIT)
hz = np.array([p[2] for p in v])
for n_, w_ in (("rinn", steg(hz, Z0 - HJ, Z0)), ("hojd", hz - (Z0 - HJ))):
    o.data.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", np.asarray(w_, np.float32))
yf = CY - BY - .004
SZ = Z0 - .215
o = objekt("skylt", [(CX + x * .225, y, SZ + z * .078) for y in (yf + .03, yf - .012) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], BRONS, False)
mod(o, "BEVEL", width=.004, segments=2)
for nr, (txt, z, st_) in enumerate((("SVÄRDSBRYTERSKAN", .012, .040), ("Nu är det nog.", -.044, .038))):
    bpy.ops.object.text_add(location=(CX, yf - .012, SZ + z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.body, o.data.size, o.data.align_x, o.data.extrude, o.data.bevel_depth, o.data.resolution_u = txt, st_, "CENTER", .003, .0006, 4
    bpy.ops.object.convert(target="MESH")
    o.name = f"text{nr}"
    o.data.materials.clear()
    o.data.materials.append(BRONS)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
mark = bild.material("mark", (.20, .20, .19), 0, .9)
ZM = Z0 - HJ
objekt("mark", [(-30, -30, ZM), (30, -30, ZM), (30, 30, ZM), (-30, 30, ZM)], [(0, 1, 2, 3)], mark, False)
fm, hc = Vector((.04, -.05, .70)), hv((0, -.06, 1.56))
kr_ = Vector((.03, -.25, .98))
VYER = {"hel": ((-1.0, -4.6, .75), fm, 68), "snett": ((2.7, -3.6, .95), fm, 68), "hoger": ((-3.5, -2.6, .95), fm, 68), "bak": ((1.9, 4.0, 1.15), fm, 68), "kropp": ((-.55, -2.7, .98), kr_, 72), "kroppv": ((1.7, -2.1, 1.0), kr_, 72),
        "ansikte": (hc + Vector((-.25, -1.25, -.32)), hc, 78), "brott": (BROTT + Vector((-.2, -1.35, .35)), BROTT, 70), "handV": (HV + Vector((.35, -.85, .25)), HV, 75), "handH": (HH + Vector((-.45, -.8, .25)), HH, 75), "skylt": ((.15, -2.3, SZ + .15), (CX, -.5, SZ), 80)}
for b in BILDER:
    if b:
        bild.ta(f"{UT}{b}.png", *(tuple(x) if not isinstance(x, (int, float)) else x for x in VYER[b]))
print("KLAR", round(time.time() - t0), "s")
