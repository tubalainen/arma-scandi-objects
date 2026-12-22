"""Förhandsbild av en liten FBX: blender -b --factory-startup --python preview_small.py -- in.fbx ut_prefix objekt"""
import sys

import bpy
import mathutils

a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[0])
COL = {"Wood": (0.45, 0.1, 0.07), "Trim": (0.95, 0.95, 0.95), "Roof": (0.15, 0.15, 0.15), "Slab": (0.6, 0.6, 0.58)}
for m in bpy.data.materials:
    for k, c in COL.items():
        if k in m.name:
            m.diffuse_color = (*c, 1)
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.name != a[2]:
        ob.hide_render = True
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "MATERIAL"
sc.display.shading.light = "STUDIO"
sc.render.resolution_x, sc.render.resolution_y = 900, 600
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
# Blender: x, y = Enfusion z (norr), z = upp. Infarten är söder (Blender -y).
for name, loc in {"infart": (5, -9, 3), "bak": (-6, 8, 4), "under": (0.5, -1.5, 1.6)}.items():
    cam.location = loc
    tgt = mathutils.Vector((0, 0, 1.4)) if name != "under" else mathutils.Vector((0, 3, 2.5))
    cam.rotation_euler = (tgt - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{a[1]}_{name}.png"
    bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
