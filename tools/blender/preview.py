"""Snabb förhandsbild av en FBX (workbench-motor): blender -b --factory-startup --python preview.py -- in.fbx ut_prefix"""
import math
import sys

import bpy

a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[0])
COL = {"Facade": (0.93, 0.82, 0.55), "Plinth": (0.5, 0.5, 0.5), "Trim": (0.95, 0.95, 0.95), "Roof": (0.35, 0.2, 0.17),
       "IntWall": (0.85, 0.85, 0.8), "Floor": (0.6, 0.45, 0.3), "Stair": (0.4, 0.4, 0.45), "Rail": (0.3, 0.35, 0.4)}
for m in bpy.data.materials:
    for k, c in COL.items():
        if k in m.name:
            m.diffuse_color = (*c, 1)
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.name != a[2] if len(a) > 2 else ob.name != "Lamell_LOD0":
        ob.hide_render = True
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.color_type = "MATERIAL"
sc.display.shading.light = "STUDIO"
sc.render.resolution_x, sc.render.resolution_y = 1200, 700
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
world = bpy.data.worlds.new("w"); sc.world = world
views = {"syd": (12, -30, 8), "nord": (-14, 30, 10), "snitt": (0, -3, 30)}
for name, loc in views.items():
    cam.location = loc
    d = [-v for v in loc]
    d[2] += 5
    import mathutils
    cam.rotation_euler = mathutils.Vector(d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{a[1]}_{name}.png"
    bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
