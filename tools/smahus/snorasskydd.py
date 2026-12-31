r"""Rören i snörasskydden på Villa60 (ärende 53): spelets tak har bara de lösa fästena. Två rör per takfall, genom fästenas tvärjärn.
    blender -b --factory-startup --python tools\smahus\snorasskydd.py -- <mapp>      SO_Snoras_Villa60.fbx, SO_Snoras_Villa60_Lang.fbx
gen_villa.py skriver .xob.meta och prefab och lägger in dem i husen. Lång = huset sr, som har ett fäste till på baksidan."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
R, UT = .021, .16                                      # rörets radie (täcker tvärjärnet 30 x 26 mm), utskjut förbi sista fästet
# tvärjärnens mitt (x, y, z), nedre och övre, mätt i House_Village_E_1I04sr/sf/t
FRAM = [(-9.11, 4.432, 5.017), (-2.188, 4.432, 5.017), (-.407, 4.420, 5.004), (1.324, 4.418, 5.0), (3.017, 4.414, 5.006), (4.798, 4.415, 5.011), (6.526, 4.414, 5.007), (8.245, 4.421, 5.01)]
BAK = [(-8.868, 4.36, -5.368), (-7.176, 4.36, -5.368), (-5.394, 4.353, -5.363), (-3.639, 4.341, -5.356), (-1.947, 4.342, -5.354), (-.165, 4.338, -5.348), (1.566, 4.34, -5.351),
       (3.258, 4.341, -5.349), (5.04, 4.345, -5.354), (6.767, 4.353, -5.36), (8.486, 4.36, -5.368)]
LANG = BAK + [(10.22, 4.36, -5.368)]
OVRE = {1: (.053, .044), -1: (.048, -.042)}            # övre röret i förhållande till det nedre (y, z)
A, P = "Assets/Structures/Houses/Nordic/Villa60/Delar", "Prefabs/Structures/Houses/Nordic/Villa60/Delar"
MAT = ("SO_Smaobjekt_Svart", "{6D2BF14FFC8EF3F6}Assets/Props/Nordic/Smaobjekt/Data/SO_Smaobjekt_Svart.emat")


def filer():
    import garagegolv
    return garagegolv.filer({n: (A, P, n, [MAT], None) for n in ("Snoras_Villa60", "Snoras_Villa60_Lang")})


def blender(ut):
    import bmesh, bpy, math
    from mathutils import Vector
    B = lambda p: Vector((p[0], p[2], p[1]))                                                              # noqa: E731
    for namn, bak in (("Snoras_Villa60", BAK), ("Snoras_Villa60_Lang", LANG)):
        bpy.ops.wm.read_factory_settings(use_empty=True); mat = bpy.data.materials.new(MAT[0])
        for lod, kant in enumerate((8, 5, 3)):
            me = bpy.data.meshes.new(f"{namn}_LOD{lod}"); ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(mat)
            bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
            for sida, linje in ((1, FRAM), (-1, bak)):
                linje = linje if lod < 2 else [linje[0], linje[-1]]
                linje = [(linje[0][0] - UT, *linje[0][1:])] + linje[1:-1] + [(linje[-1][0] + UT, *linje[-1][1:])]
                for dy, dz in ((0, 0), OVRE[sida]):
                    ring = [[bm.verts.new(B((x, y + dy + R * math.sin(v), z + dz + R * math.cos(v)))) for v in (2 * math.pi * k / kant for k in range(kant))] for x, y, z in linje]
                    for i in range(len(ring) - 1):
                        for k in range(kant):
                            j = (k + 1) % kant; f = bm.faces.new((ring[i][k], ring[i][j], ring[i + 1][j], ring[i + 1][k])); f.smooth = True
                            for l, q in zip(f.loops, ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k))):
                                l[uv].uv = (linje[q[0]][0], q[1] / kant * .13)
                    for q in (ring[0], ring[-1]):
                        f = bm.faces.new([bm.verts.new(v.co) for v in q])
                        for l in f.loops:
                            l[uv].uv = (l.vert.co.y % 1, l.vert.co.z % 1)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for f in bm.faces:                                                                            # ändlocken är egna öar: normalen ut från huset
                if not f.smooth and f.normal.x * f.calc_center_median().x < 0:
                    f.normal_flip()
            bm.to_mesh(me); print(namn, lod, sum(len(f.verts) - 2 for f in bm.faces), "trianglar"); bm.free()
        for o in bpy.context.scene.objects:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{ut}/SO_{namn}.fbx", use_selection=True, object_types={"MESH"}, add_leaf_bones=False, bake_anim=False,
                                 apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")


if __name__ == "__main__":
    blender(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else print(filer())
