r"""Bygger inredningen, UV-lägger, bakar atlaserna och sparar nät + kollision.
    blender.exe -b --factory-startup --python tools\kioskinrede\baka.py -- <utmapp> [bygg|baka] [storlek]
bygg = bara modell + arbetsbilder med procedurmaterialen (snabbt). baka = allt -> InredA/InredB _BCR/_NMO .npy, inredning.npz, bakad förhandsbild."""
import json, math, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
ARG = sys.argv[sys.argv.index("--") + 1:]
UT, LAGE_, S = Path(ARG[0]).resolve(), ARG[1], int(ARG[2]) if len(ARG) > 2 else 4096
VAL = ARG[3].split(",") if len(ARG) > 3 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit, inredning  # noqa: E402,E401
t0 = time.time()
KOL = inredning.bygg() if LAGE_[:4] != "visa" else []
sc = bpy.context.scene
bpy.context.view_layer.update()
for o in kit.DEL:                                                     # jämnare ljus på fasade kroppar
    if not o.get("kopia") and o["atlas"] != "G" and len(o.data.polygons) > 5:
        o.modifiers.new("vn", "WEIGHTED_NORMAL").keep_sharp = True
dg = bpy.context.evaluated_depsgraph_get()
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
print("DELAR", len(kit.DEL), "trianglar", sum(map(tri, kit.DEL)), "niva1+", sum(tri(o) for o in kit.DEL if o["niva"] >= 1), "niva2", sum(tri(o) for o in kit.DEL if o["niva"] >= 2), f"{time.time() - t0:.0f}s", flush=True)


def gpu():
    p = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            p.compute_device_type = t
            p.get_devices()
            for q in p.devices:
                q.use = q.type == t
            if any(q.use for q in p.devices):
                sc.cycles.device = "GPU"
                return t
        except Exception as e:
            print(t, e)


sc.render.engine = "CYCLES"
print("GPU", gpu())


def bildmat(namn, img, styrka=0):
    m = bpy.data.materials.get(namn) or bpy.data.materials.new(namn)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    b, u, i = (nt.nodes.new("ShaderNode" + k) for k in ("BsdfPrincipled", "OutputMaterial", "TexImage"))
    i.image = img
    nt.links.new(i.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], u.inputs[0])
    b.inputs["Roughness"].default_value = .5
    if styrka:
        nt.links.new(i.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = styrka
    return m


gi = bpy.data.images.load(str(UT / "SO_Smaobjekt_InredGrafik_BCR.tif"))
gi.alpha_mode = "CHANNEL_PACKED"
bildmat("Grafik", gi)
bildmat("Ljus", gi, .6)
g = bpy.data.materials.get("Glas") or bpy.data.materials.new("Glas")
g.use_nodes = True
g.node_tree.nodes.clear()
a, b, c, u = (g.node_tree.nodes.new("ShaderNode" + k) for k in ("BsdfTransparent", "BsdfGlossy", "MixShader", "OutputMaterial"))
b.inputs["Roughness"].default_value = .05
c.inputs[0].default_value = .07
for x, y in ((a.outputs[0], c.inputs[1]), (b.outputs[0], c.inputs[2]), (c.outputs[0], u.inputs[0])):
    g.node_tree.links.new(x, y)
SH = {"korv_inne": ((1.75, -.1, 1.8), (-1.6, .1, 1.15)), "korv_inne2": ((-1.75, 0, 1.8), (2.1, -.1, 1.15)), "bak": ((-.55, -.55, 1.72), (-.75, 1.2, 1.12)), "bak2": ((.45, -.45, 1.75), (.70, 1.2, 1.22)),
      "fram": ((-.85, .60, 1.72), (-1.1, -1.0, 1.08)), "kassa": ((.35, -.02, 1.62), (.36, -1.0, 1.12)), "kyl": ((.35, -.25, 1.6), (1.85, .85, 1.12)), "vast": ((-.35, .1, 1.65), (-2.2, .0, 1.55)),
      "mikropanel": ((.52, .72, 1.27), (.51, 1.0, 1.215)), "mikro": ((.33, .42, 1.42), (.31, 1.1, 1.2)), "ost": ((.0, .55, 1.65), (1.5, -1.1, 1.35)), "ute": ((-.4, -3.0, 1.75), (-.4, 0, 1.4)), "gavel": ((.55, .2, 1.75), (-.4, 1.0, 2.2)), "kapa": ((-.2, .25, 1.95), (-1.0, 1.1, 2.25)), "gryta": ((-.75, .1, 1.7), (-.85, -1.0, 1.12)), "hus": ((3.6, -5.6, 1.9), (0, 0, 1.45)), "hus_bak": ((-4.8, 4.6, 1.9), (0, 0, 1.4)), "under": ((.2, .1, .95), (-.6, -1.2, .5))}


def rendera(mapp, prov=48):
    w = sc.world or bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.62, .74, .95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
    L = []
    for x in (-.9, .9):
        l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
        l.data.energy, l.data.shape, l.data.size, l.data.size_y, l.location = 26, "RECTANGLE", 1.2, .12, (x, 0, 2.46)
        L.append(l)
    # ytterskal så att ljuset kommer genom luckan
    me = bpy.data.meshes.new("skal")
    V, Fc = [], []

    def lada(x0, x1, y0, y1, z0, z1):
        n = len(V)
        V.extend([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
        Fc.extend([tuple(n + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))])
    for q in ((-2.29, -1.75, -1.39, -1.282, 0, 2.6), (.95, 2.29, -1.39, -1.282, 0, 2.6), (-1.75, .95, -1.39, -1.282, 0, 1.098), (-1.75, .95, -1.39, -1.282, 2.25, 2.6), (-2.29, 2.29, 1.282, 1.39, 0, 2.6),
              (-2.29, -2.182, -1.3, 1.3, 0, 2.6), (2.182, 2.29, -1.3, -.5, 0, 2.6), (2.182, 2.29, .5, 1.3, 0, 2.6), (2.182, 2.29, -.5, .5, 2.2, 2.6), (2.25, 2.29, -.5, .5, .15, 2.2), (-2.40, 2.40, -1.5, 1.5, 2.56, 3.17), (-1.85, 1.05, -1.74, -1.41, 1.06, 1.099), (-9, 9, -9, 9, -.1, 0)):
        lada(*q)
    me.from_pydata(V, [], Fc)
    sm = bpy.data.materials.new("skal")
    sm.use_nodes = True
    sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.22, .195, .14, 1)       # dörr och ytterskal i ungefär spelets färg, inte Blenders vita
    me.materials.append(sm)
    sk = bpy.data.objects.new("skal", me)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.angle, cam.data.clip_start = math.radians(72), .02
    for o in (*L, sk, cam):
        sc.collection.objects.link(o)
    sc.camera = cam
    sc.cycles.samples, sc.cycles.use_denoising = prov, True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = .55
    sc.render.resolution_x, sc.render.resolution_y = 1280, 800
    mapp.mkdir(exist_ok=True)
    for k, (p, q) in SH.items():
        if VAL and k not in VAL:
            continue
        cam.location, cam.rotation_euler = p, (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        cam.data.angle = math.radians(58 if k in ("mikro", "kassa", "kyl") else 78)
        sc.render.filepath = str(mapp / f"{k}.png")
        bpy.ops.render.render(write_still=True)
        print("BILD", k, f"{time.time() - t0:.0f}s", flush=True)
    for o in (*L, sk, cam):
        bpy.data.objects.remove(o)


def rnd_attribut():
    for o in kit.DEL:
        if not o.get("kopia") and "rnd" not in o.data.attributes:
            a = o.data.attributes.new("rnd", "FLOAT", "CORNER")
            a.data.foreach_set("value", [o["rnd"]] * len(o.data.loops))


if LAGE_[:4] == "visa":                                                # färdiga nätet med bakade texturer, visa0/1/2 = LOD; ordet rosa sist visar ytor sedda bakifrån
    D = np.load(HERE / "inredning.npz")
    B = np.concatenate([[0], np.cumsum(D["S"].astype(np.int64))])
    val = np.nonzero(D["L"] == int(LAGE_[4:] or 0))[0]
    idx = np.concatenate([np.arange(B[i], B[i + 1]) for i in val])
    me = bpy.data.meshes.new("visa")
    st = np.concatenate([[0], np.cumsum(D["S"][val].astype(np.int64))])
    me.from_pydata(D["P"][idx].tolist(), [], [list(range(st[i], st[i + 1])) for i in range(len(val))])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", D["U"][idx].ravel())
    namn = ["InredA", "InredB", "InredC", "InredGrafik", "InredLjus", "Glas"]
    for n in namn[:3]:
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes["Principled BSDF"]
        bild = {}
        for k in ("BCR", "NMO"):
            im = bpy.data.images.load(str(UT / f"SO_Smaobjekt_{n}_{k}.tif"))
            im.alpha_mode = "CHANNEL_PACKED"
            im.colorspace_settings.name = "sRGB" if k == "BCR" else "Non-Color"
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = im
            bild[k] = t
        if "ao" in ARG:                                     # ordet ao: AO-kanalen inräknad, så syns det som blir för mörkt i spelet
            ax = nt.nodes.new("ShaderNodeMix"); ax.data_type, ax.blend_type = "RGBA", "MULTIPLY"; ax.inputs[0].default_value = 1
            nt.links.new(bild["BCR"].outputs[0], ax.inputs[6]); nt.links.new(bild["NMO"].outputs[1], ax.inputs[7]); nt.links.new(ax.outputs[2], bs.inputs["Base Color"])
        else:
            nt.links.new(bild["BCR"].outputs[0], bs.inputs["Base Color"])
        nt.links.new(bild["BCR"].outputs[1], bs.inputs["Roughness"])
        q = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(bild["NMO"].outputs[0], q.inputs[0]); nt.links.new(q.outputs[2], bs.inputs["Metallic"])
        c = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(q.outputs[0], c.inputs[0]); nt.links.new(q.outputs[1], c.inputs[1]); c.inputs[2].default_value = 1
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(c.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
        ut_, geo, mx, ro = (nt.nodes.new("ShaderNode" + k) for k in ("Emission", "NewGeometry", "MixShader", "OutputMaterial"))   # ytor sedda bakifrån (osynliga i spelet) lyser rosa
        ut_.inputs[0].default_value, ut_.inputs[1].default_value = (1, 0, .8, 1), 4 if "rosa" in ARG else 0
        nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(ut_.outputs[0], mx.inputs[2])
        nt.nodes["Material Output"].is_active_output = False
        ro.is_active_output = True
        nt.links.new(mx.outputs[0], ro.inputs[0])
    for n in namn:
        me.materials.append(bpy.data.materials[{"InredGrafik": "Grafik", "InredLjus": "Ljus"}.get(n, n)])
    me.polygons.foreach_set("material_index", [namn.index(x) for x in D["M"][val]])
    me.shade_smooth()
    me.normals_split_custom_set(D["N"][idx].tolist())
    sc.collection.objects.link(bpy.data.objects.new("visa", me))
    rendera(UT.parent / LAGE_)
    print("VISA OK")
    sys.exit()
rnd_attribut()
if LAGE_ == "bygg":
    rendera(UT.parent / "prov")
    print("BYGG OK")
    sys.exit()


# ------------------------------------------------------------------ nät per del, i världsläge
def nat(o):
    """(hörn, ytor [index], normal per ythörn, uv per ythörn) i världen."""
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    M = o.matrix_world
    R = M.to_3x3().inverted().transposed()
    P = [M @ v.co for v in me.vertices]
    n = [(R @ c.vector).normalized() for c in me.corner_normals]
    uv = me.uv_layers.active
    ut = [([l for l in p.vertices], [n[i] for i in p.loop_indices], [tuple(uv.data[i].uv) for i in p.loop_indices] if uv else None) for p in me.polygons]
    e.to_mesh_clear()
    return P, ut


def hopa(delar, dolda=None):
    V, Fc, Nn, Uu, vem = [], [], [], [], []
    for k, o in enumerate(delar):
        P, ut = nat(o)
        b = len(V)
        V += P
        for i, (f, n, u) in enumerate(ut):
            Fc.append([b + j for j in f]); Nn += n; Uu += u or [(0, 0)] * len(f); vem.append((k, i))
    return V, Fc, Nn, Uu, vem


bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
alla = kit.DEL
V, Fc, _, _, vem = hopa([o for o in alla if o["mat"] != "Glas"])
bvh = BVHTree.FromPolygons(V, Fc)
print("BVH", len(Fc), f"{time.time() - t0:.0f}s", flush=True)
# ytor som ligger tryckta mot något annat syns aldrig: bort (sparar textur och trianglar)
RIK = [Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t))) for t in (.05, .7, 1.2) for a in (0, 1.57, 3.14, 4.71)]


def dold(P, n):
    c = sum(P, Vector()) / len(P)
    q = n.to_track_quat("Z", "Y")
    for p in [c] + [c * .15 + v * .85 for v in P[:8]]:
        for r in RIK[:9]:
            if bvh.ray_cast(p + n * .0004, q @ r, .004)[0] is None:
                return False
    return True


# ögonpunkter där en spelare kan stå (gången, stående och hukande, samt utanför luckan): det som aldrig syns därifrån får låg texturtäthet
OGA = [Vector((x, y, z)) for z in (1.72, 1.15, .75, 2.0) for x in (-1.95, -1.4, -.8, -.2, .4, 1.0, 1.5, 1.95) for y in (-.58, .1, .62)] + [Vector((x, y, z)) for z in (1.72, 1.3) for x in (-2.6, -1.6, -1.0, -.4, .3, .9, 1.9) for y in (-1.80, -2.8)] + [Vector((x, -.2, .4)) for x in (-1.5, 0, 1.6)] + [Vector((2.9, y, 1.6)) for y in (-.3, .3)]


def synlig(P, n):
    c = sum(P, Vector()) / len(P)
    for p in [c] + [c * .06 + v * .94 for v in P[:8]]:
        p = p + n * .001
        for e in OGA:
            d = e - p
            L = d.length
            if d.dot(n) > .02 * L and bvh.ray_cast(p, d / L, L - .001)[0] is None:
                return True
    return False


def bakom(P, n):
    """Tryckt mot ytterväggen, taket eller utanför rummet."""
    X, Y = inredning.XI - .0036, inredning.YI - .0036
    return any(all(g < s * p[i] < g + .006 for p in P) and s * n[i] > .5 for i, g in ((0, X), (1, Y)) for s in (1, -1))


def vand_oppna():
    """Öppna skal (lampkupor, kopplingar, hinkar) saknar säker utsida: vänd dem som spelaren mest ser bakifrån."""
    gjort = set()
    for o in alla:
        if o["atlas"] in "GC" or o.data.name in gjort:
            continue
        gjort.add(o.data.name)
        k = {}
        for p in o.data.polygons:
            for e in p.edge_keys:
                k[e] = k.get(e, 0) + 1
        if all(v == 2 for v in k.values()):
            continue
        M, fram, bak = o.matrix_world, 0, 0
        for p in o.data.polygons:
            c, n = M @ p.center, (M.to_3x3() @ p.normal).normalized()
            for e in OGA[::2]:
                d = e - c
                L = d.length
                d /= L
                s = d.dot(n)
                if abs(s) > .05 and bvh.ray_cast(c + d * .0004, d, L)[0] is None:
                    fram, bak = (fram + p.area, bak) if s > 0 else (fram, bak + p.area)
        if bak > fram:
            o.data.flip_normals()
            print("  VÄND", o.name, f"{fram:.4f} {bak:.4f}")
        elif bak > .02 * fram and bak > 0:
            print("  BLANDAD", o.name, f"{fram:.4f} {bak:.4f}")


vand_oppna()
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ATL = {}
for A in "ABC":
    D = [o for o in alla if o["atlas"] == A and not o.get("kopia")]
    V, Fc, Nn, _, vem = hopa(D)
    keep, borta = [], 0
    delat = {o.data.name for o in alla if o.get("kopia")}
    li, loops = 0, []
    for f in Fc:
        loops.append(li); li += len(f)
    for i, f in enumerate(Fc):
        P = [V[j] for j in f]
        n = (P[1] - P[0]).cross(P[-1] - P[0])
        if n.length < 1e-12:
            n = sum((Nn[loops[i] + k] for k in range(len(f))), Vector())
        n.normalize()
        gem = D[vem[i][0]].data.name in delat or D[vem[i][0]]["mat"] in ("Forklade", "Handduk", "Sallad", "Halslang", "Papper")                        # delade nät: ta bara bort det som syns dolt i alla lägen = inget
        utanfor = n.z < -.9 and max(p.z for p in P) < .156 or (P[0].z > 2.552 and n.z > .5)
        if A != "C" and not gem and (utanfor or bakom(P, n) or (dold(P, n) and not synlig(P, n))):
            borta += 1
        else:
            keep.append(i)
    me = bpy.data.meshes.new("atlas" + A)
    me.from_pydata(V, [], [Fc[i] for i in keep])
    nn = [Nn[loops[i] + k] for i in keep for k in range(len(Fc[i]))]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    mats = sorted({o["mat"] for o in D})
    for m in mats:
        me.materials.append(bpy.data.materials[m])
    me.polygons.foreach_set("material_index", [mats.index(D[vem[i][0]]["mat"]) for i in keep])
    r = me.attributes.new("rnd", "FLOAT", "CORNER")
    r.data.foreach_set("value", [D[vem[i][0]]["rnd"] for i in keep for _ in Fc[i]])
    dens, osyn = [], 0
    for i in keep:
        q = 1.0
        if D[vem[i][0]].data.name not in delat:
            P = [V[j] for j in Fc[i]]
            n = sum((Nn[loops[i] + k] for k in range(len(P))), Vector()).normalized()
            q = 1.0 if A == "C" or synlig(P, n) else .22
            osyn += q < 1
        dens.append(D[vem[i][0]]["dens"] * q)
    print("OSYNLIGA", A, osyn, f"{time.time() - t0:.0f}s", flush=True)
    ob = bpy.data.objects.new("atlas" + A, me)
    sc.collection.objects.link(ob)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    fak = np.repeat([d for i, d in zip(keep, dens) for _ in Fc[i]], 2)
    me.uv_layers[0].data.foreach_set("uv", uv * fak)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="ADD", margin=.0009 if S >= 4096 else .002, shape_method="CONVEX")
    bpy.ops.object.mode_set(mode="OBJECT")
    me.normals_split_custom_set(nn)
    me.update()
    me.uv_layers[0].data.foreach_get("uv", uv)
    U = uv.reshape(-1, 2)
    yta = uvy = 0
    for p in me.polygons:
        q = U[list(p.loop_indices)]
        uvy += abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
        yta += p.area
    ym = {}
    for p, i in zip(me.polygons, keep):
        k = D[vem[i][0]]["mat"]
        q = U[list(p.loop_indices)]
        ym[k] = ym.get(k, 0) + abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
    print("  yta i atlasen:", ", ".join(f"{k} {v:.1%}" for k, v in sorted(ym.items(), key=lambda t: -t[1])[:14]))
    print(f"ATLAS {A}: {len(D)} delar, {len(keep)} ytor, {borta} dolda borta, {yta:.1f} m2, fyllnad {uvy:.0%}, {S * math.sqrt(uvy / yta):.0f} px/m, {time.time() - t0:.0f}s", flush=True)
    ATL[A] = dict(ob=ob, D=D, V=V, Fc=Fc, vem=vem, keep=keep, U=U, nn=nn)

if LAGE_ == "uv":
    sys.exit()
# ------------------------------------------------------------------ baka: originalen göms, kopiorna står kvar som skuggare
for A in ATL:
    for o in ATL[A]["D"]:
        o.hide_render = True
for o in alla:
    if o["mat"] == "Glas" or o.get("kopia"):              # kopiorna delar originalets textur: skuggar de det blir hela stapeln svart i spelet
        o.hide_render = True
sc.render.bake.margin = 10
sc.render.bake.margin_type = "EXTEND"
sc.render.bake.use_clear = True
sc.cycles.use_denoising = False
img = bpy.data.images.new("bak", S, S, float_buffer=True, alpha=False, is_data=True)


def baka(ob, vad, prov):
    for m in ob.data.materials:
        nt = m.node_tree
        i = nt.nodes.get("BAK") or nt.nodes.new("ShaderNodeTexImage")
        i.name, i.image = "BAK", img
        nt.nodes.active = i
        kit.baklage(m, {"NORMAL": "BSDF", "AO": "BSDF"}.get(vad, vad))
    sc.cycles.samples = prov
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
    c = baka(q["ob"], "Base Color", 24)
    r = baka(q["ob"], "Roughness", 16)[..., 0]
    m = baka(q["ob"], "Metallic", 12)[..., 0]
    n = baka(q["ob"], "NORMAL", 12)
    ao = baka(q["ob"], "AO", 48)[..., 0]
    srgb = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.clip(v, 1e-6, 1) ** (1 / 2.4) - .055)
    ut = lambda *k: (np.clip(np.dstack(k), 0, 1) * 255 + .5).astype(np.uint8)
    c = c * (.72 + .28 * ao[..., None])                             # lite kontaktskugga i färgen, resten ligger i AO-kanalen
    np.save(UT / f"Inred{A}_BCR.npy", ut(srgb(c), r))
    np.save(UT / f"Inred{A}_NMO.npy", ut(n[..., 0], n[..., 1], m, ao))

# ------------------------------------------------------------------ spara nätet: per yta punkter, uv, normaler, material, nivå
P_, U_, N_, M_, L_, S_ = [], [], [], [], [], []


def lagg(P, uv, n, mat, niva):
    P_.extend(tuple(p) for p in P); U_.extend(uv); N_.extend(tuple(x) for x in n); M_.append(mat); L_.append(niva); S_.append(len(P))


karta = {}
for A, q in ATL.items():
    li = 0
    for i in q["keep"]:
        k, yi = q["vem"][i]
        f = q["Fc"][i]
        o = q["D"][k]
        uv = [tuple(q["U"][li + j]) for j in range(len(f))]
        lagg([q["V"][j] for j in f], uv, q["nn"][li:li + len(f)], "Inred" + A, o["niva"])
        karta.setdefault(o.data.name, {})[yi] = uv
        li += len(f)
for o in alla:
    if o["atlas"] == "G":
        P, ut = nat(o)
        for f, n, uv in ut:
            lagg([P[j] for j in f], uv, n, {"Grafik": "InredGrafik", "Ljus": "InredLjus", "Glas": "Glas"}[o["mat"]], o["niva"])
    elif o.get("kopia"):
        P, ut = nat(o)
        for yi, (f, n, _) in enumerate(ut):
            if yi in karta[o.data.name]:
                lagg([P[j] for j in f], karta[o.data.name][yi], n, "Inred" + o["atlas"], o["niva"])
np.savez_compressed(UT / "inredning.npz", P=np.array(P_, np.float32), U=np.array(U_, np.float32), N=np.array(N_, np.float32), M=np.array(M_), L=np.array(L_, np.int8), S=np.array(S_, np.int16), KOL=np.array(KOL, np.float32))
print("SPARAT ytor", len(S_), "tri", sum(s - 2 for s in S_), "tri niva1+", sum(s - 2 for s, l in zip(S_, L_) if l >= 1), "niva2", sum(s - 2 for s, l in zip(S_, L_) if l >= 2), f"{time.time() - t0:.0f}s")
print("BAKA OK")
