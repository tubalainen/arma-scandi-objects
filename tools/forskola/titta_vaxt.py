r"""blender -b --python tools\forskola\titta_vaxt.py -- <ut-prefix> namn...   Växterna på en fönsterbräda med ljuset bakifrån: 50 cm och normalt avstånd."""
import math, sys
from pathlib import Path
import bpy
H = Path(__file__).resolve().parent
RT = H.parents[1]
sys.path[:0] = [str(H), str(H.parent / "miljo")]
import bild
D = RT / ".tmp/forskola/tex"
ut, *namn = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="cycles")
s = bild.scen((1500, 1000), 64, .8)
s.view_settings.view_transform = "Standard"
s.view_settings.exposure = .7


def lada(x0, x1, y0, y1, z0, z1, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); o.data.materials.append(m)


vagg, vit, tra = bild.material("vagg", (.46, .43, .36), 0, .8), bild.material("vit", (.50, .48, .42), 0, .45), bild.material("t", (.44, .42, .36), 0, .4)
lada(-2, -.65, -.3, 0, -1.2, 2, vagg), lada(.65, 2, -.3, 0, -1.2, 2, vagg), lada(-.65, .65, -.3, 0, -1.2, -.03, vagg), lada(-.65, .65, -.3, 0, 1.33, 2, vagg)
lada(-.7, .7, -.22, .075, -.026, -.0005, tra)
for x in (-.65, -.02, .59):
    lada(x, x + .06, -.24, -.19, 0, 1.33, vit)
lada(-.65, .65, -.24, -.19, 0, .06, vit), lada(-.65, .65, -.24, -.19, 1.27, 1.33, vit)
gr = bild.material("g", (.12, .19, .06), 0, 1); bpy.ops.mesh.primitive_plane_add(size=60, location=(0, -31, -1.6)); bpy.context.object.data.materials.append(gr)
for i, n in enumerate(namn):
    with bpy.data.libraries.load(str(RT / f".tmp/forskola/fbx/SO_Fsk_{n}.blend")) as (a, b):
        b.objects = [o for o in a.objects if o.endswith("_LOD0")]
    o = b.objects[0]; s.collection.objects.link(o)
    o.location = ((i - (len(namn) - 1) / 2) * -.38, .0, 0)
for m in bpy.data.materials:
    k = m.name.split("SO_Fsk_")[-1].rsplit("_", 1)[0]
    if k not in ("vaxt", "kruka"):
        continue
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N.get("Principled BSDF") or N.new("ShaderNodeBsdfPrincipled")
    if not N.get("Material Output"):
        L.new(b.outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0])
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(D / f"SO_Fsk_{k.title()}_BCR.tif"), check_existing=True); t.image.alpha_mode = "CHANNEL_PACKED"
    mi = N.new("ShaderNodeMix"); mi.data_type, mi.blend_type = "RGBA", "MULTIPLY"; mi.inputs[0].default_value = 1; mi.inputs[7].default_value = (.8, .8, .8, 1)
    L.new(t.outputs[0], mi.inputs[6]), L.new(mi.outputs[2], b.inputs["Base Color"]), L.new(t.outputs[1], b.inputs["Roughness"])
    if k == "vaxt":
        t2 = N.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(str(D / "SO_Fsk_Vaxt_A.tif"), check_existing=True); t2.image.colorspace_settings.name = "Non-Color"
        tr, sh, ge, ut_ = N.new("ShaderNodeBsdfTranslucent"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        L.new(mi.outputs[2], tr.inputs[0]); sh.inputs[0].default_value = .3
        L.new(b.outputs[0], sh.inputs[1]), L.new(tr.outputs[0], sh.inputs[2]), L.new(t2.outputs[0], ut_.inputs[0]), L.new(ge.outputs[0], ut_.inputs[1]), L.new(sh.outputs[0], ut_.inputs[2])
        L.new(ut_.outputs[0], N["Material Output"].inputs[0])
bpy.data.objects["sol"].rotation_euler = [math.radians(q) for q in (52, 0, 35)]
for i in range(len(namn)):
    x = (i - (len(namn) - 1) / 2) * -.38
    bild.ta(RT / f"{ut}_{namn[i]}.png", (x + .10, .55, .34 if "Pelar" in namn[i] else .30), (x, 0, .175 if "Pelar" in namn[i] else .10), 32)
bild.ta(RT / f"{ut}_alla.png", (.25, 1.75, .42), (0, 0, .22), 38)
