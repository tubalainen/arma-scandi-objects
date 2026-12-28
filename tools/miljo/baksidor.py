r"""Skjuter strålar utifrån mot varje FBX: träffas en yta från baksidan är den vänd fel (spelet ritar bara framsidan).
    blender.exe -b --factory-startup --python tools\miljo\baksidor.py -- <a.fbx> ..."""
import bpy, math, random, sys
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
fel = 0
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    for o in [o for o in bpy.data.objects if o.type == "MESH" and "LOD" in o.name.upper()]:
        me, W = o.data, o.matrix_world
        P = [W @ v.co for v in me.vertices]
        T = [tuple(p.vertices) for p in me.polygons]
        b = BVHTree.FromPolygons(P, T)
        N = W.to_3x3().inverted().transposed()
        lo, hi = [Vector(g(p[i] for p in P) for i in range(3)) for g in (min, max)]
        c, r, rng, bak, tot, ex = (lo + hi) / 2, (hi - lo).length, random.Random(1), Counter(), Counter(), {}
        for _ in range(20000):
            u, z = rng.uniform(0, 2 * math.pi), rng.uniform(-.1, 1)
            s = c + Vector((math.cos(u) * math.sqrt(1 - z * z), math.sin(u) * math.sqrt(1 - z * z), z)) * r
            m = Vector(rng.uniform(lo[i], hi[i]) for i in range(3))
            p, n, i, _d = b.ray_cast(s, (m - s).normalized())
            if p is None:
                continue
            q = me.polygons[i]
            k = me.materials[q.material_index].name if me.materials else "-"
            tot[k] += 1
            if (N @ q.normal).dot(m - s) > 0:
                bak[k] += 1
                ex.setdefault(k, [round(x, 2) for x in p])
        for k in tot:
            print("BAKSIDOR", f.replace("\\", "/").split("/")[-1], o.name, k, f"{bak[k]}/{tot[k]}", ex.get(k, ""))
