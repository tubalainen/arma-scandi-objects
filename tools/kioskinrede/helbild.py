r"""Bilder av hela den byggda kiosken (FBX + dörr) utifrån: blender -b --factory-startup --python tools\kioskinrede\helbild.py -- <bygge> <texturmapp> <utmapp> [vyer]"""
import math, re, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
ROOT = Path(__file__).resolve().parents[2]
B, UT, MAL, *v = sys.argv[sys.argv.index("--") + 1:]
B, UT, MAL = Path(B).resolve(), Path(UT).resolve(), Path(MAL).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for f in ("SO_Korvkiosk", "SO_Korvkiosk_Dorr"):
    fore = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(B / f"{f}.fbx"))
    for o in set(bpy.data.objects) - fore:
        if o.type != "MESH" or re.match(r"U[A-Z]{2}_", o.name) or re.search(r"LOD[1-9]|^PRT_", o.name):
            bpy.data.objects.remove(o)
        else:
            print("NAT", o.name, [round(c, 2) for c in o.matrix_world @ Vector(o.bound_box[0])], [round(c, 2) for c in o.matrix_world @ Vector(o.bound_box[6])])
            if "Dorr" in f:
                o.matrix_world = Matrix.Translation((-2.302, .5, .15)) @ Matrix.Rotation(math.radians(-90), 4, "Z") @ o.matrix_world
DATA = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Smaobjekt/Data"
FARG = {"Panel": (.245, .196, .105), "Vit": (.19, .18, .155), "Rod": (.23, .012, .012), "Metall": (.17, .175, .18), "Rostfri": (.25, .25, .25), "Betong": (.2, .19, .18), "Papp": (.03, .03, .03),
        "Brod": (.36, .19, .06), "Korv": (.24, .045, .017), "Gul": (.4, .23, .01), "Mork": (.02, .02, .02), "Golv": (.2, .2, .19)}
for m in bpy.data.materials:
    n = re.match(r"(?:SO_Smaobjekt_)?([A-Za-z]+)", m.name)[1]
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    b, u = nt.nodes.new("ShaderNodeBsdfPrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(b.outputs[0], u.inputs[0])
    b.inputs["Roughness"].default_value = .55
    tif = {"Grafik": DATA / "SO_Smaobjekt_Grafik_BCR.tif", "GrafikLjus": DATA / "SO_Smaobjekt_Grafik_BCR.tif", "InredLjus": UT / "SO_Smaobjekt_InredGrafik_BCR.tif"}.get(n, UT / f"SO_Smaobjekt_{n}_BCR.tif")
    if m.name.startswith("PhoneBooth"):
        b.inputs["Alpha"].default_value = .1
    elif tif.exists():
        im = bpy.data.images.load(str(tif), check_existing=True)
        im.alpha_mode = "CHANNEL_PACKED"
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
        if n.endswith("Ljus"):
            nt.links.new(t.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = .25
        nm = UT / f"SO_Smaobjekt_{n}_NMO.tif"
        if nm.exists():
            t = nt.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(str(nm))
            t.image.alpha_mode, t.image.colorspace_settings.name = "CHANNEL_PACKED", "Non-Color"
            s, c, k = (nt.nodes.new("ShaderNode" + x) for x in ("SeparateColor", "CombineColor", "NormalMap"))
            nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(s.outputs[0], c.inputs[0]); nt.links.new(s.outputs[1], c.inputs[1]); nt.links.new(s.outputs[2], b.inputs["Metallic"])
            c.inputs[2].default_value = 1
            nt.links.new(c.outputs[0], k.inputs["Color"]); nt.links.new(k.outputs[0], b.inputs["Normal"])
    else:
        b.inputs["Base Color"].default_value = (*FARG.get(n, (1, 0, 1)), 1)
bpy.ops.mesh.primitive_plane_add(size=60)
g = bpy.data.materials.new("mark")
g.use_nodes = True
g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .15, .13, 1)
bpy.context.object.data.materials.append(g)
sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
sol.data.energy, sol.data.angle, sol.data.color = 3.6, .01, (1, .94, .85)
sol.rotation_euler = Vector((-.55, -.75, -.75)).to_track_quat("-Z", "Y").to_euler()
sc.world = bpy.data.worlds.new("w")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = .8
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.angle = math.radians(58)
for o in (sol, cam):
    sc.collection.objects.link(o)
sc.camera = cam
sc.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "OPTIX"
p.get_devices()
for q in p.devices:
    q.use = q.type == "OPTIX"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", 48, True
sc.view_settings.view_transform = "Standard"
sc.view_settings.exposure = .3
sc.render.resolution_x, sc.render.resolution_y = 1280, 800
VY = {"hus_fram": ((-3.7, 6.9, 1.8), (0, 0, 1.9)), "hus_sida": ((-6.4, 2.6, 1.8), (0, 0, 1.55)), "hus_bak": ((5.2, -5.2, 1.8), (0, 0, 1.55)), "hus_nara": ((-.6, 3.4, 1.7), (.4, 1.2, 1.6))}
MAL.mkdir(exist_ok=True)
for k in (v[0].split(",") if v else VY):
    a, b = VY[k]
    cam.location, cam.rotation_euler = a, (Vector(b) - Vector(a)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(MAL / f"{k}.png")
    bpy.ops.render.render(write_still=True)
print("HELBILD OK")
