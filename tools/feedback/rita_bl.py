"""Blender-delen av rita.py"""
import json, sys, math
import bpy, numpy as np
from mathutils import Vector
j = json.load(open(sys.argv[sys.argv.index("--") + 1])); d = np.load(j["npz"])
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
me = bpy.data.meshes.new("m"); p, f = d["p"], d["f"][:, ::-1]; me.vertices.add(len(p)); me.vertices.foreach_set("co", p.astype("f4").ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype("i4").ravel())
me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype="i4")); me.polygons.foreach_set("loop_total", np.full(len(f), 3, "i4"))
for c in d["farg"]:
    m = bpy.data.materials.new("x"); m.diffuse_color = (*c, 1); me.materials.append(m)
me.polygons.foreach_set("material_index", d["c"].astype("i4")); me.update(calc_edges=True)
sc = bpy.context.scene; sc.collection.objects.link(bpy.data.objects.new("m", me))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; sw = lambda v: Vector((v[0], v[2], v[1])); cam.location = sw(j["kam"]); cam.rotation_euler = (sw(j["mot"]) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.angle = math.radians(j["fov"]); cam.data.clip_start = .03; r = sc.render; r.engine = "BLENDER_WORKBENCH"; r.resolution_x, r.resolution_y = j["bild"]; r.filepath = j["ut"]
s = sc.display.shading; s.light = "STUDIO"; s.color_type = "MATERIAL"; s.show_cavity = True; s.cavity_type = "BOTH"; s.show_shadows = False; sc.display.render_aa = "8"; sc.view_settings.view_transform = "Standard"
sc.world = bpy.data.worlds.new("w"); sc.world.color = (.35, .4, .45); bpy.ops.render.render(write_still=True)
