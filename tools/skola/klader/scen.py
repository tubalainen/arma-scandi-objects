r"""Högupplösta plagg och väskor ur simuleringen, för provbilder och för bakning. Läses in av provbild.py och baka.py (i Blender)."""
import bpy, json, math
from pathlib import Path
import numpy as np
from mathutils import Vector
PX = {"Ryggsack": 1500., "Ryggsack2": 1500., "Pennfodral": 1500., "Gympapase": 1500.}


def bild(p, data=False):
    i = bpy.data.images.load(str(Path(p).resolve()), check_existing=True); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i


def material(M, n, foder=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; T, K = m.node_tree.nodes, m.node_tree.links; b = T["Principled BSDF"]
    if foder: b.inputs["Base Color"].default_value = (*foder, 1); b.inputs["Roughness"].default_value = .8; return m
    f, r, h = (T.new("ShaderNodeTexImage") for _ in range(3)); f.image, r.image, h.image = bild(M / f"{n}_farg.png"), bild(M / f"{n}_matt.png", 1), bild(M / f"{n}_fin.png", 1); bu = T.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = 1; bu.inputs["Distance"].default_value = 72.8 / PX.get(n, 1100.)
    K.new(f.outputs[0], b.inputs["Base Color"]), K.new(r.outputs[0], b.inputs["Roughness"]), K.new(h.outputs[0], bu.inputs["Height"]), K.new(bu.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = .35; b.inputs["Sheen Weight"].default_value = .12 if n in ("Ullrock", "Huvtroja") else 0; return m


def plagg(M, n, x=0, foder=(.045, .043, .042), niva=2, tjock=None, sim=None):
    d = np.load(M / f"{n}.npz"); V = np.load(M / f"{sim or n}_sim.npz")["V"]; T = d["T"]; U = np.load(M / f"{n}_uv.npy"); me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], T.tolist()); u = me.uv_layers.new(name="yta"); u.data.foreach_set("uv", U.reshape(-1)); me.polygons.foreach_set("use_smooth", [True] * len(T)); me.materials.append(material(M, n)); me.materials.append(material(M, n + "_foder", foder)); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.location.x = x
    s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = niva; s.uv_smooth = "NONE"; t = bpy.data.textures.new(n, "IMAGE"); t.image = bild(M / f"{n}_grov.png", 1); q = o.modifiers.new("d", "DISPLACE"); q.texture = t; q.texture_coords = "UV"; q.mid_level = .5; q.strength = 72.8 / PX.get(n, 1100.)
    if n not in PX: k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = tjock or {"Ullrock": .004}.get(n, .0025); k.offset = -1; k.material_offset = 1
    return o, V, json.loads(str(d["G"]))


def ror(P, r, farg, matt=.6, metall=0.):
    c = bpy.data.curves.new("r", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new("BEZIER"); s.bezier_points.add(len(P) - 1)
    for b, p in zip(s.bezier_points, P): b.co = p; b.handle_left_type = b.handle_right_type = "AUTO"
    o = bpy.data.objects.new("r", c); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("r"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*farg, 1); b.inputs["Roughness"].default_value = matt; b.inputs["Metallic"].default_value = metall; c.materials.append(m); return o


def gpu():
    bpy.ops.preferences.addon_enable(module="cycles"); p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.use_denoising = True; return sc
