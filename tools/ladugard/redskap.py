r"""Egna handredskap till ladugården: spade, gödselgrep, hötjuga, spannmålsskyffel.

    blender.exe -b --factory-startup --python tools\ladugard\redskap.py -- <utmapp>

Origo vid väggen: x mitt, y 0 nederkant, +z ut från väggen; hängda med huvudet uppåt. En FBX per redskap.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
V = Vector


class Tool:
    def __init__(s, name):
        s.name, s.f = name, []

    def tube(s, pts, r, m, n=8):
        """Rör genom punkterna; r är ett tal eller en lista."""
        pts = [V(p) for p in pts]
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        ring = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized()
            b = d.cross(a)
            ring.append([p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * rs[i] for k in range(n)])
        ln = 0
        for i in range(len(pts) - 1):
            l2 = ln + (pts[i + 1] - pts[i]).length
            for k in range(n):
                k2 = (k + 1) % n
                s.f.append(([ring[i][k], ring[i][k2], ring[i + 1][k2], ring[i + 1][k]], m, [(ln / 2, k / n * .1), (ln / 2, (k + 1) / n * .1), (l2 / 2, (k + 1) / n * .1), (l2 / 2, k / n * .1)]))
            ln = l2
        s.f.append((ring[0][::-1], m, None))
        s.f.append((ring[-1], m, None))

    def sheet(s, grid, t, m):
        """Plåt av ett rutnät av punkter (rader nedifrån och upp), båda sidor och kanter; t = tjocklek i z."""
        R, C = len(grid), len(grid[0])
        for side in (0, 1):
            g = [[V(p) + V((0, 0, t * side)) for p in row] for row in grid]
            for i in range(R - 1):
                for j in range(C - 1):
                    q = [g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]]
                    s.f.append((q if side else q[::-1], m, None))
        rim = [grid[0][j] for j in range(C)] + [grid[i][-1] for i in range(1, R)] + [grid[-1][j] for j in range(C - 2, -1, -1)] + [grid[i][0] for i in range(R - 2, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]):
            a, b = V(a), V(b)
            s.f.append(([a, b, b + V((0, 0, t)), a + V((0, 0, t))], m, None))

    def export(s):
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        B = lambda p: (p[0], p[2], p[1])                               # noqa: E731
        lo = [min(p[k] for q, _, _ in s.f for p in q) for k in range(3)]
        hi = [max(p[k] for q, _, _ in s.f for p in q) for k in range(3)]
        mats = sorted({m for _, m, _ in s.f})

        def ob(nm, faces, mt):
            me = bpy.data.meshes.new(nm)
            o = bpy.data.objects.new(nm, me)
            bpy.context.scene.collection.objects.link(o)
            for m in mt:
                me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
            bm = bmesh.new()
            lay = bm.loops.layers.uv.new("UVMap")
            vs = {}
            for q, m, uv in faces:
                pv = [vs.setdefault(tuple(round(c, 5) for c in p), None) or vs.__setitem__(tuple(round(c, 5) for c in p), bm.verts.new(B(p))) or vs[tuple(round(c, 5) for c in p)] for p in q]
                if len(set(pv)) < 3 or bm.faces.get(pv):
                    continue
                f = bm.faces.new(pv)
                f.material_index, f.smooth = mt.index(m), True
                for lp, p, i in zip(f.loops, q, range(9)):
                    lp[lay].uv = uv[i] if uv else (p[0] / 2, (p[1] + p[2]) / 2)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40):
                    e.smooth = False
            bm.to_mesh(me)
            bm.free()
            return o
        ob(f"{s.name}_LOD0", s.f, mats)
        x0, y0, z0 = lo
        x1, y1, z1 = hi
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
        ob(f"UTM_{s.name}", [([c[i] for i in q], "wood_EA270CE454C419FD", None) for q in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 3, 7, 4), (1, 2, 6, 5))],
           ["wood_EA270CE454C419FD"])["usage"] = "BuildingFireView"
        for o in bpy.data.objects:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f"{OUT}/SO_{s.name}.fbx", use_selection=True, object_types={"MESH"}, use_custom_props=True, add_leaf_bones=False,
                                 bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
        print("REDSKAP", s.name, "gränser", [round(v, 3) for v in lo + hi], "tris", sum(len(p.vertices) - 2 for p in bpy.data.objects[f"{s.name}_LOD0"].data.polygons))


def shaft(t, y0, y1, z=.035, r=.016):
    t.tube([(0, y0, z), (0, (y0 + y1) / 2, z), (0, y1, z)], [r * .95, r * 1.05, r], t.name_m("Tra"))


Tool.name_m = lambda s, k: f"SO_{s.name}_{k}"
bpy.ops.wm.read_factory_settings(use_empty=True)

t = Tool("Spade")                                                     # rak trädgårdsspade med T-handtag
shaft(t, .02, .84)
t.tube([(-.06, .02, .035), (.06, .02, .035)], .017, t.name_m("Tra"))
t.tube([(0, .70, .035), (0, .86, .035), (0, .97, .033)], [.021, .021, .012], t.name_m("Stal"))
t.sheet([[(x * w, y, .024 + .016 * (x * 2) ** 2) for x in (-.5, -.25, 0, .25, .5)] for y, w in ((.86, .17), (.88, .185), (1.02, .185), (1.12, .17), (1.17, .13), (1.19, .06))], .004, t.name_m("Stal"))
t.export()

t = Tool("Grep")                                                      # gödselgrep, fyra böjda klor
shaft(t, 0, 1.22)
t.tube([(0, 1.10, .035), (0, 1.26, .035)], .020, t.name_m("Stal"))
t.tube([(-.10, 1.30, .035), (-.05, 1.265, .035), (.05, 1.265, .035), (.10, 1.30, .035)], .008, t.name_m("Stal"), 6)
for x in (-.10, -.034, .034, .10):
    t.tube([(x, 1.30 if abs(x) > .05 else 1.265, .035), (x * 1.08, 1.40, .040), (x * 1.08, 1.50, .056), (x * 1.0, 1.60, .088)], [.007, .007, .006, .002], t.name_m("Stal"), 6)
t.export()

t = Tool("Hotjuga")                                                   # hötjuga, tre långa smala klor
shaft(t, 0, 1.45, r=.015)
t.tube([(0, 1.34, .035), (0, 1.48, .035)], .019, t.name_m("Stal"))
for x in (-1, 0, 1):
    t.tube([(0, 1.47, .035), (.075 * x, 1.52, .035), (.095 * x, 1.62, .046), (.09 * x, 1.80, .085)], [.006, .006, .005, .002], t.name_m("Stal"), 6)
t.export()

t = Tool("Skyffel")                                                   # bred spannmålsskyffel med kanter
shaft(t, 0, 1.00)
t.tube([(-.055, .0, .035), (.055, .0, .035)], .016, t.name_m("Tra"))
t.tube([(0, .88, .035), (0, 1.08, .030)], [.020, .017], t.name_m("Plat"))
t.sheet([[(x * w, y, .022 + (.055 if abs(x) == .5 else 0) * k) for x in (-.5, -.44, 0, .44, .5)] for y, w, k in ((1.02, .24, 1.0), (1.06, .33, 1.0), (1.25, .36, .8), (1.44, .37, .35))], .004, t.name_m("Plat"))
t.export()
