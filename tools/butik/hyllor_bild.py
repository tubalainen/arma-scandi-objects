"""Förhandsbilder av butiksinredningen i Blender: delarna på sina platser ur layout.json i ett enkelt rum. Anropas av hyllor.py --render."""
import json, math, os, sys
import bpy
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, "..", "..", ".tmp", "butik")
COL = {"Vit": (.8, .8, .78), "Mork": (.03, .03, .035), "Gron": (.02, .1, .05), "Rod": (.42, .02, .025), "Hylla": (.72, .72, .69), "Tra": (.45, .3, .17), "Stal": (.45, .47, .48)}
BILD = {"Varor": "stage/SO_Butik_Varor.png", "Skylt": "SO_Butik_Skylt.png", "Reklam": "SO_Butik_Reklam.png"}
SH = {"bananer": ((8.95, 1.75, -4.9), (10.3, 1.0, -5.0)), "frys": ((8.1, 1.7, .35), (7.6, .75, 2.2)), "frysnara": ((9.1, 1.55, 1.05), (9.0, .75, 2.1)), "gang": ((-2.3, 1.7, -3.5), (-9, 1.0, -3.4)), "gondolB": ((-4.6, 1.6, -3.55), (-5.4, .95, -2.5)), "gondolC": ((-5, 1.6, -1.25), (-5.9, .95, -.3)), "torr": ((-5, 1.6, -3.5), (-5.8, .95, -4.6)),
      "mejeri": ((.9, 1.65, .75), (-1.2, .95, 2.6)), "frukt": ((8.6, 1.7, -2.2), (10.2, .8, -3.6)), "kassa": ((1.6, 1.75, -1.6), (2.9, .9, -4.2)), "brod": ((3.4, 1.65, 1.0), (4.8, 1.05, 2.8)),
      "dricka": ((2.4, 1.6, 1.0), (1.8, .8, -.2)), "kiosk": ((4.1, 1.6, -3.3), (4.95, 1.3, -3.95)), "gavlar": ((.6, 1.7, -1.9), (-4, .9, -2.6)), "vagg": ((-8.6, 1.65, -3.2), (-10.6, 1.0, -4.1))}


def run(out):
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True); sc = bpy.context.scene
    for m in bpy.data.materials:
        k = m.name.replace("SO_Butik_", ""); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Roughness"].default_value = .5
        if k in COL:
            b.inputs["Base Color"].default_value = (*COL[k], 1)
        elif k in BILD:
            t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(os.path.join(TMP, BILD[k])), check_existing=True)
            m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])

    def mtl(n, c):
        m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1); return m
    for n, v, c in (("golv", [(-10.7, -6.7, .16), (10.7, -6.7, .16), (10.7, 2.84, .16), (-10.7, 2.84, .16)], (.33, .33, .32)), ("tak", [(-10.7, -6.7, 3.76), (10.7, -6.7, 3.76), (10.7, 2.84, 3.76), (-10.7, 2.84, 3.76)], (.75, .74, .7)),
                    ("n", [(-10.7, 2.84, .16), (10.7, 2.84, .16), (10.7, 2.84, 3.76), (-10.7, 2.84, 3.76)], (.75, .74, .7)), ("v", [(-10.7, -6.7, .16), (-10.7, 2.84, .16), (-10.7, 2.84, 3.76), (-10.7, -6.7, 3.76)], (.75, .74, .7)),
                    ("o", [(10.7, -6.7, .16), (10.7, 2.84, .16), (10.7, 2.84, 3.76), (10.7, -6.7, 3.76)], (.75, .74, .7)), ("s", [(-10.7, -6.7, .16), (10.7, -6.7, .16), (10.7, -6.7, 3.76), (-10.7, -6.7, 3.76)], (.75, .74, .7))):
        me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)]); me.materials.append(mtl(n, c)); sc.collection.objects.link(bpy.data.objects.new(n, me))
    fz = os.path.join(TMP, "frys", "frys.npz")                              # spelets kyldisk (utan glas), bara här i förhandsbilden
    if os.path.exists(fz):
        import numpy as np
        D = np.load(fz); me = bpy.data.meshes.new("disk"); me.from_pydata([(a, c, b) for a, b, c in D["P"].tolist()], [], D["I"].tolist()); me.materials.append(mtl("disk", (.75, .68, .5)))
        bpy.data.objects.new("VISA_CoolingBoxShop_01", me)
    lay = json.load(open(os.path.join(HERE, "layout.json"), encoding="utf-8"))
    if not any(q["item"] == "SO_Butik_Frysvaror" for q in lay):
        lay += [dict(q, item="SO_Butik_Frysvaror") for q in lay if q["item"] == "CoolingBoxShop_01"]
    for q in lay:
        k = bpy.data.objects.get("VISA_" + q["item"])
        if k:
            o = bpy.data.objects.new("i", k.data); sc.collection.objects.link(o); p = q["pos"]
            o.matrix_world = Matrix.Translation((p[0], p[2], p[1])) @ Matrix.Rotation(-math.radians(q["yaw"]), 4, "Z")
    for x in (-9, -6, -3, 0, 3, 6, 9):
        for z in (-5.7, -3.4, -1.3, 1.2):
            l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy = 26; l.data.shape = "RECTANGLE"; l.data.size = 1.2; l.data.size_y = .3; l.location = (x, z, 3.6); sc.collection.objects.link(l)
    sc.world = bpy.data.worlds.new("w")
    sc.cycles.samples = 12; sc.cycles.use_denoising = True; sys.path.insert(0, os.path.join(HERE, "..", "miljo")); import grafik; grafik.grafikkort(sc); sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1200, 750
    cam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 24; cam.data.clip_start = .05
    want = os.environ.get("SO_SHOTS", "").split(",") if os.environ.get("SO_SHOTS") else SH
    for n in want:
        a, b = SH[n]; A, C = Vector((a[0], a[2], a[1])), Vector((b[0], b[2], b[1]))
        cam.location = A; cam.rotation_euler = (C - A).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(out, n + ".png"); bpy.ops.render.render(write_still=True)
    print("BILDER", out)
