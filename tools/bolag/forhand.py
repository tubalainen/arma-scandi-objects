r"""Förhandsbild: butiken byggd som i data.py med de bakade texturerna, samma kameror som World Editor-bilderna i tools\sexhus."""
import math, sys
from pathlib import Path
import bpy, numpy as np
from mathutils import Vector
P = 1.28
PLATS = [("Vagghylla_" + n, -8.7, 1.54 - i * P, 90) for i, n in enumerate(("Rott", "Rott", "Rott", "Vitt", "Vitt", "Bubbel"))]
PLATS += [("Vagghylla_" + n, -7.6 + i * P, 2.54, 180) for i, n in enumerate(("Sprit",) * 3 + ("Ol",) * 4 + ("Alkoholfritt",) * 2)]
PLATS += [("Gondol_Vin", -6.4 + P * i, .1, 0) for i in range(4)] + [("Gondol_Ol", -6.4 + P * i, -2.1, 0) for i in range(4)]
PLATS += [("Ronddisk", .3, .1, 0), ("Flak", -6.2, -4.7, 0), ("Flak", -3.6, -4.7, 0), ("Flak", 8.05, -1.7, 90), ("Flak", 8.05, -.2, 90), ("Kassa_V", 3.2, -3.9, 0), ("Kassa_H", .4, -3.9, 0), ("Broschyrstall", 8.7, 1.45, 270)]
VY = {"hyllor": ((-1.2, 1.74, 1.8), (-.95, -.12, -.45), 72), "kassa": ((1.8, 1.74, 1.2), (.12, -.14, -1), 72), "rott": ((-7.1, 1.55, .3), (-1, -.18, -.12), 62), "narbild": ((-7.75, 1.50, .55), (-1, -.16, -.28), 50),
      "kassa_nara": ((1.75, 1.60, -3.0), (-.72, -.42, -.62), 62), "kassorska": ((-.75, 1.55, -4.35), (.55, -.42, .75), 66), "flak": ((-4.6, 1.55, -3.1), (-.62, -.32, -.75), 62), "rond": ((1.9, 1.6, 1.35), (-.8, -.38, -.62), 60),
      "sprit": ((-5.6, 1.6, 1.25), (-.35, -.14, 1), 66), "ol": ((-2.6, 1.6, 1.05), (.25, -.18, 1), 66), "bros": ((7.2, 1.5, .9), (1, -.2, .35), 58), "oversikt": ((7.8, 2.4, -5.2), (-.9, -.22, .50), 78), "golgatan": ((-7.3, 1.6, -1.05), (1, -.2, .1), 70)}


def kor(ALLA, natet, kolla, IN, UT, val, lod):
    sc = bpy.context.scene
    ladda = lambda f, srgb: (lambda i: (setattr(i, "alpha_mode", "CHANNEL_PACKED"), setattr(i.colorspace_settings, "name", "sRGB" if srgb else "Non-Color"), i)[2])(bpy.data.images.load(str(f)))
    for n in ("InredA", "InredB", "Varor", "VarorLjus"):
        m = bpy.data.materials.new("SO_Bolag_" + n); m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes["Principled BSDF"]; N = nt.nodes.new
        t = N("ShaderNodeTexImage"); t.image = ladda(IN / f"SO_Bolag_{n.replace('Ljus', '')}_BCR.tif", True)
        nt.links.new(t.outputs[1], bs.inputs["Roughness"])
        if n[0] == "V":                                       # samma dämpning som dampa.py ger grafikatlaser inomhus
            g = N("ShaderNodeMix"); g.data_type, g.blend_type = "RGBA", "MULTIPLY"; g.inputs[0].default_value, g.inputs[7].default_value = 1, (.5, .5, .5, 1)
            nt.links.new(t.outputs[0], g.inputs[6]); nt.links.new(g.outputs[2], bs.inputs["Base Color"])
            if "Ljus" in n:
                nt.links.new(t.outputs[0], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .5
        else:
            nt.links.new(t.outputs[0], bs.inputs["Base Color"])
            k = N("ShaderNodeTexImage"); k.image = ladda(IN / f"SO_Bolag_{n}_NMO.tif", False)
            q, c, nm = N("ShaderNodeSeparateColor"), N("ShaderNodeCombineColor"), N("ShaderNodeNormalMap")
            nt.links.new(k.outputs[0], q.inputs[0]); nt.links.new(q.outputs[2], bs.inputs["Metallic"]); nt.links.new(q.outputs[0], c.inputs[0]); nt.links.new(q.outputs[1], c.inputs[1]); c.inputs[2].default_value = 1
            nt.links.new(c.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], bs.inputs["Normal"])
        m.use_backface_culling = True
        tr, geo, mx, ut = N("ShaderNodeBsdfTransparent"), N("ShaderNodeNewGeometry"), N("ShaderNodeMixShader"), nt.nodes["Material Output"]      # baksidor är osynliga, som i spelet
        nt.links.new(geo.outputs["Backfacing"], mx.inputs[0]); nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ut.inputs[0])
    me = {}
    for n in dict.fromkeys(p[0] for p in PLATS):
        m = ALLA[n](); kolla(m); o = natet(n, m.f[lod]); me[n] = o.data; bpy.data.objects.remove(o)
    for n, x, z, r in PLATS:
        o = bpy.data.objects.new(n, me[n]); o.location, o.rotation_euler = (x, z, 0), (0, 0, -math.radians(r)); sc.collection.objects.link(o)

    def yta(namn, V, col, ro, ruta=0):
        q = bpy.data.meshes.new(namn); q.from_pydata(V, [], [(0, 1, 2, 3)]); o = bpy.data.objects.new(namn, q); sc.collection.objects.link(o)
        m = bpy.data.materials.new(namn); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value, b.inputs["Base Color"].default_value = ro, (*col, 1); q.materials.append(m)
        if ruta:
            t, g, a = nt.nodes.new("ShaderNodeTexBrick"), nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexNoise")
            t.offset = 0
            for k, v in (("Scale", 1), ("Brick Width", ruta), ("Row Height", ruta), ("Mortar Size", .004), ("Color1", (*col, 1)), ("Color2", tuple(c * .82 for c in col) + (1,)), ("Mortar", (.05, .05, .05, 1))):
                t.inputs[k].default_value = v
            nt.links.new(g.outputs[0], t.inputs["Vector"]); nt.links.new(t.outputs[0], b.inputs["Base Color"])
    X, Z0, Z1, H = 8.82, -5.82, 2.66, 3.54
    yta("golv", [(-X, Z0, 0), (X, Z0, 0), (X, Z1, 0), (-X, Z1, 0)], (.115, .125, .145), .42, .5)
    yta("tak", [(-X, Z0, H), (-X, Z1, H), (X, Z1, H), (X, Z0, H)], (.36, .34, .29), .9)
    VG = (.30, .285, .245)
    yta("v", [(-X, Z0, 0), (-X, Z1, 0), (-X, Z1, H), (-X, Z0, H)], VG, .9); yta("o", [(X, Z1, 0), (X, Z0, 0), (X, Z0, H), (X, Z1, H)], VG, .9); yta("n", [(-X, Z1, 0), (X, Z1, 0), (X, Z1, H), (-X, Z1, H)], VG, .9)
    yta("s", [(X, Z0, 0), (-X, Z0, 0), (-X, Z0, H), (X, Z0, H)], VG, .9)
    for x in np.arange(-7, 8, 2.3):
        for y in (-4.4, -1.4, 1.4):
            l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy, l.data.shape, l.data.size, l.data.size_y, l.data.color, l.location = 46, "RECTANGLE", 1.2, .3, (1, .96, .88), (x, y, H - .05); sc.collection.objects.link(l)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.6, .7, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .15
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
    sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for q in p.devices:
        q.use = q.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.transparent_max_bounces = 48, True, 12
    sc.view_settings.view_transform, sc.view_settings.exposure = "Standard", .55
    sc.render.resolution_x, sc.render.resolution_y, sc.render.image_settings.file_format, sc.render.image_settings.quality = 1600, 1000, "JPEG", 93
    UT.mkdir(parents=True, exist_ok=True)
    for k in val or VY:
        a, r, fov = VY[k]; cam.location, cam.rotation_euler = (a[0], a[2], a[1]), Vector((r[0], r[2], r[1])).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(fov)
        sc.render.filepath = str(UT / f"{k}.jpg"); bpy.ops.render.render(write_still=True); print("VY", k, flush=True)
