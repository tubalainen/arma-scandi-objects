"""Förhandsbilder av stationen: blender -b <s.blend> --python preview.py -- <ut_prefix> [möbler.json] [vyer,med,komma]"""
import json, sys
import bpy, mathutils
a = sys.argv[sys.argv.index("--") + 1:]
COL = {"Panel": (.80, .58, .22), "Trim": (.95, .94, .9), "Plinth": (.45, .45, .45), "Roof": (.55, .2, .12), "IntWall": (.85, .85, .78), "Wainscot": (.55, .66, .55),
       "Floor": (.6, .42, .26), "Stone": (.55, .54, .52), "Tile": (.7, .82, .85), "Wood": (.5, .33, .18), "Metal": (.35, .37, .4), "Steel": (.08, .22, .15),
       "Brick": (.55, .25, .18), "Asphalt": (.18, .18, .19), "Edge": (.65, .65, .63), "Line": (1, 1, 1), "Ballast": (.4, .36, .33), "Rail": (.3, .2, .15)}
for m in bpy.data.materials:
    k = m.name.split("_")[-1]
    if k in COL:
        m.diffuse_color = (*COL[k], 1)
    if k.startswith("Grafik"):
        m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(a[0].rsplit("/", 1)[0] + "/grafik.png", check_existing=True)
        m.node_tree.nodes.active = t
sc = bpy.context.scene
boxes = []
if len(a) > 1 and a[1] != "-":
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
sh.color_type, sh.light, sh.show_shadows, sh.show_cavity = "TEXTURE", "STUDIO", True, True
sc.render.resolution_x, sc.render.resolution_y = 1500, 850
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
H = "Station_01_LOD0"
views = [("syd", H, (-17, -27, 7), (1, 0, 3.4)), ("nord", H, (-20, 27, 9), (1, 2, 3)), ("ost", H, (27, -20, 9), (6, 0, 3)),
         ("perrong", H, (-12, 7.2, 2.3), (4, 5.6, 2.2)), ("hall", H, (2.4, 3.8, 2.35), (-4.5, -3.2, 1.7)), ("hall2", H, (-4.4, -3.6, 2.35), (3, 1.6, 1.9)),
         ("trapp", H, (4.2, -4.0, 2.4), (3.6, 1.5, 2.2)), ("ovan", H, (6, 2.6, 5.9), (2.5, -.6, 4.5)), ("forv", H, (7.8, 3.8, 2.3), (5.4, -1.0, 1.5)),
         ("ruin", "Station_01_Ruin_LOD0", (-17, -27, 13), (0, 0, 1)), ("lod1", "Station_01_LOD1", (-17, -27, 7), (1, 0, 3.4)), ("lod2", "Station_01_LOD2", (-17, -27, 7), (1, 0, 3.4)),
         ("perr20", "Perrong_20m_LOD0", (-9, 8, 5), (0, -1, 1)), ("spar", "Spar_20m_LOD0", (-9, 5, 3), (-4, 0, 0)), ("stopp", "Stoppbock_LOD0", (-4, 3, 2.4), (0, 0, .6)),
         ("plan1", H, (0, 1.5, 2.2), None, 42), ("plan2", H, (0, 0, 5.3), None, 20)]
want = a[2].split(",") if len(a) > 2 else [v[0] for v in views]
for v in views:
    if v[0] not in want:
        continue
    for o in bpy.data.objects:
        if o.type == "MESH" and o not in boxes:
            o.hide_render = o.name != v[1]
    for o in boxes:
        o.hide_render = v[1] != H
    cam.location = v[2]
    cam.data.type = "ORTHO" if len(v) > 4 else "PERSP"
    cam.data.lens = 22 if v[0] in ("hall", "hall2", "trapp", "ovan", "forv", "perrong") else 40
    if len(v) > 4:
        cam.data.ortho_scale, cam.data.clip_start = v[4], 0.001
        cam.rotation_euler = (0, 0, 0)
    else:
        cam.data.clip_start = 0.05
        cam.rotation_euler = (mathutils.Vector(v[3]) - mathutils.Vector(v[2])).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{a[0]}_{v[0]}.png"
    bpy.ops.render.render(write_still=True)
