"""Förhandsbild av spelets Lommannen med bakade ytor.  blender -b ... -- <mapp> <bildprefix> <bilder>"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild
IN, UT, B = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bild.scen((800, 1000), 24, .8)


def mat(n):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    a, c = N.new("ShaderNodeTexImage"), N.new("ShaderNodeTexImage")
    a.image, c.image = (bpy.data.images.load(f"{IN}/Data/SO_Miljo_{n}_{k}.tif") for k in ("BCR", "NMO"))
    a.image.alpha_mode = c.image.alpha_mode = "CHANNEL_PACKED"
    c.image.colorspace_settings.name = "Non-Color"
    L.new(a.outputs[0], b.inputs["Base Color"])
    L.new(a.outputs[1], b.inputs["Roughness"])
    s, k, nm = N.new("ShaderNodeSeparateColor"), N.new("ShaderNodeCombineColor"), N.new("ShaderNodeNormalMap")
    L.new(c.outputs[0], s.inputs[0])
    L.new(s.outputs[2], b.inputs["Metallic"])
    L.new(s.outputs[0], k.inputs[0])
    L.new(s.outputs[1], k.inputs[1])
    k.inputs[2].default_value = 1
    L.new(k.outputs[0], nm.inputs["Color"])
    L.new(nm.outputs[0], b.inputs["Normal"])
    return m


sno = "sno" in B
bpy.ops.wm.open_mainfile
with bpy.data.libraries.load(f"{IN}/SO_Lommannen.blend") as (a, b):
    b.objects = [n for n in a.objects if "_LOD" in n]
L = {o.name[-1]: o for o in b.objects}
S = bpy.context.scene
for i, o in L.items():
    S.collection.objects.link(o)
    o.location.x = {"0": 0, "1": 40, "2": 80}[i]
    o.rotation_euler.z = 3.14159265
    for j, m in enumerate(o.data.materials):
        n = m.name.split("_")[2]
        o.data.materials[j] = mat(n + ("Sno" if sno and n != "LomSkylt" else ""))
gr = bpy.data.meshes.new("mark")
gr.from_pydata([(-90, -90, 0), (190, -90, 0), (190, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)])
gr.materials.append(bild.material("mark", (.16, .17, .11), 0, .95))
S.collection.objects.link(bpy.data.objects.new("mark", gr))
V = {"fram": ((-1.5, -6.9, 1.5), (0, 0, 1.62), 50), "bak": ((2.9, 6.6, 2.4), (0, 0, 1.62), 48), "ansikte": ((.7, -1.75, 3.05), (-.05, -.2, 2.95), 75), "snett": ((2.6, -3.6, 1.1), (0, 0, 1.4), 45), "skylt": ((.3, -2.2, .7), (0, -.5, .5), 60),
     "lod1": ((40 - 1.5, -6.9, 1.5), (40, 0, 1.62), 50), "lod2": ((80 - 1.5, -6.9, 1.5), (80, 0, 1.62), 50), "snofram": ((3.4, -5.4, 2.6), (0, 0, 1.62), 50)}
for k in B.split(","):
    bild.ta(f"{UT}{k}.png", *V[k])
print("KLAR")
