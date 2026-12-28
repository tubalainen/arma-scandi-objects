r"""Bygger enheterna, UV-lägger och bakar atlaserna A och B (färg+strävhet, normal+metall+AO).
    blender.exe -b --factory-startup --python tools\bolag\baka.py -- <utmapp> [storlek] [enhet,enhet]
-> <utmapp>\Inred{A,B}_{BCR,NMO}.npy och enheter.npz. Förkortad ur tools\kioskinrede\baka.py: enheterna står isär och skuggar inte varandra."""
import json, math, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
ARG = sys.argv[sys.argv.index("--") + 1:]
UT, S = Path(ARG[0]).resolve(), int(ARG[1]) if len(ARG) > 1 else 4096
BARA = ARG[2].split(",") if len(ARG) > 2 else None
FIN = S >= 4096
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit, material, enheter  # noqa: E402,E401,F401
t0 = time.time()
kit.RUTOR.update({k: v["uv"] for k, v in json.loads((HERE / "varor.json").read_text(encoding="utf-8")).items()})
ORT = {}
for i, (n, (f, at)) in enumerate(enheter.ENHETER.items()):
    if BARA and n not in BARA:
        continue
    ORT[n] = Vector((6.0 * i, 0, 0))
    k = len(kit.DEL)
    with kit.at(*ORT[n]), kit.med(atlas=at):
        f()
    for o in kit.DEL[k:]:
        o["enhet"] = n
sc = bpy.context.scene
bpy.context.view_layer.update()
for o in kit.DEL:
    if not o.get("kopia") and o["atlas"] != "G" and len(o.data.polygons) > 5:
        o.modifiers.new("vn", "WEIGHTED_NORMAL").keep_sharp = True
    if not o.get("kopia") and "rnd" not in o.data.attributes:
        o.data.attributes.new("rnd", "FLOAT", "CORNER").data.foreach_set("value", [o["rnd"]] * len(o.data.loops))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
sc.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for q in p.devices:
    q.use = q.type == "OPTIX"
sc.cycles.device = "GPU"


def nat(o):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    M = o.matrix_world
    R = M.to_3x3().inverted().transposed()
    P = [M @ v.co for v in me.vertices]
    n = [(R @ c.vector).normalized() for c in me.corner_normals]
    uv = me.uv_layers.active
    ut = [(list(p.vertices), [n[i] for i in p.loop_indices], [tuple(uv.data[i].uv) for i in p.loop_indices] if uv else None) for p in me.polygons]
    e.to_mesh_clear()
    return P, ut


def hopa(delar):
    V, Fc, Nn, vem = [], [], [], []
    for k, o in enumerate(delar):
        P, ut = nat(o)
        b = len(V)
        V += P
        for i, (f, n, u) in enumerate(ut):
            Fc.append([b + j for j in f]); Nn += n; vem.append((k, i))
    return V, Fc, Nn, vem


alla = kit.DEL
V, Fc, _, _ = hopa([o for o in alla if o["atlas"] != "G"])                  # tryck räknas inte: plåten bakom syns runt om
bvh = BVHTree.FromPolygons(V, Fc)
RIK = [Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t))) for t in (.05, .7, 1.2) for a in (0, 1.57, 3.14, 4.71)][:9]


def dold(P, n):
    """Ytan ligger tryckt mot något annat och syns aldrig."""
    c = sum(P, Vector()) / len(P)
    q = n.to_track_quat("Z", "Y")
    return all(bvh.ray_cast(p + n * .0004, q @ r, .004)[0] is not None for p in [c] + [c * .15 + v * .85 for v in P[:8]] for r in RIK)


def oppen(P, n):
    """Hur fritt ytan syns: andel strålar som når 0,5 m. Undersidor och vrår får glesare textur."""
    c = sum(P, Vector()) / len(P) + n * .001
    q = n.to_track_quat("Z", "Y")
    return sum(bvh.ray_cast(c, q @ r, .5)[0] is None for r in RIK) / len(RIK)


ATL = {}
for A in sorted({o["atlas"] for o in alla} - {"G"}):
    D = [o for o in alla if o["atlas"] == A and not o.get("kopia")]
    V, Fc, Nn, vem = hopa(D)
    delat = {o.data.name for o in alla if o.get("kopia")}
    keep, loops, li, dens = [], [], 0, []
    for f in Fc:
        loops.append(li); li += len(f)
    for i, f in enumerate(Fc):
        P = [V[j] for j in f]
        n = (P[1] - P[0]).cross(P[-1] - P[0])
        if n.length < 1e-12:
            n = sum((Nn[loops[i] + k] for k in range(len(f))), Vector())
        n.normalize()
        o = D[vem[i][0]]
        if n.z < -.9 and max(p.z for p in P) < .004 or o.data.name not in delat and dold(P, n):
            continue
        x = 1.0 if o.data.name in delat else .45 if n.z < -.7 else .45 + .55 * min(1, oppen(P, n) * 2.2)
        keep.append(i); dens.append(o["dens"] * x)
    me = bpy.data.meshes.new("atlas" + A)
    me.from_pydata(V, [], [Fc[i] for i in keep])
    nn = [Nn[loops[i] + k] for i in keep for k in range(len(Fc[i]))]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    mats = sorted({o["mat"] for o in D})
    for m in mats:
        me.materials.append(bpy.data.materials[m])
    me.polygons.foreach_set("material_index", [mats.index(D[vem[i][0]]["mat"]) for i in keep])
    me.attributes.new("rnd", "FLOAT", "CORNER").data.foreach_set("value", [D[vem[i][0]]["rnd"] for i in keep for _ in Fc[i]])
    ob = bpy.data.objects.new("atlas" + A, me)
    sc.collection.objects.link(ob)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    me.uv_layers.new(name="UVMap")

    def red(f):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        f()
        bpy.ops.object.mode_set(mode="OBJECT")
    red(lambda: (bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False), bpy.ops.uv.select_all(action="SELECT"), bpy.ops.uv.average_islands_scale()))
    # samma täthet för hela ön: medel över öns ytor, annars slits den sönder
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    U = uv.reshape(-1, 2)
    kant, far = {}, list(range(len(me.polygons)))

    def rot(a):
        while far[a] != a:
            far[a] = far[far[a]]; a = far[a]
        return a
    for p in me.polygons:
        L = list(p.loop_indices)
        for a, b in zip(L, L[1:] + L[:1]):
            k = tuple(sorted(((me.loops[a].vertex_index, round(float(U[a][0]), 6), round(float(U[a][1]), 6)), (me.loops[b].vertex_index, round(float(U[b][0]), 6), round(float(U[b][1]), 6)))))
            if k in kant:
                far[rot(p.index)] = rot(kant[k])
            kant[k] = p.index
    tot = {}
    for p in me.polygons:
        r = tot.setdefault(rot(p.index), [0, 0]); r[0] += p.area * dens[p.index]; r[1] += p.area
    fak = np.concatenate([[tot[rot(p.index)][0] / max(tot[rot(p.index)][1], 1e-12)] * (2 * len(p.vertices)) for p in me.polygons]).astype(np.float32)
    me.uv_layers[0].data.foreach_set("uv", uv * fak)
    red(lambda: (bpy.ops.uv.select_all(action="SELECT"), bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="ADD", margin=.0009 if FIN else .002, shape_method="CONVEX")))
    me.normals_split_custom_set(nn)
    me.update()
    me.uv_layers[0].data.foreach_get("uv", uv)
    U = uv.reshape(-1, 2).copy()
    yta = uvy = 0
    for p in me.polygons:
        q = U[list(p.loop_indices)]
        uvy += abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2; yta += p.area
    print(f"ATLAS {A}: {len(D)} delar, {len(keep)} av {len(Fc)} ytor, {yta:.1f} m2, fyllnad {uvy:.0%}, {S * math.sqrt(uvy / yta):.0f} px/m, {time.time() - t0:.0f}s", flush=True)
    ATL[A] = dict(ob=ob, D=D, V=V, Fc=Fc, vem=vem, keep=keep, U=U, nn=nn)
for o in alla:
    if o["atlas"] == "G" or not o.get("kopia"):
        o.hide_render = True
b = sc.render.bake
b.margin, b.margin_type, b.use_clear = (10, "EXTEND", True) if FIN else (4, "EXTEND", True)
sc.cycles.use_denoising = False
img = bpy.data.images.new("bak", S, S, float_buffer=True, alpha=False, is_data=True)


def baka(ob, vad, prov):
    for m in ob.data.materials:
        nt = m.node_tree
        i = nt.nodes.get("BAK") or nt.nodes.new("ShaderNodeTexImage")
        i.name, i.image = "BAK", img
        nt.nodes.active = i
        kit.baklage(m, {"NORMAL": "BSDF", "AO": "BSDF"}.get(vad, vad))
    sc.cycles.samples = prov if FIN else max(4, prov // 4)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type=vad if vad in ("NORMAL", "AO") else "EMIT")
    a = np.empty(S * S * 4, np.float32)
    img.pixels.foreach_get(a)
    print("BAKAT", ob.name, vad, f"{time.time() - t0:.0f}s", flush=True)
    return a.reshape(S, S, 4)[::-1, :, :3].copy()


sc.world = bpy.data.worlds.new("bw")
sc.world.light_settings.distance = .35
for A, q in ATL.items():
    for a2 in ATL:
        ATL[a2]["ob"].hide_render = a2 != A
    c, r, m = baka(q["ob"], "Base Color", 24), baka(q["ob"], "Roughness", 16)[..., 0], baka(q["ob"], "Metallic", 12)[..., 0]
    n, ao = baka(q["ob"], "NORMAL", 12), baka(q["ob"], "AO", 48)[..., 0]
    srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055)
    ut = lambda *k: (np.clip(np.dstack(k), 0, 1) * 255 + .5).astype(np.uint8)
    np.save(UT / f"Inred{A}_BCR.npy", ut(srgb(c * (.72 + .28 * ao[..., None])), r))
    np.save(UT / f"Inred{A}_NMO.npy", ut(n[..., 0], n[..., 1], m, ao))
# ---- nätet: per yta punkter, uv, normaler, material, nivå, enhet
Z = {k: [] for k in "PUNMLSE"}


def lagg(P, uv, n, mat, niva, enh):
    Z["P"] += [tuple(p - ORT[enh]) for p in P]; Z["U"] += uv; Z["N"] += [tuple(x) for x in n]; Z["M"].append(mat); Z["L"].append(niva); Z["S"].append(len(P)); Z["E"].append(enh)


karta = {}
for A, q in ATL.items():
    li = 0
    for i in q["keep"]:
        k, yi = q["vem"][i]
        f, o = q["Fc"][i], q["D"][k]
        uv = [tuple(q["U"][li + j]) for j in range(len(f))]
        lagg([q["V"][j] for j in f], uv, q["nn"][li:li + len(f)], "Inred" + A, o["niva"], o["enhet"])
        karta.setdefault(o.data.name, {})[yi] = uv
        li += len(f)
for o in alla:
    if o["atlas"] == "G" or o.get("kopia"):
        P, ut = nat(o)
        for yi, (f, n, uv) in enumerate(ut):
            if o["atlas"] == "G":
                lagg([P[j] for j in f], uv, n, o["mat"], o["niva"], o["enhet"])
            elif yi in karta[o.data.name]:
                lagg([P[j] for j in f], karta[o.data.name][yi], n, "Inred" + o["atlas"], o["niva"], o["enhet"])
np.savez_compressed(UT / "enheter.npz", **{k: np.array(v, {"P": np.float32, "U": np.float32, "N": np.float32, "L": np.int8, "S": np.int16}.get(k)) for k, v in Z.items()})
E_, S_, L_ = np.array(Z["E"]), np.array(Z["S"]) - 2, np.array(Z["L"])
print("TRI", {n: (int(S_[E_ == n].sum()), int(S_[(E_ == n) & (L_ > 0)].sum())) for n in ORT})
print("BAKA OK", f"{time.time() - t0:.0f}s")
