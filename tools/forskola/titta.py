r"""blender -b --python tools\forskola\titta.py -- <ut.jpg> <kol> <avstand> <vinkel> namn...   Rendering med de riktiga texturerna."""
import sys, math
from pathlib import Path
import bpy
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parent / "miljo")]
import bild
from fsk_mat import MAT
RT = H.parents[1]
D = RT / ".tmp/forskola/tex"
ut, kol, avs, vin, *namn = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="cycles")
s = bild.scen((1500, 1100), 40, .8)
s.view_settings.view_transform = "Standard"
obs = []
for n in namn:
    n, _, l = n.partition("@")                                                        # Namn@3 visar LOD3
    with bpy.data.libraries.load(str(RT / f".tmp/forskola/fbx/SO_Fsk_{n}.blend")) as (a, b):
        b.objects = [o for o in a.objects if o.endswith("_LOD" + (l or "0"))]
    obs.append(b.objects[0])
kol, x, y, rad, hogst = int(kol), 0., 0., 0., 0.
BB = [[1e9] * 3, [-1e9] * 3]
for i, o in enumerate(obs):
    s.collection.objects.link(o)
    P = [v.co for v in o.data.vertices]
    lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
    if i % kol == 0 and i:
        x, y, rad = 0., y - rad - .5, 0.
    o.location = (-(x - lo[0]), y - hi[1], 0 if lo[2] > -.05 else -lo[2])
    x += hi[0] - lo[0] + .35
    rad = max(rad, hi[1] - lo[1])
    for p in P:
        for k in range(3):
            BB[0][k], BB[1][k] = min(BB[0][k], p[k] + o.location[k]), max(BB[1][k], p[k] + o.location[k])
for m in bpy.data.materials:
    k = m.name.split("SO_Fsk_")[-1].rsplit("_", 1)[0]
    if k not in MAT:
        continue
    tx, farg, ti, ro, me, _ = MAT[k]
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N.get("Principled BSDF") or N.new("ShaderNodeBsdfPrincipled")
    if not N.get("Material Output"):
        L.new(b.outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0])
    f = D / f"SO_Fsk_{tx}_BCR.tif"
    c = (*(farg or (1, 1, 1)), 1)
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = c, me, min(1, .5 * ro)
    if f.exists():
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
        mi = N.new("ShaderNodeMix"); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1
        mi.inputs[7].default_value = c
        L.new(t.outputs[0], mi.inputs[6]), L.new(mi.outputs[2], b.inputs["Base Color"]), L.new(t.outputs[1], b.inputs["Roughness"])
    if k == "sand" and not f.exists():
        b.inputs["Base Color"].default_value = (.42, .34, .23, 1)
    if k in ("slit", "slit2"):                                                                    # dekaler: täckning
        t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(D / f"SO_Fsk_{tx}_A.tif"), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"
        L.new(t2.outputs[0], b.inputs["Alpha"])
    if k == "vaxt":                                                                    # blad: täckning och lite genomsken
        t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(D / "SO_Fsk_Vaxt_A.tif"), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"
        L.new(t2.outputs[0], b.inputs["Alpha"])
g = bild.material("golv", (.42, .40, .36))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, BB[0][2] - .001))
bpy.context.object.data.materials.append(g)
c = [(BB[0][k] + BB[1][k]) / 2 for k in range(3)]
A = float(avs)
v, h = (float(q) for q in vin.split(","))
bild.ta(ut, (c[0] + A * math.sin(math.radians(v)) * math.cos(math.radians(h)), c[1] + A * math.cos(math.radians(v)) * math.cos(math.radians(h)), c[2] + A * math.sin(math.radians(h))), c, 40)
