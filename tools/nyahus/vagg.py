r"""blender -b --factory-startup --python tools\nyahus\vagg.py -- <hus>   Platta saker: tavlor, skyltar, affischer och hyllor som skär in i väggen, skyms eller svävar.
Varje grafikyta provas i 5x5 punkter: något framför (inom 35 cm) = SKYMD, inget bakom (inom 4 cm) = SVÄVAR. Väggsaker utan bild provas från ryggen."""
import math, sys
from pathlib import Path
H = Path(__file__).resolve().parent; mapp = sys.argv[sys.argv.index("--") + 1]; src = H / mapp / "hela.py"; sys.path[:0] = [str(H), str(H / mapp)]
import bpy, numpy as np  # noqa: E402,E401
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
kod = src.read_text(encoding="utf-8"); sys.argv = ["x", "--", "fram" if mapp == "brand" else "ingen", "prov"]; g = {"__name__": "vagg", "__file__": str(src)}
UT = ("Gardin", "Fonster", "Byra", "Duk", "duk", "Bok", "bok", "Mugg", "Tidning", "Matta", "Sang", "Kudd", "Soff", "Stol")   # tyger och böcker ligger omlott av sig själva
GRAF = ("graf", "Grafik", "duk_", "affisch", "Affisch")


def prova(k):
    bpy.context.view_layer.update(); V, F, A = [], [], []; G = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not len(o.data.polygons) or max(o.dimensions) > 300 or "Slit" in o.data.name: continue
        M = o.matrix_world; n0 = len(V); V += [M @ v.co for v in o.data.vertices]; ms = [m.name if m else "" for m in o.data.materials]
        for f in o.data.polygons:
            m = ms[f.material_index] if ms else ""
            if any(q in m for q in ("_ptegel", "_pputs", "_pplat", "_pgolv", "_pdekal", "_pinne", "_pmobel", "_pute", "_pstig", "_pmur", "fasadsmuts")): continue
            if any(q in m for q in GRAF) and len(f.vertices) in (3, 4) and f.area > .008 and abs((M.to_3x3() @ f.normal).normalized().z) < .5 and not any(q in o.data.name for q in UT): G.append((o.data.name, len(F), [n0 + i for i in f.vertices]))
            F.append([n0 + i for i in f.vertices]); A.append(o.data.name)
    B = BVHTree.FromPolygons(V, F); ut = {}; ant = 0
    for n, fi, ix in G:
        P = [V[i] for i in ix]; nv = (P[1] - P[0]).cross(P[2] - P[0]).normalized(); ant += 1; c = sum(P, Vector()) / len(P)
        S = [(P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v for u in (.03, .25, .5, .75, .97) for v in (.03, .25, .5, .75, .97)] if len(P) == 4 else [c + (p - c) * .9 for p in P] + [c]
        sk, sv = {}, 0
        for q in S:
            h = B.ray_cast(q + nv * .35, -nv, .3497)
            if h[0]: sk[A[h[2]]] = max(sk.get(A[h[2]], (0,)), (1, round(.35 - h[3], 4))) if A[h[2]] not in sk else (sk[A[h[2]]][0] + 1, min(sk[A[h[2]]][1], round(.35 - h[3], 4)))
            h = B.ray_cast(q - nv * .0008, -nv, .04)
            if not h[0]: sv += 1
        if sk and max(s[0] for s in sk.values()) >= max(2, len(S) * .1): ut[(n, "SKYMD", tuple(round(w, 2) for w in (c.x, c.z, c.y)))] = sk
        if sv >= len(S) * .12: ut[(n, "SVÄVAR", tuple(round(w, 2) for w in (c.x, c.z, c.y)))] = f"{sv} av {len(S)}, yta {sum(((P[i] - P[0]).cross(P[i + 1] - P[0])).length / 2 for i in range(1, len(P) - 1)):.3f}"
    print("VAGG", k, "grafikytor", ant, "fel", len(ut)); [print("  ", *a, b) for a, b in sorted(ut.items(), key=str)]
    # ryggen på väggsaker: punkterna närmast y = 0
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not len(o.data.vertices) or not o.data.name.startswith("SO_") or any(q in o.data.name for q in ("Slit", "Fasad", "Rum", "Malning", "Skyltar", "Nat_S", "Nat_N", "Tillbygge", "Fonster", "Smygar", "Port", "Matta", "matta")): continue
        P = np.array([v.co for v in o.data.vertices]); w = o.matrix_world.translation; R_ = o.matrix_world.to_3x3()
        if P[:, 1].min() < -.03 or P[:, 1].min() > .03 or P[:, 2].min() > -.02 and P[:, 2].min() < .03 and P[:, 2].min() > -.02 and w.z < .9 or P[:, 1].max() > .6: continue
        fr = R_ @ Vector((0, 1, 0)); r = P[P[:, 1] < P[:, 1].min() + .006]; r = r[:: max(1, len(r) // 24)]; d = []
        for p in r:
            q = o.matrix_world @ Vector(p) - fr * .0015; h = B.ray_cast(q, -fr, .3); b = B.ray_cast(q + fr * .30, -fr, .297); d.append(h[3] if h[0] else .3)
        if np.median(d) > .02: print("   RYGG", o.data.name, tuple(round(v, 2) for v in (w.x, w.z, w.y)), "mellanrum", round(float(np.median(d)), 3))


if mapp == "brand":
    exec(compile(kod[:kod.index("\nKAM = ")], str(src), "exec"), g); prova("brand")
else:
    exec(compile(kod[:kod.index("\nKAM = ")], str(src), "exec"), g)
    for k in g["HUS"]:
        for o in list(bpy.data.objects):
            if o.type == "MESH": bpy.data.objects.remove(o)
        g["hus"](k); prova(k)
        if mapp != "jakt" and mapp != "stad" and mapp != "nat": continue
print("KLART")
