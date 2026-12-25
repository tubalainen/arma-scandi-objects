r"""Provbilder i Blender (utan Workbench): egna texturer + emat-färger, vanilla-barn som grå lådor.
    blender.exe -b --factory-startup --python tools\utemiljo\preview.py -- <.tmp\utemiljo> [bilder]"""
import bpy, json, math, os, re, sys
from pathlib import Path
from mathutils import Vector
T = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "mod/SkandinaviskaObjekt/Assets/Props/Nordic/Smaobjekt/Data"
IN = T / "in/Data"
LOD = os.environ.get("LOD", "0")
FARG = dict(re.findall(r'"(\w+)": \("\w+", "([\d. ]+)", \d\)', (ROOT / "tools/utemiljo/gen_utemiljo.py").read_text(encoding="utf-8")))
FARG |= dict(re.findall(r'"(\w+)": \("\w+", "([\d. ]+)", \d, \d\)', (ROOT / "tools/smaobjekt/gen_smaobjekt.py").read_text(encoding="utf-8")))
FARG["Sand"] = "0.42 0.33 0.21 1"
IMG = {"GrafikUte": "Grafik", "GrafikUteLjus": "Grafik", "Flagga": "Flagga", "Vimpel": "Vimpel"}
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
PL = [("Busskur_Glas", -9, -8, 180, 0), ("Hallplats", -6.2, -8.8, 180, 0), ("Busskur_Tra", -3, -8, 180, 0), ("Flaggstang", 1, -4, 0, 0), ("Flaggstang", 5, -4, 0, 0), ("Dass", 10, -8, 0, 0), ("Dass_Ruin", 15, -8, 0, 0)]


def vrid(px, pz, pyaw, x, y, z, yaw):
    a = math.radians(pyaw)
    return px + x * math.cos(a) + z * math.sin(a), pz - x * math.sin(a) + z * math.cos(a), pyaw + yaw, y


I = json.loads((T / "utemiljo.json").read_text())
for n, px, pz, pyaw, _ in PL[:]:
    for k, x, y, z, yaw in I[n]["kids"]:
        PL.append(({"ruta": "Busskur_Ruta", "ddorr": "Dass_Dorr"}[k], *vrid(px, pz, pyaw, x, y, z, yaw)))
for n, x, z, yaw in [(f"Atervinning_{n}", x, 0, 0) for n, x in (("Papper", -4.9), ("Plast", -3.0), ("Metall", -1.1), ("Tidningar", .8), ("Glas_Fargat", 2.75), ("Glas_Ofargat", 4.55))] \
        + [("Atervinning_Plank", x, -1.15, 0) for x in (-4.5, -1.5, 1.5, 4.5)] + [("Atervinning_Tavla", 6.7, .3, 340), ("Atervinning_Skrap", 1.95, .95, 15)]:
    PL.append((n, *vrid(-6.4, 4.5, 180, x, 0, z, yaw)))
for n, x, z, yaw in (("Gungor", -3.6, -1.2, 0), ("Torn", 2.0, -2.8, 0), ("Sandlada", 2.9, 3.2, 0), ("Alg", -.6, 2.4, 25), ("Alg", -2.1, 3.0, 340), ("Skylt", -5.6, 3.6, 20)):
    PL.append((f"Lek_{n}", *vrid(7, 5, 180, x, 0, z, yaw)))
ME = {}
for n, x, z, yaw, y in PL:
    if n not in ME:
        with bpy.data.libraries.load(str(T / f"SO_{n}.blend")) as (a, b):
            b.objects = [f"{n}_LOD{LOD}"]
        ME[n] = b.objects[0].data
    if n == "Dass_Dorr":
        yaw += 95
    o = bpy.data.objects.new(n, ME[n])
    sc.collection.objects.link(o)
    o.location, o.rotation_euler = (x, z, y), (0, 0, -math.radians(yaw))
for n, px, py, k in (("Flagga", 1, 9.1, 1.5), ("Vimpel", 5, 9.45, 1.9)):                # duken ritas här som en stilla våg
    me = bpy.data.meshes.new(n)
    N = 24
    V = [(px + .07 + 2 * k * i / N, -4 + .10 * k * math.sin(i / 3) * i / N, py + (.507 - 1.013 * j) * k - .05 * k * (i / N) ** 2) for i in range(N + 1) for j in (0, 1)]
    me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(N)])
    uv = me.uv_layers.new()
    for l in me.loops:
        i, j = divmod(l.vertex_index, 2)
        uv.data[l.index].uv = (i / N, 1 - (.047 + (.5605 - .047) * j))
    mt = bpy.data.materials.get("SO_Utemiljo_" + n + "_x") or bpy.data.materials.new("SO_Utemiljo_" + n + "_x")
    me.materials.append(mt)
    sc.collection.objects.link(bpy.data.objects.new(n, me))
GL = bpy.data.materials.get("PhoneBooth_E_01_Window_Glass_0FE796572AF4686D")
if GL:
    GL.use_nodes = True
    GL.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.7, .8, .8, 1)
    GL.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .15
for m in bpy.data.materials:
    k = re.match(r"SO_(?:Smaobjekt|Utemiljo)_([A-Za-z]+)_", m.name)
    if not k:
        continue
    k = k[1]
    e = f"Color {FARG[k]}" if k in FARG else "" if k in IMG else (D / f"SO_Smaobjekt_{k}.emat").read_text()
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
        i.image = bpy.data.images.load(str(IN / f"SO_Utemiljo_{IMG[k]}_BCR.tif"), check_existing=True)
        i.image.alpha_mode = "CHANNEL_PACKED"
        nt.links.new(i.outputs[0], p.inputs["Base Color"])
        if k == "GrafikUteLjus":
            nt.links.new(i.outputs[0], p.inputs["Emission Color"])
            p.inputs["Emission Strength"].default_value = .4
    if k in ("Flagga", "Vimpel"):
        i = nt.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(str(IN / f"SO_Utemiljo_{k}_A.tif"))
        nt.links.new(i.outputs[0], p.inputs["Alpha"])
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
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.angle = math.radians(62)
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.samples, sc.cycles.use_denoising = 40, True
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = 1100, 720
SH = {"kur_glas": ((-11.4, 1.7, -12.2), (-8.6, 1.2, -8)), "kur_tra": ((-5.0, 1.7, -12.2), (-3, 1.25, -8)), "kur_tra_bak": ((-.2, 1.8, -4.4), (-3, 1.2, -8)), "hallplats": ((-6.8, 1.7, -11), (-6.2, 1.8, -8.8)),
      "flaggor": ((3, 1.7, -14), (3, 6.4, -4)), "flagga_nara": ((3.5, 9.5, -8), (.8, 9.1, -4)), "dass": ((8.2, 1.7, -11.8), (10, 1.2, -8)), "dass_bak": ((12.6, 1.8, -4.4), (10, 1.2, -8)), "dass_inne": ((10, 1.9, -8.8), (9.95, .95, -7.4)),
      "atervinning": ((-5.4, 2.4, -6.2), (-6.4, 1.0, 4.5)), "atervinning_sida": ((.8, 1.8, .4), (-6, .9, 4.4)), "lekplats": ((6.5, 2.2, -5), (6.8, 1.0, 5)), "lek_torn": ((8.6, 1.7, 2.6), (5, 1.3, 7.4)), "lek_alg": ((6.2, 1.4, -.4), (8.2, .7, 2.4)),
      "avstand_60": ((-15, 4, -58), (0, 1.8, 0)), "avstand_150": ((-30, 8, -147), (0, 1.8, 0)), "ovanifran": ((0, 26, -14), (0, 0, 0))}
SH["glas_fram"], SH["glas_sida"] = ((-10.4, 1.5, .9), (-10.0, .85, 4.5)), ((-13.2, 1.5, 2.0), (-10.4, .8, 4.5))
SH["ruin"] = ((12.5, 2.2, -12), (15, .4, -8))
(T / "pre").mkdir(exist_ok=True)
BARA = sys.argv[sys.argv.index("--") + 2:]
for k, (a, b) in SH.items():
    if BARA and k not in BARA:
        continue
    a, b = Vector((a[0], a[2], a[1])), Vector((b[0], b[2], b[1]))
    cam.location, cam.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(T / "pre" / f"{k}{LOD if LOD != '0' else ''}.png")
    bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
