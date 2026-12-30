r"""blender -b --factory-startup --python tools\nyahus\genom.py -- <hus>   Vilka möbler och prydnader går genom en vägg, ett tak eller ett golv? Linjer genom varje föremåls låda (1,5 cm in) mot husets skal."""
import json, math, sys
from pathlib import Path
H = Path(__file__).resolve().parent; mapp = sys.argv[sys.argv.index("--") + 1]; src = H / mapp / "hela.py"; sys.path[:0] = [str(H), str(H / mapp)]
PRE = {"stad": "Sta_", "nat": "Nat_", "fyr": "Fyr_", "verkstad": "Verk_", "jakt": "Jakt_"}
import bpy, numpy as np  # noqa: E402,E401
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
kod = src.read_text(encoding="utf-8"); sys.argv = ["x", "--", "ingen", "prov"]; g = {"__name__": "genom", "__file__": str(src)}
exec(compile(kod[:kod.index("\nKAM = ")], str(src), "exec"), g)
plan = g["plan"]; I, PY = dict(plan.INNE), dict(plan.PYNT)
for k in I:
    for o in list(bpy.data.objects):
        if o.type == "MESH": bpy.data.objects.remove(o)
    plan.INNE, plan.PYNT = {k: [t for t in I[k] if t[0].startswith("Rum")]}, {k: []}; g["hus"](k, inne=True); bpy.context.view_layer.update()
    V, F = [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or (not o.data.name.startswith(("skal", "Sta_Rum", "dorr")) if mapp in ("stad", "nat") else "Slit" in o.data.name): continue
        n0 = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[n0 + i for i in p.vertices] for p in o.data.polygons]
    B = BVHTree.FromPolygons(V, F); print("SKAL", k, len(F))
    for lista, sort in ((I[k], 0), (PY[k], 1)):
        for t in lista:
            if t[0].startswith(("Rum", "Malning", "Skyltar", "Nat_")): continue
            fore = set(bpy.context.scene.objects); plan.INNE, plan.PYNT = {k: []}, {k: []}
            n, x, y, z, yaw = t
            if sort: (g["klocka"] if "Moraklocka" in n else g["prefab"])(n, x, y, z, yaw)
            elif n.startswith("spel:"): g["stall"](g["spelmodell"](g["SPARADE"][n[5:]]), x, y, z, yaw)
            else:
                f = g["FBX"] / (n if n.endswith(".blend") else f"SO_{n if n[:4] in ('Bst_', 'Fsk_', 'Sta_', 'Nat_') else PRE[mapp] + n}.blend"); f = f if f.exists() else g["W"].parents[1] / n
                g["stall"](g["modell"](f), x, y, z, yaw)
            bpy.context.view_layer.update(); tr = {}
            for o in set(bpy.context.scene.objects) - fore:
                if o.type != "MESH" or not len(o.data.vertices): continue
                P = np.array([v.co for v in o.data.vertices]); lo, hi = P.min(0), P.max(0); mi, d = (lo + hi) / 2, np.maximum((hi - lo) / 2 - .015, 0)
                for ax in (0, 1, 2):
                    a, b = [q for q in (0, 1, 2) if q != ax]
                    for s in (-1, 0, 1):
                        for u in (-1, 0, 1):
                            p = mi.copy(); p[a] += s * d[a]; p[b] += u * d[b]; q = p.copy(); p[ax] -= d[ax]; q[ax] += d[ax]; p_, q_ = o.matrix_world @ Vector(p), o.matrix_world @ Vector(q); L = (q_ - p_).length
                            if L < 1e-4: continue
                            h = B.ray_cast(p_, (q_ - p_) / L, L)
                            if h[0]: djup = min((h[0] - p_).length, (q_ - h[0]).length); tr[ax] = max(tr.get(ax, (0,))[0], round(djup, 3)), tuple(round(w, 2) for w in h[0])
            if tr and mapp not in ("stad", "nat"):                                               # lådan träffar: räkna föremålets egna punkter som ligger bakom väggen, sett från rummet framför föremålet
                a = math.radians(yaw); fr = Vector((math.sin(a), math.cos(a), 0)); bak, varst = 0, (0, None)
                for o in set(bpy.context.scene.objects) - fore:
                    if o.type != "MESH": continue
                    for v in list(o.data.vertices)[::3]:
                        q = o.matrix_world @ v.co; o_ = q + fr * .45 + Vector((0, 0, .05)); d = q - o_; h = B.ray_cast(o_, d.normalized(), d.length)
                        if h[0] and d.length - h[3] > .012: bak += 1; varst = max(varst, (round(d.length - h[3], 3), tuple(round(w, 2) for w in q)))
                print("BAKOM", k, n, bak, varst)
            if tr: print("GENOM", k, n.split("/")[-1], (x, y, z, yaw), {"xzy"[a]: v for a, v in tr.items()})
print("KLART")
