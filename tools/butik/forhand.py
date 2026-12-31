"""Förhandsbilder i Blender (Workbench-material): byggnaden, inredningen ur layout.json, vanilla-möbler som grå lådor."""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, "..", "..", ".tmp", "butik")
COL = {"Tegel": (.62, .42, .24), "Sockel": (.4, .4, .38), "Vit": (.85, .85, .85), "Tak": (.08, .08, .09), "Innervagg": (.8, .79, .74), "Golv": (.6, .58, .54),
       "Betong": (.45, .45, .44), "Mork": (.03, .03, .035), "Panel": (.8, .8, .77), "Gron": (.02, .1, .05), "Rod": (.42, .02, .025), "Hylla": (.75, .75, .72), "Tra": (.45, .3, .17), "Stal": (.4, .42, .43)}


def run(objs, out, info):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    for m in bpy.data.materials:
        k = m.name.replace("SO_Butik_", "")
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        if k in COL:
            b.inputs["Base Color"].default_value = (*COL[k], 1)
        elif k in ("Varor", "Skylt", "Reklam"):
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.abspath(os.path.join(TMP, m.name + ".png")))
            m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    sc = bpy.context.scene
    keep = []
    house = objs["SO_Lanthandel_01"]
    for o in list(sc.objects):
        o.hide_render = True
    grey = bpy.data.materials.new("gra"); grey.use_nodes = True
    grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.25, .33, .45, 1)

    def inst(mesh, pos, yaw):
        o = bpy.data.objects.new("i", mesh); sc.collection.objects.link(o)
        # Enfusion-yaw (medurs sett uppifrån, x öst, z nord) i Blenders (x, y=z): rotation -yaw kring z
        o.matrix_world = Matrix.Translation((pos[0], pos[2], pos[1])) @ Matrix.Rotation(-math.radians(yaw), 4, "Z")
        keep.append(o)
    inst(house.data, (0, 0, 0), 0)
    for q in json.load(open(os.path.join(HERE, "layout.json"), encoding="utf-8")):
        if q["item"] in objs:
            inst(objs[q["item"]].data, q["pos"], q["yaw"])
        else:
            x0, y0, z0, x1, y1, z1 = q["b"]
            me = bpy.data.meshes.new("b")
            v = [(x, z, y) for y in (y0, y1) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
            me.from_pydata(v, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
            me.materials.append(grey)
            inst(me, q["pos"], q["yaw"])
    me = bpy.data.meshes.new("mark"); me.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("mark"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.12, .2, .07, 1); me.materials.append(gm)
    inst(me, (0, 0, 0), 0)
    inst(objs["SO_Lanthandel_01_Ruin"].data, (45, 0, 0), 0)
    sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.7, .8, 1, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .8
    s = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN")); s.data.energy = 3; s.rotation_euler = (.8, .25, .5); sc.collection.objects.link(s)
    for x in (-8, -3, 2, 7):
        for z in (-4, 0, 4.8):
            l = bpy.data.objects.new("l", bpy.data.lights.new("l", "POINT")); l.data.energy = 90; l.data.shadow_soft_size = .5
            l.location = (x, z, 3.3); sc.collection.objects.link(l)
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sys.path.insert(0, os.path.join(HERE, "..", "miljo")); import grafik; grafik.grafikkort(sc)  # noqa: E401,E702
    sc.render.resolution_x, sc.render.resolution_y = 1100, 620
    cam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 22
    SH = {"1_fram": ((-3, 2.2, -21), (1, 2.3, 0)), "2_snett": ((17, 5, -17), (2, 2, 0)), "3_bak": ((-15, 5, 17), (0, 2, 3)), "4_in": ((5.6, 1.85, -6.3), (6.2, 1.5, 2)),
          "5_kassa": ((1.4, 2.2, 1.2), (1.6, 1.2, -5)), "6_oversikt": ((9.9, 3.2, 1.4), (-3, .9, -4)), "7_mejeri": ((1.5, 1.8, .7), (-1.5, 1.1, 2.8)),
          "8_gang": ((-2.2, 1.75, -3.5), (-9, 1.0, -3.3)), "9_personal": ((1.6, 2.2, 6.3), (6, 1, 3.5)), "10_ruin": ((60, 7, -17), (45, .5, 0)), "12_gavlar": ((1.2, 1.8, -2.3), (-5, 1.3, -2.4)), "13_brod": ((3.2, 1.8, -2.2), (3.6, 2.1, 3)), "14_vastvagg": ((-3.4, 1.9, -5.7), (-10.7, 2.1, -2.0)), "11_vast": ((-20, 3, -9), (-8, 2, 0))}
    want = os.environ.get("SO_SHOTS", "").split(",") if os.environ.get("SO_SHOTS") else SH
    for n in SH:
        if n not in want:
            continue
        a, b = SH[n]
        A, Bb = Vector((a[0], a[2], a[1])), Vector((b[0], b[2], b[1]))
        cam.location = A; cam.rotation_euler = (Bb - A).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, n + ".png"); bpy.ops.render.render(write_still=True)
    print("BILDER", out)
