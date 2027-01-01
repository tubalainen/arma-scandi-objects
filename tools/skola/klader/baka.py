r"""blender --python tools\skola\klader\baka.py -- <mapp> <plagg[@stol],...>     ur simuleringen: lågupplösta nät (3 LOD) och normaler/skuggning bakade i mönstrets UV
-> <plagg>_bak.npz (nx, ny, ao; 2048) och <plagg>_nat.npz. Ingen strålgissning mellan näten: båda bakas i samma UV och jämförs punkt för punkt, så veck som ligger tätt aldrig blandas ihop."""
import bpy, json, sys, time
from pathlib import Path
import numpy as np
from mathutils import kdtree
sys.path.insert(0, str(Path(__file__).parent)); import scen as S  # noqa: E402
A = sys.argv[sys.argv.index("--") + 1:]; M = Path(A[0]); R = 2048
TRI = {"Ryggsack": (2600, 1100, 380), "Ryggsack2": (2600, 1100, 380), "Pennfodral": (420, 180, 60), "Gympapase": (1000, 420, 150), **getattr(S, "TRI", {})}


def bild_ut(img): a = np.empty(R * R * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(R, R, 4)[::-1, :, :3].copy()


def kantskydd(o):
    """Fållar, muddar och framkanter syns som silhuett: där får decimeringen ta minst."""
    me = o.data; K = {}
    for f in me.polygons:
        for e in f.edge_keys: K[e] = K.get(e, 0) + 1
    fria = {i for e, n in K.items() if n == 1 for i in e}; g = o.vertex_groups.new(name="kant"); g.add([v.index for v in me.vertices if v.index not in fria], 1., "REPLACE"), g.add(sorted(fria), .04, "REPLACE")


for helt in A[1].split(","):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = S.gpu(); sc.cycles.use_denoising = False; namn = helt.partition("@")[0]; vaska = namn in S.PX; sc.world = bpy.data.worlds.new("w"); sc.world.light_settings.distance = .12
    hog, V, G = S.plagg(M, namn, sim=helt); [hog.modifiers.remove(m) for m in list(hog.modifiers) if m.type == "SOLIDIFY"]
    img = bpy.data.images.new("bak", R, R, float_buffer=True, alpha=False, is_data=True); b = sc.render.bake; b.margin, b.use_clear, b.normal_space = 6, True, "OBJECT"

    def baka(o, typ, prov, attr=None):
        for m in o.data.materials:
            T, K = m.node_tree.nodes, m.node_tree.links
            if attr:
                T.clear(); a, e, u = T.new("ShaderNodeAttribute"), T.new("ShaderNodeEmission"), T.new("ShaderNodeOutputMaterial"); a.attribute_name = attr; K.new(a.outputs["Vector"], e.inputs[0]); K.new(e.outputs[0], u.inputs[0])
            i = T.get("BAK") or T.new("ShaderNodeTexImage"); i.name, i.image = "BAK", img; T.active = i
        sc.cycles.samples = prov
        for q in sc.objects: q.select_set(q is o); q.hide_render = q is not o
        bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type=typ); return bild_ut(img)
    NH, AO = baka(hog, "NORMAL", 4) * 2 - 1, baka(hog, "AO", 96)[..., 0]
    ut = {}
    for lod, mal in enumerate(TRI.get(namn, (3300, 1150, 340))):
        lag = hog.copy(); lag.data = hog.data.copy(); sc.collection.objects.link(lag); lag.modifiers["s"].levels = 1; kantskydd(lag) if not vaska and lod < 2 else None; q = lag.modifiers.new("dec", "DECIMATE"); q.use_collapse_triangulate = True; q.vertex_group = "kant" if "kant" in lag.vertex_groups else ""; q.vertex_group_factor = (6., 4., 0)[lod]; dg = bpy.context.evaluated_depsgraph_get(); n = len(lag.evaluated_get(dg).data.loop_triangles) or len(lag.evaluated_get(dg).data.polygons) * 2; q.ratio = mal / max(n, 1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(lag.evaluated_get(dg)); bpy.data.objects.remove(lag); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        P = np.array([v.co for v in me.vertices]); F = np.array([p.vertices[:] for p in me.polygons]); Li = np.array([p.loop_indices[:] for p in me.polygons]); U = np.array([d.uv for d in me.uv_layers["yta"].data])[Li]; N = np.array([n.vector for n in me.corner_normals])[Li]
        if lod == 0:                                                                             # bakas mot det lågupplösta nätets egna tangenter (samma beräkning som spelet)
            me.calc_tangents(uvmap="yta"); TG, BS = np.array([l.tangent for l in me.loops]), np.array([l.bitangent_sign for l in me.loops]); NL = np.array([l.normal for l in me.loops]); BT = np.cross(NL, TG) * BS[:, None]; me.free_tangents()
            for a, d in (("a_t", TG), ("a_b", BT), ("a_n", NL)): at = me.attributes.new(a, "FLOAT_VECTOR", "CORNER"); at.data.foreach_set("vector", (d * .5 + .5).astype("f4").reshape(-1))
            lo = bpy.data.objects.new("lag", me); sc.collection.objects.link(lo); me.materials.clear(); m = bpy.data.materials.new("e"); m.use_nodes = True; me.materials.append(m); t, bt, nn = (baka(lo, "EMIT", 1, a) * 2 - 1 for a in ("a_t", "a_b", "a_n")); X = np.stack([(NH * k).sum(-1) for k in (t, bt, nn)], -1); X /= np.maximum(np.linalg.norm(X, axis=-1, keepdims=True), 1e-6); X[..., 2] = np.maximum(X[..., 2], .15); X /= np.linalg.norm(X, axis=-1, keepdims=True); tackt = np.abs(nn).sum(-1) > .3; X[~tackt] = (0, 0, 1); np.savez_compressed(M / f"{helt}_bak.npz", n=(X[..., :2] * .5 + .5).astype("f4"), ao=AO.astype("f4"), t=tackt)
        # insidan: fodrat där man ser in (vid öppning, fåll, mudd och i luvan) och en kant som ger tjocklek
        I = np.zeros((0, 3, 3)), np.zeros((0, 3, 2)), np.zeros((0, 3, 3))
        if not vaska and lod < 2:
            E = {}
            for f in F:
                for a, c in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): E.setdefault((min(a, c), max(a, c)), []).append((a, c))
            kant = [e[0] for e in E.values() if len(e) == 1]; kv = sorted({i for e in kant for i in e}); kd = kdtree.KDTree(len(kv)); [kd.insert(P[i], k) for k, i in enumerate(kv)]; kd.balance(); av = np.array([kd.find(p)[2] for p in P]); VN = np.zeros_like(P); np.add.at(VN, F.reshape(-1), N.reshape(-1, 3)); VN /= np.maximum(np.linalg.norm(VN, axis=1), 1e-9)[:, None]; tj = {"Tackjacka": .005, "Ullrock": .005, **S.TJOCK}.get(namn, .0035); Q = P - VN * tj; luva = U[:, :, 1].mean(1) < 1 - 1640 / 2048; v = av[F].min(1) < np.where(luva, .22, .075); fi = F[v][:, ::-1]; I = [Q[fi]], [np.full((len(fi), 3, 2), -1.)], [-VN[fi]]
            for a, c in kant: I[0].append(np.array([[P[c], P[a], Q[a]], [P[c], Q[a], Q[c]]])); n_ = np.cross(P[a] - P[c], Q[a] - P[c]); n_ /= max(np.linalg.norm(n_), 1e-9); I[2].append(np.broadcast_to(n_, (2, 3, 3))); I[1].append(np.full((2, 3, 2), -1.))
            I = [np.concatenate(k) for k in I]
        ut.update({f"P{lod}": np.concatenate([P[F], I[0]]).astype("f4"), f"U{lod}": np.concatenate([U, I[1]]).astype("f4"), f"N{lod}": np.concatenate([N, I[2]]).astype("f4")})
    np.savez_compressed(M / f"{helt}_nat.npz", **ut, hank=V[G["hank"]].mean(0) if G["hank"] else [0, 0, 0]); print("BAKAT", helt, [len(ut[f"P{k}"]) for k in range(3)], "trianglar", round(time.time() - t0), "s", flush=True)
