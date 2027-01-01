r"""blender --python tools\forskola\hembok\jamfor.py -- <ut.png> <kamera x,y,z> <mål x,y,z> <brännvidd> <bredd,höjd> <blend:objekt:x[:z]> ...
Modeller bredvid varandra mot en vägg, med modens riktiga texturer (läses ur .emat). CPU=1: bara processorn. PROV=antal strålar. VAGG=0: ingen vägg."""
import math, os, re, sys
from pathlib import Path
import bpy
from mathutils import Vector
RT = Path(__file__).resolve().parents[3]; MOD = RT / "mod/SkandinaviskaObjekt"; A = sys.argv[sys.argv.index("--") + 1:]; tal = lambda s: [float(q) for q in s.split(",")]   # noqa: E731
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bpy.ops.preferences.addon_enable(module="cycles"); sc.render.engine = "CYCLES"
if not os.environ.get("CPU"): p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; sc.cycles.device = "GPU"
sc.cycles.samples = int(os.environ.get("PROV", "96")); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = (int(q) for q in tal(A[4])); sc.view_settings.view_transform = "Standard"; EMAT = {f.stem.lower(): f for f in MOD.rglob("*.emat")}; TIF = {f.stem.lower(): f for f in MOD.rglob("*.tif")}


def bild(n, data):
    i = bpy.data.images.load(str(TIF[n.lower()]), check_existing=True); i.alpha_mode = "CHANNEL_PACKED"; i.colorspace_settings.name = "Non-Color" if data else "sRGB"; return i


def material(m):
    n = re.sub(r"_[0-9A-F]{16}(\.\d+)?$", "", m.name); t = EMAT[n.lower()].read_text(errors="replace") if n.lower() in EMAT else ""; g = lambda k: (re.search(k + r'(?:Map|_1)? "?([^"\n]+)', t) or [0, ""])[1]                              # noqa: E731
    stam = {"so_fsk_hembok": "SO_Fsk_Hembok", "so_fsk_barnplagg": "SO_Fsk_Barnplagg", "so_fsk_utkladplagg": "SO_Fsk_Utkladplagg"}.get(n.lower()); bc, nm, op = (Path(g(k).split("}")[-1]).stem for k in ("BCR", "NMO", "Opacity"))
    if stam: bc, nm = stam + "_BCR", stam + "_NMO"
    c = [float(q) for q in (re.search(r"\n\s*Color(?:_1)? ([\d. ]+)", t) or [0, ".60 .60 .59 1"])[1].split()][:3]; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); b, u = N.new("ShaderNodeBsdfPrincipled"), N.new("ShaderNodeOutputMaterial"); L.new(b.outputs[0], u.inputs[0]); b.inputs["Specular IOR Level"].default_value = .35; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .6
    if re.search("stal|rostfri|guld", n): b.inputs["Metallic"].default_value = .8; b.inputs["Roughness"].default_value = .4
    if bc.lower() in TIF:
        x, mi = N.new("ShaderNodeTexImage"), N.new("ShaderNodeMix"); x.image = bild(bc, 0); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1; mi.inputs[7].default_value = (*c, 1); L.new(x.outputs[0], mi.inputs[6]), L.new(mi.outputs[2], b.inputs["Base Color"]), L.new(x.outputs[1], b.inputs["Roughness"])
    if nm.lower() in TIF:
        x, s, k, v = N.new("ShaderNodeTexImage"), N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeCombineColor"), N.new("ShaderNodeNormalMap"); x.image = bild(nm, 1); L.new(x.outputs[0], s.inputs[0]); k.inputs[2].default_value = 1; L.new(s.outputs[0], k.inputs[0]), L.new(s.outputs[1], k.inputs[1]), L.new(k.outputs[0], v.inputs[1]), L.new(v.outputs[0], b.inputs["Normal"])
    if op.lower() in TIF: x = N.new("ShaderNodeTexImage"); x.image = bild(op, 1); L.new(x.outputs[0], b.inputs["Alpha"])


def slat(n, f, r): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*f, 1); b.inputs["Roughness"].default_value = r; return m


for q in A[5:]:
    f, n, x, *z = q.rsplit("|") ; l = "_LOD0"; n, _, lo = n.partition("@"); l = "_LOD" + (lo or "0")
    with bpy.data.libraries.load(str(RT / f"{f}/{n}.blend")) as (a, b): b.objects = [o for o in a.objects if o.endswith(l)]
    for o in b.objects: sc.collection.objects.link(o); o.location = (float(x), 0, float(z[0]) if z else 0)
for m in list(bpy.data.materials): material(m)
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); bpy.context.object.data.materials.append(slat("golv", (.20, .15, .10), .5))
if os.environ.get("VAGG", "1") == "1": bpy.ops.mesh.primitive_plane_add(size=30, rotation=(-math.pi / 2, 0, 0), location=(0, -.002, 0)); bpy.context.object.data.materials.append(slat("vagg", (.34, .33, .29), .9))
w = sc.world = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.80, .88, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55; K, M_ = Vector(tal(A[1])), Vector(tal(A[2]))
for pos, e, s, f in ((M_ + Vector((-2.2, 2.6, 1.6)), 120, 1.4, (1, .95, .88)), (M_ + Vector((1.9, 2.2, .8)), 32, 1.2, (.86, .93, 1))):
    d = bpy.data.lights.new("l", "AREA"); d.energy, d.size, d.color = e, s, f; o = bpy.data.objects.new("l", d); sc.collection.objects.link(o); o.location = pos; o.rotation_euler = (M_ - pos).to_track_quat("-Z", "Y").to_euler()
c = bpy.data.cameras.new("c"); c.lens = float(A[3]); c.clip_start = .02; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); o.location = K; o.rotation_euler = (M_ - K).to_track_quat("-Z", "Y").to_euler(); sc.camera = o; sc.render.filepath = str(Path(A[0]).resolve()); sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True); print("BILD", A[0])
