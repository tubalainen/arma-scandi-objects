"""Förhandsbilder av radhusen: blender -b <r.blend> --python preview.py -- <ut_prefix> [möbler.json]"""
import json
import sys

import bpy
import mathutils

a = sys.argv[sys.argv.index("--") + 1:]
COL = {"PanelA": (.45, .09, .07), "PanelB": (.9, .9, .87), "PanelC": (.8, .6, .25), "PanelD": (.45, .5, .52), "Plinth": (.45, .45, .45),
       "Trim": (.97, .97, .97), "Roof": (.16, .16, .18), "IntWall": (.85, .85, .8), "Floor": (.6, .42, .26), "Tile": (.6, .75, .8),
       "Deck": (.5, .36, .22), "Metal": (.25, .27, .3)}
for m in bpy.data.materials:
    for k, c in COL.items():
        if k in m.name:
            m.diffuse_color = (*c, 1)
show = {"hus": "Radhus_LOD0", "ruin": "RadhusRuin_LOD0", "lod2": "Radhus_LOD2"}
sc = bpy.context.scene
boxes = []
if len(a) > 1:
    for b in json.load(open(a[1], encoding="utf-8")):
        bpy.ops.mesh.primitive_cube_add(size=1, location=((b[0] + b[3]) / 2, (b[2] + b[5]) / 2, (b[1] + b[4]) / 2))
        o = bpy.context.object
        o.scale = (b[3] - b[0], b[5] - b[2], b[4] - b[1])
        m = bpy.data.materials.new("mob")
        m.diffuse_color = (.2, .45, .8, 1) if len(b) < 7 or not b[6] else (.9, .3, .2, 1)
        o.data.materials.append(m)
        boxes.append(o)
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.color_type, sh.light, sh.show_shadows, sh.show_cavity = "MATERIAL", "STUDIO", True, True
sc.render.resolution_x, sc.render.resolution_y = 1500, 850
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
views = [("syd", "hus", (-26, -34, 9), (0, 0, 3), None), ("nord", "hus", (26, 38, 13), (0, 0, 3), None),
         ("ruin", "ruin", (-24, -32, 16), (0, 0, 1), None), ("lod2", "lod2", (-26, -34, 9), (0, 0, 3), None),
         ("plan1", "hus", (-6.6, 0.6, 2.0), None, 24), ("plan2", "hus", (-6.6, 0.6, 5.0), None, 24)]
for name, which, loc, tgt, ortho in views:
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in boxes:
            o.hide_render = o.name != show[which]
    for o in boxes:
        o.hide_render = which != "hus"
    cam.location = loc
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale, cam.data.clip_start = ortho, 0.001
        cam.rotation_euler = (0, 0, 0)
    else:
        cam.data.clip_start = 0.1
        cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{a[0]}_{name}.png"
    bpy.ops.render.render(write_still=True)
