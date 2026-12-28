r"""Närbilder av lekplatsen i Blender med de riktiga texturerna.
    blender.exe -b --factory-startup --python tools\utemiljo\lek_preview.py -- [bilder]     (LOD=1 för andra nivåer)"""
import bpy, math, os, re, sys
from pathlib import Path
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / ".tmp/lekplats"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lek_mat import MAT  # noqa: E402
LOD = os.environ.get("LOD", "0")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for n, x, z, yaw in (("Gungor", -3.6, -1.2, 0), ("Torn", 2.0, -2.8, 0), ("Sandlada", 2.9, 3.2, 0), ("Alg", -.6, 2.4, 25), ("Alg", -2.1, 3.0, 340), ("Skylt", -5.6, 3.6, 20)):
    if f"Lek_{n}" not in bpy.data.meshes:
        with bpy.data.libraries.load(str(T / n / f"SO_Lek_{n}.blend")) as (a, b):
            b.objects = [f"Lek_{n}_LOD{LOD}"]
        me = b.objects[0].data
        me.name = f"Lek_{n}"
    o = bpy.data.objects.new(n, bpy.data.meshes[f"Lek_{n}"])
    sc.collection.objects.link(o)
    o.location, o.rotation_euler = (x, z, 0), (0, 0, -math.radians(yaw))
bild = lambda f, färg: (lambda i: (setattr(i.colorspace_settings, "name", "sRGB" if färg else "Non-Color"), setattr(i, "alpha_mode", "CHANNEL_PACKED"), i)[2])(bpy.data.images.load(str(f), check_existing=True))
for m in bpy.data.materials:
    k = re.match(r"SO_\w+?_([A-Za-z]+)_", m.name)
    if not k:
        continue
    k = k[1]
    m.use_nodes = True
    nt = m.node_tree
    N, lk = nt.nodes, nt.links
    p = N["Principled BSDF"]
    if k not in MAT and k != "LekSkylt":
        p.inputs["Base Color"].default_value = {"Svart": (.02, .02, .02, 1), "Papper": (.5, .5, .48, 1), "Betong": (.2, .2, .19, 1)}[k]
        p.inputs["Roughness"].default_value = .7
        continue
    stam, c, ti, ro, me = MAT.get(k, ("SO_Utemiljo_LekSkylt", (.42, .42, .42), 1, 1, 0))
    if stam.startswith("SO_"):
        B, NM = T / f"in/Data/{stam}_BCR.tif", T / f"in/Data/{stam}_NMO.tif"
    else:
        B, NM = T / f"van/{Path(stam).name}_BCR.png", None
    uv, mp = N.new("ShaderNodeUVMap"), N.new("ShaderNodeMapping")
    lk.new(uv.outputs[0], mp.inputs[0])
    mp.inputs["Scale"].default_value = (ti, ti, 1)
    t = N.new("ShaderNodeTexImage")
    t.image = bild(B, True)
    lk.new(mp.outputs[0], t.inputs[0])
    mx = N.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1
    lk.new(t.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (*c, 1)
    lk.new(mx.outputs[2], p.inputs["Base Color"])
    r = N.new("ShaderNodeMath")
    r.operation, r.use_clamp = "MULTIPLY", True
    lk.new(t.outputs[1], r.inputs[0])
    r.inputs[1].default_value = ro
    lk.new(r.outputs[0], p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = me
    if NM and NM.exists():
        u = N.new("ShaderNodeTexImage")
        u.image = bild(NM, False)
        lk.new(mp.outputs[0], u.inputs[0])
        sx, cx, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeCombineColor"), N.new("ShaderNodeNormalMap")
        lk.new(u.outputs[0], sx.inputs[0])
        lk.new(sx.outputs[0], cx.inputs[0])
        lk.new(sx.outputs[1], cx.inputs[1])
        cx.inputs[2].default_value = 1
        lk.new(cx.outputs[0], nm.inputs["Color"])
        lk.new(nm.outputs[0], p.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=300)
g = bpy.data.materials.new("mark")
g.use_nodes = True
g.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.09, .12, .045, 1)
g.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
bpy.context.object.data.materials.append(g)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .9, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
s = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
s.data.energy, s.data.angle, s.rotation_euler = 4, .01, (math.radians(50), 0, math.radians(35))
sc.collection.objects.link(s)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.clip_start = .02
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "CYCLES"
try:
    P = bpy.context.preferences.addons["cycles"].preferences
    P.compute_device_type = "OPTIX"
    P.get_devices()
    for d in P.devices:
        d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e:
    print("CPU", e)
sc.cycles.samples, sc.cycles.use_denoising = 24, True
sc.render.use_persistent_data = True
sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", .6
sc.render.resolution_x, sc.render.resolution_y = 1100, 688
SH = {"allt": ((-1, 2.4, 9.5), (-.6, .9, 0), 65), "gung_som_agaren": ((-6.6, 1.75, .9), (-4.6, 1.75, -1.4), 75), "gung_beslag": ((-6.25, 2.15, -.35), (-5.3, 2.12, -1.2), 45), "gung_kedja": ((-3.6, 1.0, .1), (-4.35, .62, -1.1), 45),
      "gung_fot": ((-6.2, .6, .9), (-5.35, .15, -.15), 45), "gung_hela": ((-3.2, 1.6, 4.0), (-3.6, 1.2, -1.2), 60), "torn_fram": ((4.9, 1.9, 1.6), (2.1, 1.3, -2.2), 60), "torn_bak": ((-.4, 1.8, -5.6), (1.8, 1.3, -3.0), 60),
      "torn_dack": ((2.0, 2.05, -4.3), (2.0, 1.2, -2.6), 60), "torn_kana": ((2.9, 1.0, 1.3), (2.0, .6, -.6), 55), "torn_nara": ((3.6, 1.7, -1.6), (2.65, 1.5, -2.2), 50), "sand": ((4.6, 1.6, 5.0), (2.9, .1, 3.2), 60), "sand_nara": ((3.0, .75, 4.2), (3.05, .1, 3.3), 50),
      "sand_horn": ((4.6, .75, 4.9), (4.05, .2, 4.35), 45), "alg": ((1.2, 1.3, 3.9), (-.6, .75, 2.4), 45), "alg_sida": ((-2.0, 1.1, 1.3), (-.5, .75, 2.45), 50), "alg_nara": ((.55, 1.35, 3.3), (-.45, 1.05, 2.7), 42), "alg_fjader": ((.2, .55, 3.0), (-.6, .28, 2.4), 45), "skylt": ((-4.9, 1.6, 5.0), (-5.6, 1.5, 3.6), 45), "skylt_bak": ((-6.3, 1.8, 2.6), (-5.6, 1.6, 3.6), 45)}
ut = T / "pre"
ut.mkdir(exist_ok=True)
BARA = sys.argv[sys.argv.index("--") + 1:]
for k, (a, b, f) in SH.items():
    if BARA and k not in BARA:
        continue
    a, b = Vector((a[0], a[2], a[1])), Vector((b[0], b[2], b[1]))
    cam.data.angle = math.radians(f)
    cam.location, cam.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(ut / f"{k}{LOD if LOD != '0' else ''}.png")
    bpy.ops.render.render(write_still=True)
print("PREVIEW OK")
