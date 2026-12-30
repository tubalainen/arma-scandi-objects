r"""Larmjackornas fall: en sydd kropp med ärmar hängs på en galge och får falla med tygsimulering.   blender -b --factory-startup --python tools\nyahus\brand\jacka.py -- <0..3>, sedan  python tools\nyahus\brand\jacka_ihop.py
-> tools\nyahus\brand\jackor.npz: per jacka P/F i tre detaljnivåer, plus remsor (reflexer, knäppning, fickor) som följer vecken. Origo = hanken, z uppåt, framsidan mot +y."""
import math, random, sys
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, noise, kdtree
H = Path(__file__).resolve().parent; ut = {}
sin, cos, pi = math.sin, math.cos, math.pi


def loft(bm, S, n=28):
    Q = [[bm.verts.new((x + a * cos(2 * pi * i / n), y + b * sin(2 * pi * i / n), z)) for i in range(n)] for x, y, z, a, b in S]
    for a, b in zip(Q, Q[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(Q[0][::-1]), bm.faces.new(Q[-1])


def arm(bm, P, n=18):
    Q = []
    for i, (p, r) in enumerate(P):
        p = Vector(p); t = (Vector(P[min(i + 1, len(P) - 1)][0]) - Vector(P[max(i - 1, 0)][0])).normalized(); u = t.cross(Vector((0, 1, 0))).normalized(); v = t.cross(u)
        Q.append([bm.verts.new(p + u * r * cos(2 * pi * k / n) + v * r * .92 * sin(2 * pi * k / n)) for k in range(n)])
    for a, b in zip(Q, Q[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(Q[0][::-1]), bm.faces.new(Q[-1])


for nr in [int(sys.argv[-1])]:
    rnd = random.Random(40 + nr); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; bm = bmesh.new(); L = .84 + .02 * (nr % 3)
    loft(bm, [(0, 0, -L, .272, .100), (0, 0, -L * .8, .266, .104), (0, 0, -L * .55, .258, .106), (0, 0, -.30, .252, .104), (0, 0, -.19, .240, .092), (0, 0, -.135, .195, .076), (0, -.004, -.10, .125, .064), (0, -.006, -.075, .088, .060), (0, -.004, -.02, .084, .058), (0, 0, .008, .088, .062)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("k"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("k", me); sc.collection.objects.link(o)
    for s in (-1, 1):                                                                                          # ärmar från axeln, lite framåt och olika långt ut
        b = bmesh.new(); u, fr = .318 + .02 * rnd.random(), .02 + .05 * rnd.random(); arm(b, [((s * .13, 0, -.150), .060), ((s * .205, 0, -.178), .078), ((s * .262, .002, -.25), .080), ((s * u, fr * .3, -.42), .074), ((s * (u + .008), fr * .7, -.58), .068), ((s * (u + .004), fr, -.735), .062)]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        m2 = bpy.data.meshes.new("a"); b.to_mesh(m2); b.free(); a = bpy.data.objects.new("a", m2); sc.collection.objects.link(a); a.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    r = o.modifiers.new("r", "REMESH"); r.mode, r.voxel_size = "VOXEL", .0125; bpy.ops.object.modifier_apply(modifier="r")
    m = o.modifiers.new("s", "SMOOTH"); m.factor, m.iterations = .5, 6; bpy.ops.object.modifier_apply(modifier="s")
    V0 = [v.co.copy() for v in o.data.vertices]
    for v in o.data.vertices: v.co += v.normal * .004 * noise.noise(v.co * 9 + Vector((nr * 7, 0, 0)))
    pin = o.vertex_groups.new(name="pin")
    for v, c in zip(o.data.vertices, V0): w = max(0, min(1, (c.z + .185) / .03)) * (1 if abs(c.x) < .19 else max(0, 1 - (abs(c.x) - .19) / .03)); pin.add([v.index], w, "REPLACE")
    c = o.modifiers.new("c", "CLOTH"); q = c.settings; q.quality, q.mass, q.air_damping = 9, .45, 3; q.tension_stiffness = q.compression_stiffness = 28; q.shear_stiffness, q.bending_stiffness, q.bending_damping = 12, 1.6, 1.; q.vertex_group_mass = "pin"; q.pin_stiffness = 1; q.shrink_min = -.055
    k = c.collision_settings; k.use_collision, k.distance_min, k.use_self_collision, k.self_distance_min, k.collision_quality = True, .004, True, .004, 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -.170, -.5)); g = bpy.context.object; g.scale = (2, .10, 2); g.modifiers.new("x", "COLLISION")       # ryggplåten bakom
    sc.frame_start, sc.frame_end = 1, 55; c.point_cache.frame_end = 55
    for f in range(1, 56): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); hm = bpy.data.meshes.new_from_object(e); V1 = [v.co.copy() for v in hm.vertices]; N1 = [v.normal.copy() for v in hm.vertices]
    kd = kdtree.KDTree(len(V0)); [kd.insert(p, i) for i, p in enumerate(V0)]; kd.balance()
    from mathutils.bvhtree import BVHTree
    orig = bpy.data.meshes["k"]; tri = [list(p.vertices) for p in hm.polygons]; rest = BVHTree.FromPolygons(V0, tri)

    def folj(p, d, ut_):
        """Punkten på viloformen (stråle p -> d) -> läget efter fallet, ut_ meter utanför tyget."""
        h = rest.ray_cast(p, d, .5)
        if h[0] is None: h = rest.find_nearest(p)
        s, w = Vector(), 0; n = Vector()
        for co, i, a in kd.find_n(h[0], 6): t = 1 / (a + .002); s += V1[i] * t; n += N1[i] * t; w += t
        return s / w + n.normalized() * ut_
    D = {}
    for z in (-L + .055, -L * .56): D[f"band{len(D)}"] = np.array([[folj(Vector((.0, 0, z + j * .025)), Vector((cos(t) , sin(t) * .5, 0)).normalized(), .0045) for j in range(3)] for t in (2 * pi * i / 30 for i in range(31))])
    for s in (-1, 1): cx, cy = s * (.318 + .014), .03; z = -.60; D[f"arm{s}"] = np.array([[folj(Vector((cx, cy, z + j * .025)), Vector((cos(t), sin(t), 0)), .004) for j in range(3)] for t in (2 * pi * i / 14 for i in range(15))])
    fram = lambda x, z, u: folj(Vector((x, .30, z)), Vector((0, -1, 0)), u)
    D["blixt"] = np.array([[fram(x, -L + .02 + (L - .13) * i / 16, .005) for x in (-.012, .034)] for i in range(17)])
    for s in (-1, 1):
        x = s * .135; D[f"ficka{s}"] = np.array([[fram(x + (u - .5) * .15, -L * .86 + .17 * v, .009 - .005 * (u in (0, 1) or v == 0)) for v in (0, .15, .5, .85, 1)] for u in (0, .1, .5, .9, 1)]); D[f"lock{s}"] = np.array([[fram(x + (u - .5) * .158, -L * .86 + .125 + .055 * v, .014 - .004 * (u in (0, 1))) for v in (0, .5, 1)] for u in (0, .1, .5, .9, 1)])
    D["radio"] = np.array([[fram(-.125 + (u - .5) * .075, -.36 + .11 * v, .022 if (0 < u < 1 and 0 < v < 1) else .003) for v in (0, .06, .94, 1)] for u in (0, .08, .92, 1)])
    for l, kvot in enumerate((2400, 800, 220)):
        w = bpy.data.objects.new("w", hm.copy()); sc.collection.objects.link(w); bpy.ops.object.select_all(action="DESELECT"); w.select_set(True); bpy.context.view_layer.objects.active = w
        t = w.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.modifier_apply(modifier="t"); d = w.modifiers.new("d", "DECIMATE"); d.ratio = kvot / len(w.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
        ut[f"P{nr}_{l}"] = np.array([v.co for v in w.data.vertices], "f4"); ut[f"F{nr}_{l}"] = np.array([list(p.vertices) for p in w.data.polygons], "i4")
    for n, a in D.items(): ut[f"{n}_{nr}"] = a.astype("f4")
    A = ut[f"P{nr}_0"]; print("JACKA", nr, len(V0), "punkter", A.min(0).round(3), A.max(0).round(3), flush=True)
np.savez_compressed(H.parents[2] / f".tmp/nyahus/jacka_{sys.argv[-1]}.npz", **ut)
