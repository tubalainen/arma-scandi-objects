"""Förhandsbild av fontänen i Blender: blender -b --python fontan_bild.py -- <mapp med SO_Fontan*.blend> <prefix>"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bild
from mil_mat import MAT
IN, UT = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bild.scen((900, 900), 48, .8)
OB = {}
for n in ("Fontan", "Fontan_Vatten", "Fontan_Lov"):
    for l in (0, 1, 2):
        with bpy.data.libraries.load(f"{IN}/SO_{n}.blend") as (a, b):
            b.objects = [x for x in a.objects if x == f"{n}_LOD{l}"]
        o = OB[n, l] = b.objects[0]
        bpy.context.scene.collection.objects.link(o)
        for s in o.material_slots:
            k = s.material.name.split("_")[2].split(".")[0]
            if k in MAT:
                s.material = bild.material(k, [c * (.55 if "Sten" in k else .6) for c in MAT[k][1]], MAT[k][4], .5)
            else:
                m = s.material = bild.material(k, (.55, .65, .68), 0, .04)
                p = m.node_tree.nodes["Principled BSDF"]
                p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = 1, 1.33
gr = bpy.data.meshes.new("mark")
gr.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
gr.materials.append(bild.material("mark", (.16, .15, .12), 0, .95))
bm = bpy.data.objects.new("mark", gr)
bpy.context.scene.collection.objects.link(bm)
mod = bm.modifiers.new("b", "BOOLEAN")
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.9, depth=1)
cy = bpy.context.object
cy.hide_render = True
bm.modifiers.remove(mod)
gr.clear_geometry()
import math
V = [(r * math.cos(a), r * math.sin(a), 0) for r in (1.9, 40) for a in (2 * math.pi * i / 64 for i in range(64))]
gr.from_pydata(V, [], [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)])


def visa(*k):
    for q, o in OB.items():
        o.hide_render = q not in k


D, W, L = "Fontan", "Fontan_Vatten", "Fontan_Lov"
visa((D, 0), (W, 0))
bild.ta(UT + "0.png", (3.2, 5.4, 2.3), (0, 0, 1.05), 50)
bild.ta(UT + "1.png", (1.5, 2.3, 2.2), (0, 0, 1.45), 45)
visa((D, 0), (L, 0))
bild.ta(UT + "2.png", (-2.6, 3.6, 3.2), (0, 0, .6), 42)
bild.ta(UT + "3.png", (1.0, 1.7, .95), (0, 0, .85), 40)
visa((D, 1), (W, 1))
bild.ta(UT + "4.png", (3.2, 5.4, 2.3), (0, 0, 1.05), 50)
visa((D, 2), (W, 2))
bild.ta(UT + "5.png", (3.2, 5.4, 2.3), (0, 0, 1.05), 50)
print("BILD KLAR")
