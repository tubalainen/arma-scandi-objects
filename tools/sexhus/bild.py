"""Snabba förhandsbilder i Blender (Workbench-motorn, inga ljusberäkningar) av modellerna, för egen granskning."""
import math, os
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(HERE, "..", "..", ".tmp", "sexhus")
COL = {"TegelGul": (.72, .52, .27), "TegelBrun": (.30, .19, .13), "TegelRod": (.45, .16, .10), "PutsLjus": (.72, .68, .58), "PanelRod": (.36, .08, .06), "PanelBrun": (.22, .14, .09), "KakelVit": (.75, .75, .72), "Trapanel": (.55, .38, .22),
       "TakPlat": (.12, .12, .13), "TakSkiffer": (.14, .15, .17), "TakTegel": (.50, .20, .12), "TakPapp": (.08, .08, .08), "Sockel": (.38, .38, .36), "Betong": (.5, .5, .48), "Vit": (.85, .85, .83), "Mork": (.05, .05, .06), "Stal": (.5, .52, .54),
       "Gron": (0, .20, .11), "Rod": (.55, .04, .06), "Teal": (.10, .38, .36), "PolisBla": (.03, .10, .32), "PolisSvart": (.05, .06, .08), "PolisMarin": (.03, .06, .16), "PlatBla": (0, .16, .42), "Orange": (.85, .25, .04)}


def run(objs, ut):
    os.makedirs(ut, exist_ok=True); sc = bpy.context.scene
    for m in bpy.data.materials:
        k = m.name.replace("SO_Hus6_", "").replace("INT_", ""); f = os.path.join(TMP, "png", m.name + ".png"); m.use_nodes = True
        if os.path.exists(f):
            t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(f)); m.node_tree.nodes.active = t
        else:
            m.diffuse_color = (*COL.get(k, (.6, .58, .52)), 1)
    for o in sc.objects:
        o.hide_render = True
    sc.render.engine = "BLENDER_WORKBENCH"; s = sc.display.shading; s.light = "STUDIO"; s.color_type = "TEXTURE"; s.show_cavity = True; s.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 1000, 560; sc.render.film_transparent = False
    cam = bpy.data.objects.new("k", bpy.data.cameras.new("k")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 28
    for n, o in objs.items():
        o.hide_render = False; bb = [Vector(c) for c in o.bound_box]; lo = Vector([min(c[k] for c in bb) for k in range(3)]); hi = Vector([max(c[k] for c in bb) for k in range(3)]); m = (lo + hi) / 2; r = (hi - lo).length
        hus = r > 15; vyer = (("fram", (-.45, -1, .28)), ("bak", (.6, 1, .5))) if hus and "Ruin" not in n else (("snett", (-.55, -1 if hus or "Skylt" in n else 1, .45)),)
        for vn, d in vyer:
            d = Vector(d).normalized(); cam.location = m + d * r * (.85 if hus else 1.25); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); cam.data.clip_end = 500
            sc.render.filepath = os.path.join(os.path.abspath(ut), f"{n}_{vn}.png"); bpy.ops.render.render(write_still=True)
        o.hide_render = True
