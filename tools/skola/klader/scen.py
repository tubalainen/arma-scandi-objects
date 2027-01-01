r"""Högupplösta plagg och väskor ur simuleringen, för provbilder och för bakning. Läses in av provbild.py och baka.py (i Blender)."""
import bpy, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
SKALA, TJOCK = 1100., {}                                                                # pixlar per meter i målningen; egna tygtjocklekar (förskolans barnplagg sätter sina)
PX = {"Ryggsack": 1500., "Ryggsack2": 1500., "Pennfodral": 1500., "Gympapase": 1500.}


def bild(p, data=False):
    i = bpy.data.images.load(str(Path(p).resolve()), check_existing=True); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i


def material(M, n, foder=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; T, K = m.node_tree.nodes, m.node_tree.links; b = T["Principled BSDF"]
    if foder: b.inputs["Base Color"].default_value = (*foder, 1); b.inputs["Roughness"].default_value = .8; return m
    f, r, h = (T.new("ShaderNodeTexImage") for _ in range(3)); f.image, r.image, h.image = bild(M / f"{n}_farg.png"), bild(M / f"{n}_matt.png", 1), bild(M / f"{n}_fin.png", 1); bu = T.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 1; bu.inputs["Distance"].default_value = 72.8 / PX.get(n, SKALA)
    K.new(f.outputs[0], b.inputs["Base Color"]), K.new(r.outputs[0], b.inputs["Roughness"]), K.new(h.outputs[0], bu.inputs["Height"]), K.new(bu.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = .35; b.inputs["Sheen Weight"].default_value = .12 if n in ("Ullrock", "Huvtroja") else 0; return m


def slata_kant(V, T, varv=14):
    """Fållar, muddar och framkanter är dubbelvikta och hackar inte: jämna kantlinjen längs med sig själv och låt tyget närmast följa med."""
    E = {}
    for f in T:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): E.setdefault((min(a, b), max(a, b)), []).append(1)
    K = np.array([e for e, n in E.items() if len(n) == 1])
    if not len(K): return V
    W = V.copy(); n = np.zeros(len(V)); np.add.at(n, K.reshape(-1), 1)
    for i in range(varv): s = np.zeros_like(W); np.add.at(s, K[:, 0], W[K[:, 1]]); np.add.at(s, K[:, 1], W[K[:, 0]]); m = n == 2; W[m] = W[m] * (1 - (l := .55 if i % 2 == 0 else -.50)) + s[m] / 2 * l          # växelvis, så att kanten inte krymper
    A = np.array(list(E)); D = W - V; k = n > 0; vikt = k.astype(float)
    for _ in range(3): s, c = np.zeros_like(D), np.zeros(len(V)); [(np.add.at(s, A[:, i], D[A[:, 1 - i]]), np.add.at(c, A[:, i], 1)) for i in (0, 1)]; D = np.where(k[:, None], W - V, s / np.maximum(c, 1)[:, None] * .8)
    return V + D


def vand_ut(me):
    """Väskans delar ska alla vara vända utåt, annars syns de inte i spelet: gör varje sammanhängande del enhetlig och vänd den från väskans mitt."""
    import bmesh
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); b.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(b, faces=b.faces); C = sum((v.co for v in b.verts), b.verts[0].co * 0) / len(b.verts); sett, vand = set(), []
    for f0 in b.faces:
        if f0 in sett: continue
        O, ko = [], [f0]; sett.add(f0)
        while ko:
            f = ko.pop(); O.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in sett: sett.add(g); ko.append(g)
        if sum(f.calc_area() * f.normal.dot(f.calc_center_median() - C) for f in O) < 0: vand += O
    bmesh.ops.reverse_faces(b, faces=vand); print("DELAR vända", len(vand), "av", len(b.faces)); b.to_mesh(me); b.free()


def plagg(M, n, x=0, foder=(.045, .043, .042), niva=2, tjock=None, sim=None):
    d = np.load(M / f"{n}.npz"); V = np.load(M / f"{sim or n}_sim.npz")["V"]; T = d["T"]; V = slata_kant(V, T) if n not in PX else V; U = np.load(M / f"{n}_uv.npy"); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); u = me.uv_layers.new(name="yta"); u.data.foreach_set("uv", U.reshape(-1)); vand_ut(me) if n in PX else None; me.polygons.foreach_set("use_smooth", [True] * len(T)); me.materials.append(material(M, n)); me.materials.append(material(M, n + "_foder", foder)); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.location.x = x
    s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = niva; s.uv_smooth = "NONE"; t = bpy.data.textures.new(n, "IMAGE"); t.image = bild(M / f"{n}_grov.png", 1); q = o.modifiers.new("d", "DISPLACE"); q.texture = t; q.texture_coords = "UV"; q.mid_level = .5; q.strength = 72.8 / PX.get(n, SKALA)
    if n not in PX: k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = tjock or {"Ullrock": .004, **TJOCK}.get(n, .0025); k.offset = -1; k.material_offset = 1
    return o, V, json.loads(str(d["G"]))


def ror(P, r, farg, matt=.6, metall=0.):
    c = bpy.data.curves.new("r", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new("BEZIER"); s.bezier_points.add(len(P) - 1)
    for b, p in zip(s.bezier_points, P): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = bpy.data.objects.new("r", c); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("r"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*farg, 1); b.inputs["Roughness"].default_value = matt; b.inputs["Metallic"].default_value = metall; c.materials.append(m); return o


def gpu():
    bpy.ops.preferences.addon_enable(module="cycles"); p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; return sc
