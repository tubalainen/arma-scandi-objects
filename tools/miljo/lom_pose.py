r"""Lommannen, steg 1: ställ grundkroppen i steget och låt rock och byxor falla med Blenders tygsimulering.

    blender.exe -b --factory-startup --disable-autoexec --python tools\miljo\lom_pose.py -- <hbm.blend> <ut.npz>
Kroppen: Blender Studio Human Base Meshes 1.4.1 (CC0). Allt annat är eget. Fram är -Y här, vänds först vid exporten.
"""
import bpy, bmesh, math, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
IN, UT, DEL = sys.argv[sys.argv.index("--") + 1:][:3]      # DEL: huvud, byxor eller rock (körs samtidigt)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(IN) as (a, b):
    b.objects = [n for n in a.objects if n.startswith("GEO-body_male_realistic")]
S = bpy.context.scene
kropp = next(o for o in b.objects if len(o.data.vertices) > 5000)
ogon = [o for o in b.objects if o is not kropp]
for o in b.objects:
    S.collection.objects.link(o)
kropp.modifiers.clear()
kropp.matrix_world = Matrix()
bpy.context.view_layer.update()
V = np.array([v.co for v in kropp.data.vertices])
# smalare axlar och bröstkorg: en mager gubbe, ingen atlet
_s = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
V[:, 0] -= np.sign(V[:, 0]) * .026 * _s(abs(V[:, 0]), .07, .17) * _s(V[:, 2], .98, 1.15)
OV = [np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in ogon]
OF = [[tuple(p.vertices) for p in o.data.polygons] for o in ogon]
F = [tuple(p.vertices) for p in kropp.data.polygons]


def mitt(z, x0, x1, dz=.02):
    q = V[(abs(V[:, 2] - z) < dz) & (V[:, 0] > x0) & (V[:, 0] < x1)]
    return (q.min(0) + q.max(0)) / 2 * (1, 1, 0) + (0, 0, z)


kna, ank = mitt(.47, .02, .3), mitt(.085, .02, .3)
arm, hand = mitt(1.10, .235, .5), mitt(.875, .3, .5)
hoft, axel = np.array([.09, 0., .90]), np.array([.142, .02, 1.355])
# magrare: bröst och mage plattas, ben och armar dras in mot sitt skelett. Händer, fötter och huvud lämnas.
def mot(led, k, sida, vilka):
    """Skalar punkterna mot närmaste punkt på en bruten linje av leder; k = faktor per led."""
    P, K, m = np.array([q * (sida, 1, 1) for q in led]), np.array(k), vilka * (V[:, 0] * sida > .0)
    bd, bp, bk = np.full(len(V), 9.), V.copy(), np.ones(len(V))
    for a, c, ka, kc in zip(P, P[1:], K, K[1:]):
        u = np.clip(((V - a) @ (c - a)) / ((c - a) @ (c - a)), 0, 1)
        q = a + u[:, None] * (c - a)
        d = np.linalg.norm(V - q, axis=1)
        n = d < bd
        bd[n], bp[n], bk[n] = d[n], q[n], (ka + (kc - ka) * u)[n]
    f = 1 + (bk - 1) * m
    V[:] = bp + (V - bp) * f[:, None]


_arm = (abs(V[:, 0]) > .20 + .10 * _s(1.36 - V[:, 2], 0, .5)) & (V[:, 2] > .80)
_ben = (1 - _s(V[:, 2], .74, .92)) * _s(V[:, 2], .06, .13) * ~_arm
_bal = _s(V[:, 2], .84, 1.0) * (1 - _s(V[:, 2], 1.33, 1.42)) * ~_arm
V[:, 0] *= 1 - .10 * _bal
V[:, 1] = .012 + (V[:, 1] - .012) * (1 - .20 * _bal)
for _q in (1, -1):
    mot([hoft, kna, ank], (.74, .84, .86), _q, _ben)
    mot([axel, arm, hand], (.88, .80, .90), _q, _arm * _s(1.40 - V[:, 2], 0, .1))
B = {"pelvis": ((0, .0, .90), (0, .0, 1.02)), "rygg": ((0, .0, 1.02), (0, .0, 1.20)), "brost": ((0, .0, 1.20), (0, .01, 1.40)),
     "hals": ((0, .01, 1.40), (0, -.02, 1.49)), "huvud": ((0, -.02, 1.49), (0, -.04, 1.68))}
FAR = {"pelvis": None, "rygg": "pelvis", "brost": "rygg", "hals": "brost", "huvud": "hals"}
for s, n in ((1, "V"), (-1, "H")):
    m = np.array([s, 1, 1])
    tan = np.array([ank[0] * 1.15, ank[1] - .17, .01])
    B |= {"lar" + n: (hoft * m, kna * m), "vad" + n: (kna * m, ank * m), "fot" + n: (ank * m, tan * m),
          "over" + n: (axel * m, arm * m), "under" + n: (arm * m, hand * m), "hand" + n: (hand * m, (hand + (hand - arm) * .7) * m)}
    FAR |= {"lar" + n: "pelvis", "vad" + n: "lar" + n, "fot" + n: "vad" + n, "over" + n: "brost", "under" + n: "over" + n, "hand" + n: "under" + n}
arm_ = bpy.data.armatures.new("a")
A = bpy.data.objects.new("a", arm_)
S.collection.objects.link(A)
bpy.context.view_layer.objects.active = A
bpy.ops.object.mode_set(mode="EDIT")
for n, (p, q) in B.items():
    e = arm_.edit_bones.new(n)
    e.head, e.tail = p, q
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.select_all(action="DESELECT")
kropp.select_set(True)
A.select_set(True)
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
NAMN = list(B)
gi = {g.index: NAMN.index(g.name) for g in kropp.vertex_groups if g.name in NAMN}
W = np.zeros((len(V), len(NAMN)))
for i, v in enumerate(kropp.data.vertices):
    for g in v.groups:
        if g.group in gi:
            W[i, gi[g.group]] = g.weight
print("utan vikt", int((W.sum(1) < 1e-4).sum()))
W[W.sum(1) < 1e-4, NAMN.index("brost")] = 1
W /= W.sum(1, keepdims=True)

# ------------------------------------------------------------------ ställningen: önskad riktning per ben
MAL = {"pelvis": (0, -.10, 1), "rygg": (.0, -.20, 1), "brost": (.0, -.10, 1), "hals": (.02, -.32, 1),
       "larV": (.10, -.66, -.75), "vadV": (.03, .10, -1), "larH": (-.07, .20, -.97), "vadH": (-.02, .46, -.89),
       "overV": (.74, .50, -.44), "underV": (.80, .60, -.10), "handV": (.8, .62, .0), "overH": (-.80, .46, -.20), "underH": (-.80, .52, .30), "handH": (-.8, .54, .4)}
EXTRA = {"huvud": Matrix.Rotation(math.radians(8), 3, "Z") @ Matrix.Rotation(math.radians(-27), 3, "X"),
         "fotV": Matrix.Rotation(math.radians(0), 3, "X"), "fotH": Matrix.Rotation(math.radians(34), 3, "X")}
R, T = {}, {}
for n in NAMN:
    p, q = (Vector(x) for x in B[n])
    f = FAR[n]
    if n in MAL:
        R[n] = (q - p).rotation_difference(Vector(MAL[n])).to_matrix()
    else:
        R[n] = EXTRA[n]
    ny = (R[f] @ p + T[f]) if f else p
    T[n] = ny - R[n] @ p
RM, TM = np.array([np.array(R[n]) for n in NAMN]), np.array([np.array(T[n]) for n in NAMN])
stall = lambda v, w: np.einsum("vb,bij,vj->vi", w, RM, v) + w @ TM
VP = stall(V, W)
hv = np.zeros((1, len(NAMN)))
hv[0, NAMN.index("huvud")] = 1
OP = [stall(o, np.repeat(hv, len(o), 0)) for o in OV]
LED = {n: np.array(R[n] @ Vector(B[n][0]) + T[n]) for n in NAMN} | {n + "_slut": np.array(R[n] @ Vector(B[n][1]) + T[n]) for n in NAMN}


def objekt(namn, v, f):
    m = bpy.data.meshes.new(namn)
    m.from_pydata([tuple(p) for p in v], [], f)
    m.update()
    o = bpy.data.objects.new(namn, m)
    S.collection.objects.link(o)
    return o


def rorelse(o, mal):
    o.shape_key_add(name="Basis")
    k = o.shape_key_add(name="pose")
    k.data.foreach_set("co", np.asarray(mal, dtype=np.float32).ravel())
    k.value = 0
    k.keyframe_insert("value", frame=2)
    k.value = 1
    k.keyframe_insert("value", frame=42)


# slätad och utfylld kropp under rocken: tjockt ylle visar inga bröstmuskler
gr = [[] for _ in V]
for f in F:
    for i in range(len(f)):
        gr[f[i]].append(f[i - 1])
        gr[f[i - 1]].append(f[i])
nb = np.array([(g * 4)[:8] for g in gr])
VS = V.copy()
_t = W[:, [NAMN.index(k) for k in ("pelvis", "rygg", "brost")]].sum(1) * (V[:, 2] < 1.40)
for _ in range(60):
    VS += (VS[nb].mean(1) - VS) * (.6 * np.clip(_t * 1.5, 0, 1))[:, None]
_m = bpy.data.meshes.new("n")
_m.from_pydata(VS.tolist(), [], F)
N = np.array([v.normal for v in _m.vertices])
UTF = .012 + .014 * np.clip(_t, 0, 1) + .020 * W[:, [NAMN.index(k + s) for k in ("lar", "vad") for s in "VH"]].sum(1)
UTF += .020 * np.clip(_t, 0, 1) * np.exp(-((VS[:, 2] - 1.09) / .09) ** 2)      # rak midja: rocken hänger, den sitter inte åt
VR = VS + N * UTF[:, None]
bas = VR if DEL == "rock" else V
if DEL != "huvud":
    kol = objekt("kollision", bas, F)
    rorelse(kol, stall(bas, W))
    kol.modifiers.new("c", "COLLISION")
    kol.collision.thickness_outer, kol.collision.cloth_friction = .006, 8


def plagg(valj, ut, skar=None, kjol=None):
    """Tyg av kroppens egna ytor: valj(index) per hörn, flyttat ut längs normalen. Vikterna följer med."""
    bm = bmesh.new()
    lag = bm.verts.layers.int.new("i")
    vv = [bm.verts.new(p) for p in bas]
    for i, v in enumerate(vv):
        v[lag] = i
    for f in F:
        if all(valj[i] for i in f):
            bm.faces.new([vv[i] for i in f])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * ut
    w = {v: W[v[lag]] for v in bm.verts}
    return bm, w


def tyg(bm, w, namn, pinna, krymp, tjock, massa, vind=1., sub=1):
    gam, gw = [v.co.copy() for v in bm.verts], np.array([w[v] for v in bm.verts])
    if sub:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    kd = KDTree(len(gam))
    for i, p in enumerate(gam):
        kd.insert(p, i)
    kd.balance()

    def vikt(p):
        n = kd.find_n(p, 4)
        k = np.array([1 / (d + 1e-5) ** 2 for _, _, d in n])
        return (gw[[i for _, i, _ in n]] * k[:, None]).sum(0) / k.sum()
    bm.verts.index_update()
    me = bpy.data.meshes.new(namn)
    vs = list(bm.verts)
    ww = np.array([vikt(v.co) for v in vs])
    vv = np.array([v.co for v in vs])
    bm.to_mesh(me)
    o = bpy.data.objects.new(namn, me)
    S.collection.objects.link(o)
    rorelse(o, stall(vv, ww))
    g = o.vertex_groups.new(name="pin")
    for i, p in enumerate(vv):
        k = pinna(p, ww[i])
        if k > 0:
            g.add([i], k, "REPLACE")
    c = o.modifiers.new("t", "CLOTH")
    s = c.settings
    s.quality, s.mass, s.air_damping, s.vertex_group_mass, s.pin_stiffness = 5, massa, 1.2, "pin", 1
    s.tension_stiffness = s.compression_stiffness = 14
    s.shear_stiffness, s.bending_stiffness, s.shrink_min = 5, tjock, -krymp
    s.effector_weights.wind = vind
    c.collision_settings.use_collision, c.collision_settings.distance_min, c.collision_settings.collision_quality = True, .006, 3
    c.collision_settings.use_self_collision, c.collision_settings.self_distance_min = True, .005
    c.point_cache.frame_start, c.point_cache.frame_end = 1, 84
    return o


ix = {n: NAMN.index(n) for n in NAMN}
torso = W[:, [ix["pelvis"], ix["rygg"], ix["brost"]]].sum(1)
armv = W[:, [ix[k + s] for k in ("over", "under") for s in "VH"]].sum(1)
hnd = W[:, [ix["handV"], ix["handH"]]].sum(1)
def spara(ut):
    np.savez(UT, **ut)
    print("KLAR", DEL, round(time.time() - t0), "s")
    sys.exit()


if DEL == "huvud":
    exec(open(__file__.replace("lom_pose", "lom_huvud"), encoding="utf-8").read())
# byxorna: höft till ankel
if DEL == "byxor":
    bm, w = plagg(((V[:, 2] < 1.0) & (V[:, 2] > .10) & (abs(V[:, 0]) < .28) & (armv + hnd < .3)), .016)
    plg = tyg(bm, w, "byxor", lambda p, _: 1. if p[2] > .93 else 0., .05, .6, .35, .35)
if DEL == "rock":
    # rocken: bål och ärmar ur kroppen, skörten som nya ringar
    MIDJA = 1.00
    bm, w = plagg((((V[:, 2] > MIDJA) | (armv > .5)) & (W[:, ix["huvud"]] < .1) & (V[:, 2] < 1.435) & (hnd < .35)), .012)
    kant = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - MIDJA) < .06 and abs(v.co.x) < .21 for v in e.verts)]
    slinga = [kant[0].verts[0]]
    kvar = set(kant)
    while kvar:
        e = next((e for e in slinga[-1].link_edges if e in kvar), None)
        if e is None:
            break
        kvar.discard(e)
        slinga.append(e.other_vert(slinga[-1]))
    print("midjekant", len(slinga), slinga[0] is slinga[-1])
    slinga = slinga[:-1]
    c = sum((v.co for v in slinga), Vector()) / len(slinga)
    fram = min(range(len(slinga)), key=lambda i: slinga[i].co.y + abs(slinga[i].co.x) * 2)
    ring, n0 = [slinga[(fram + i) % len(slinga)] for i in range(len(slinga) + 1)], len(slinga)
    hojd, ant = .60, 17
    pel = np.eye(len(NAMN))[ix["pelvis"]]
    start = [v.co.copy() for v in ring]
    for k in range(1, ant + 1):
        t, ny = k / ant, []
        for i, p in enumerate(start):
            ut = Vector((p.x - c.x, p.y - c.y, 0))
            bak = max(0, ut.normalized().y)
            g = 1 + .07 * min(1, t * 6) + t * (.62 + .30 * bak)
            ov = (i / n0 - .5) * 2                                   # framkanterna omlott upptill, öppna nedtill
            v = bm.verts.new((c.x + ut.x * g, c.y + ut.y * g + .02 * bak, p.z * (1 - min(1, t * 6)) + MIDJA * min(1, t * 6) - hojd * t - .10 * bak * t))
            w[v] = pel
            ny.append(v)
        for i in range(n0):
            q = [ring[i], ring[i + 1], ny[i + 1], ny[i]]
            if len(set(q)) == 4:
                bm.faces.new(q)
        ring = ny
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    plg = tyg(bm, w, "rock", lambda p, q: 1. if p[2] > 1.375 and abs(p[0]) < .2 else (.5 if q[ix["underV"]] + q[ix["underH"]] > .6 else 0.), .015, 1.1, .22)
# vinden: rakt framifrån och lite underifrån
bpy.ops.object.effector_add(type="WIND")
v = bpy.context.object
v.rotation_euler = (math.radians(-72), 0, math.radians(6))
v.field.strength, v.field.noise, v.field.seed, v.field.flow = 260, 2.5, 4, .4
for f in (1, 40, 60, 84):
    v.field.strength = (0, 60, 340, 340)[(1, 40, 60, 84).index(f)]
    v.field.keyframe_insert("strength", frame=f)
for f in range(1, 85):
    S.frame_set(f)
print("simulerat", round(time.time() - t0), "s")
dg = bpy.context.evaluated_depsgraph_get()
m = plg.evaluated_get(dg).to_mesh()
spara({"v": np.array([v.co for v in m.vertices]), "f": np.array([tuple(p.vertices) if len(p.vertices) == 4 else tuple(p.vertices) + (-1,) for p in m.polygons if len(p.vertices) < 5])})
