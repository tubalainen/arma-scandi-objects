r"""Provbilder i Blender (utan Workbench): egna texturer + emat-färger, vanilla-barn som grå lådor.
    blender.exe -b --factory-startup --python tools\smaobjekt\preview.py -- <.tmp\smaobjekt>"""
import bpy, json, math, re, sys
from pathlib import Path
from mathutils import Vector
T = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Smaobjekt/Data"
IMG = {"TavlaLand": "TavlaLand", "TavlaSliten": "TavlaSliten", "Grafik": "Grafik", "GrafikLjus": "Grafik", "Kakel": "KakelVit", "KakelBand": "KakelBlom"}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PL = {"Korvkiosk_Dorr": (2.302, -.5, 270), "Anslagstavla_Land": (4.6, -11.5, 180), "Anslagstavla_Sliten": (10.2, -7, 180), "Anslagstavla_Tatort": (6.4, -7, 180), "Anslagstavla": (2.8, -7, 180), "Korvkiosk": (0, 0, 0), "Telefonkiosk": (6.5, -.5, 0), "Postlada_Gul": (4.6, -1.2, 180), "Postlada_Bla": (5.25, -1.2, 180), "Brevlada": (-10.5, -7, 180),
      "Brevlada_Rad3": (-4.4, -7, 180), "Brevlada_Rad6": (-1.2, -7, 180), "Mjolkpall": (-8.5, 0, 180), "Kakelugn_Rund": (4.5, 5.5, 180), "Kakelugn_Rak": (6.3, 5.5, 180),
      "Korvkiosk_Ruin": (0, 12, 0), "Telefonkiosk_Dorr": (6.5 - .475, -.5 - .568, 0), "Telefonkiosk_Ruin": (9.5, -.5, 0)}
for n, (x, z, yaw) in PL.items():
    with bpy.data.libraries.load(str(T / f"SO_{n}.blend")) as (a, b):
        b.objects = [f"{n}_LOD0"]
    o = b.objects[0]
    sc.collection.objects.link(o)
    o.location, o.rotation_euler = (x, z, .14 if "Dorr" in n else 0), (0, 0, -math.radians(yaw))
for m in bpy.data.materials:
    k = re.match(r"SO_Smaobjekt_([A-Za-z]+)_", m.name)
    if not k:
        continue
    k = k[1]
    e = (D / f"SO_Smaobjekt_{k}.emat").read_text()
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.nodes.clear()
    p, out = nt.nodes.new("ShaderNodeBsdfPrincipled"), nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(p.outputs[0], out.inputs[0])
    p.inputs["Roughness"].default_value = .25 if "Kakel" in k or k == "Rostfri" else .55
    p.inputs["Metallic"].default_value = .8 if k in ("Massing", "Rostfri", "Metall") else 0
    c = re.search(r"Color(?:_1)? (\S+) (\S+) (\S+)", e)
    if c:
        p.inputs["Base Color"].default_value = (*map(float, c.groups()), 1)
    if k in IMG:
        i = nt.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(str(D / f"SO_Smaobjekt_{IMG[k]}_BCR.tif"), check_existing=True)
        i.image.alpha_mode = "CHANNEL_PACKED"
        nt.links.new(i.outputs[0], p.inputs["Base Color"])
        if k == "GrafikLjus":
            nt.links.new(i.outputs[0], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = .4
    if k == "Lampa":
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (1, .97, .9, 1), 3
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 0))
g = bpy.data.materials.new("mark")
g.diffuse_color = (.2, .25, .12, 1)
g.use_nodes = True
g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .16, .07, 1)
bpy.context.object.data.materials.append(g)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = .8
s = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
s.data.energy, s.data.angle, s.rotation_euler = 3, .02, (math.radians(48), 0, math.radians(-35))
sc.collection.objects.link(s)
for x in (-.9, .9):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA"))
    l.data.energy, l.data.size, l.location = 25, .8, (x, 0, 2.5)
    sc.collection.objects.link(l)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.angle = math.radians(62)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = 40, True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1100, 720
SH = {"land": ((4.6, 1.5, -15.4), (4.6, 1.15, -11.5)), "land_nara": ((5.3, 1.5, -13.5), (4.8, 1.4, -11.5)), "land_bak": ((7.4, 1.8, -8.6), (4.6, 1.2, -11.5)), "sliten": ((10.2, 1.6, -10.7), (10.2, 1.3, -7)), "sliten_nara": ((9.4, 1.6, -8.5), (10.1, 1.5, -7)), "tatort": ((6.4, 1.6, -10.9), (6.55, 1.25, -7)), "tatort_bak": ((8.6, 1.7, -4.4), (6.4, 1.3, -7)), "tatort_nara": ((7.6, 1.6, -8.9), (6.7, 1.45, -7)), "anslagstavla": ((3.9, 1.6, -9.7), (2.8, 1.3, -7)), "anslag_bak": ((.8, 1.9, -4.6), (2.8, 1.2, -7)), "anslag_nara": ((2.8, 1.35, -8.4), (2.8, 1.35, -7)), "korv_sv": ((-6, 2.2, -7.5), (.2, 1.6, 0)), "korv_fram": ((-.4, 1.75, -4.6), (-.4, 1.75, 0)), "korv_no": ((7, 3.2, 6), (0, 1.4, 0)),
      "korv_inne": ((1.75, 1.8, .1), (-1.6, 1.15, -.1)), "korv_inne2": ((-1.7, 1.8, 0), (2.1, 1.15, .1)), "telefon": ((7.75, 1.75, -4.1), (6.55, 1.28, -.5)),
      "brevlador": ((-10.0, 1.5, -8.4), (-10.5, 1.0, -7)), "rad": ((-2.2, 1.6, -10.4), (-2.6, 1.0, -7)), "mjolkpall": ((-11.6, 1.8, -3.4), (-8.6, .7, 0)),
      "kakelugnar": ((5.4, 1.6, 1.6), (5.4, 1.15, 5)), "telefon_inne": ((6.45, 1.65, -.95), (6.5, 1.45, 0)), "telefon_ruin": ((8.0, 2.0, -4), (9.5, .5, -.5)), "ruin": ((-5, 3.5, 5.5), (0, .7, 12))}
(T / "pre").mkdir(exist_ok=True)
BARA = sys.argv[sys.argv.index("--") + 2:]
for k, (a, b) in SH.items():
    if BARA and k not in BARA:
        continue
    a, b = Vector((a[0], a[2], a[1])), Vector((b[0], b[2], b[1]))
    cam.location, cam.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(T / "pre" / f"{k}.png")
    bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
