"""Slitagets LOD1 och LOD2: samma yta med så få trianglar som möjligt.

Slitaget ligger tätt utanpå spelets väggar och ärver alla deras småtrianglar. Trianglar i samma plan, med samma ytmaterial och samma
räta bildkoordinater slås ihop till ett område, kanten förenklas och området delas om. Bilden ligger kvar på millimetern.
LOD0 rörs inte. Rundade ytor (torn) slås bara ihop inom varje plan sida."""
import math
from collections import defaultdict
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
#          plan (m)  bild     kant (m)  minsta hål och bit (m2)
NIVA = {1: (.0012, .0006, .003, .0), 2: (.003, .0015, .02, .02)}


def _tri(F):
    """[(P 3x3, U 3x2, n, N 3x3 eller None)] av månghörningar."""
    for P, U, n, m, L, N in F:
        for i in range(1, len(P) - 1):
            k = (0, i, i + 1); p = np.array([P[j] for j in k], float)
            if np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) > 1e-9: yield p, np.array([U[j] for j in k], float), np.array(n, float), None if N is None else np.array([N[j] for j in k], float)


def _bas(n):
    a = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); return a, np.cross(n, a)


def _grupper(T, plan, bild):
    """Trianglar med samma plan och samma avbildning från läge till bild, störst först."""
    A = np.array([np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) for p, *_ in T]); rutor = defaultdict(list)
    for i in np.argsort(-A):
        p, u, n, N = T[i]; g = np.cross(p[1] - p[0], p[2] - p[0]); g /= np.linalg.norm(g); g = g if g @ n >= 0 else -g; traff = None
        for k in rutor[tuple(np.round(g, 1))]:
            if k["n"] @ g > .9995 and np.abs(p @ k["n"] - k["d"]).max() < plan and np.abs(k["v"](p) - u).max() < bild and (N is None) == (k["N"] is None): traff = k; break
        if traff is None:
            a, b = _bas(g); q = np.c_[p @ a, p @ b, np.ones(3)]; M = np.linalg.solve(q, u)
            traff = {"n": g, "d": float((p @ g).mean()), "a": a, "b": b, "v": lambda x, a=a, b=b, M=M: np.c_[x @ a, x @ b, np.ones(len(x))] @ M, "N": None if N is None else (p, N), "I": []}
            K = {tuple(np.round(g, 1))} | {tuple(np.round(g + np.array((x, y, z)) * .02, 1) + 0.) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)}
            for r in {tuple(float(c) + 0. for c in k) for k in K}: rutor[r].append(traff)
        traff["I"].append(i)
    return list({id(k): k for v in rutor.values() for k in v}.values())


def _yta(r): x, y = r[:, 0], r[:, 1]; return .5 * float(x @ np.roll(y, -1) - y @ np.roll(x, -1))


def _enkel(r, tol):
    """Douglas-Peucker på en sluten slinga: bara punkter som redan finns blir kvar."""
    n = len(r)
    if n < 4: return r
    def dp(I):
        if len(I) < 3: return I
        a, b = r[I[0]], r[I[-1]]; d = b - a; L = np.linalg.norm(d); q = r[I[1:-1]] - a; e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-9 else np.linalg.norm(q, axis=1); j = int(e.argmax())
        return dp(I[:j + 2])[:-1] + dp(I[j + 1:]) if e[j] > tol else [I[0], I[-1]]
    i = int(np.linalg.norm(r - r.mean(0), axis=1).argmax()); I = [(i + k) % n for k in range(n)]; j = int(np.linalg.norm(r[I] - r[I[0]], axis=1).argmax()); return r[dp(I[:j + 1])[:-1] + dp(I[j:] + [I[0]])[:-1]]


def _cdt(V, E, F):
    v, e, f, _, _, of = delaunay_2d_cdt([Vector(p) for p in V], E, F, 0, 2e-4); return np.array([tuple(p) for p in v]).reshape(-1, 2), f, of


def _slingor(v, F):
    """Områdets kant som slutna slingor, med ytan till vänster."""
    K = {}
    for f in F:
        for a, b in zip(f, [*f[1:], f[0]]): K[(a, b)] = 1
    ut = defaultdict(list)
    for a, b in K:
        if (b, a) not in K: ut[a].append(b)
    R = []
    while ut:
        a = next(iter(ut)); r = [a]
        while True:
            c = r[-1]; val = ut[c]
            if len(val) > 1 and len(r) > 1:                                                     # två slingor möts i en punkt: sväng skarpast, så att de inte korsar varandra
                d = v[c] - v[r[-2]]; val.sort(key=lambda q: (math.atan2(*reversed(v[q] - v[c])) - math.atan2(*reversed(-d))) % (2 * math.pi))
            b = val.pop(0)
            if not val: del ut[c]
            if b == a: break
            r.append(b)
        R.append(v[r])
    return R


def _inne(p, R):
    s = False
    for r in R:
        x, y = r[:, 0], r[:, 1]; X, Y = np.roll(x, -1), np.roll(y, -1); q = (y > p[1]) != (Y > p[1]); s ^= bool((np.count_nonzero(p[0] < (X[q] - x[q]) * (p[1] - y[q]) / (Y[q] - y[q]) + x[q])) % 2)
    return s


def _omrade(P2, tol, minst):
    """Trianglar i planet (Nx3x2) -> (punkter, trianglar) för samma område."""
    P2 = np.array([t if _yta(t) > 0 else t[::-1] for t in P2]); v, f, _ = _cdt(P2.reshape(-1, 2), [(3 * i + a, 3 * i + (a + 1) % 3) for i in range(len(P2)) for a in range(3)], []); D = np.roll(P2, -1, 1) - P2
    def tackt(c): q = c - P2; return bool((D[..., 0] * q[..., 1] - D[..., 1] * q[..., 0] > -1e-9).all(1).any())      # Blenders egen uppgift om ursprung läcker ut i fönsterhålen när trianglar är smalare än toleransen
    f = [g for g in (g if _yta(v[g]) > 0 else g[::-1] for g in map(list, f)) if tackt(v[g].mean(0))]
    R = [r for r in _slingor(v, f) if abs(_yta(r)) > max(minst, 1e-6)]
    def dela(tol):
        Q = [q for q in (_enkel(r, tol) for r in R) if len(q) > 2 and abs(_yta(q)) > 1e-6]
        if not Q: return None
        V, E = [], []
        for q in Q: n = len(V); V += list(q); E += [(n + i, n + (i + 1) % len(q)) for i in range(len(q))]
        v, f, _ = _cdt(V, E, []); f = [g for g in map(list, f) if abs(_yta(v[g])) > 1e-8 and _inne(v[g].mean(0), Q)]; return v, f
    return dela(tol)


def glesa(F, l, namn=""):
    plan, bild, tol, minst = NIVA[l]; per, ut = defaultdict(list), []; rapport = [0, 0, 0., 0.]; A_ = lambda p: np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2
    for f in F:
        if l == 1 or "pinne" not in f[3]: per[f[3]].append(f)                          # LOD2 syns från ungefär 80 m. Där byter spelet själv rummen mot en förenklad modell (INT_MLOD)
    for m, G in sorted(per.items()):
        T = list(_tri(G)); rapport[0] += len(T)
        for k in _grupper(T, plan, bild):
            P = np.array([T[i][0] for i in k["I"]]); a, b = k["a"], k["b"]; fore = sum(np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2 for p in P); n = tuple(k["n"]); rapport[2] += fore
            O = _omrade(np.stack([P @ a, P @ b], -1), tol, minst) if len(P) > 1 or minst else None
            if len(P) > 1 or minst:
                if O is None or not O[1]:
                    if minst and fore <= minst * 2: continue
                    O = None
            V = None if k["N"] is None else (P.reshape(-1, 3), np.concatenate([T[i][3] for i in k["I"]])); nv = lambda p: None if V is None else [tuple(map(float, V[1][np.linalg.norm(V[0] - q, axis=1).argmin()])) for q in p]          # runda ytor: normalen från närmaste ursprungliga hörn
            if O is None or len(O[1]) >= len(P): Q = [(p, T[i][1]) for p, i in zip(P, k["I"])]
            else:
                X = O[0][:, :1] * a + O[0][:, 1:] * b + k["n"] * k["d"]; U = k["v"](X); Q = [(X[g], U[g]) for g in O[1]]
            for p, u in Q: ut.append(([tuple(map(float, q)) for q in p], [tuple(map(float, q)) for q in u], n, m, (l,), nv(p))); rapport[1] += 1; rapport[3] += np.linalg.norm(np.cross(p[1] - p[0], p[2] - p[0])) / 2
    print(f"   SLITLOD{l} {namn}: {rapport[0]} -> {rapport[1]} trianglar, yta {rapport[2]:.1f} -> {rapport[3]:.1f} m2", flush=True); return ut


def om(blend, ut):
    """En färdig modell: LOD1 och LOD2 byts ut, LOD0 och allt annat sparas som det var."""
    import bmesh, bpy
    from pathlib import Path
    namn = Path(blend).stem; bpy.ops.wm.open_mainfile(filepath=str(blend)); antal = []; G = {}
    for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and "_LOD" in o.name), key=lambda o: o.name):
        l = int(o.name[-1]); me = o.data
        if l in (1, 2):
            uv = me.uv_layers[0].data; cn = me.corner_normals; F = []
            for p in me.polygons:
                I = list(p.loop_indices); F.append(([tuple(me.vertices[me.loops[i].vertex_index].co) for i in I], [tuple(uv[i].uv) for i in I], tuple(p.normal), me.materials[p.material_index].name, (l,), [tuple(cn[i].vector) for i in I] if p.use_smooth else None))
            F = glesa(F, l, namn); G[l] = F; bm = bmesh.new(); lag = bm.loops.layers.uv.new("UVMap"); nor = []; M = {m.name: i for i, m in enumerate(me.materials)}
            for P, U, n, m, _, N in F:
                mjuk = N is not None; N = N or [n] * 3
                if (Vector(P[1]) - Vector(P[0])).cross(Vector(P[2]) - Vector(P[0])).dot(Vector(n)) < 0: P, U, N = P[::-1], U[::-1], N[::-1]
                f = bm.faces.new([bm.verts.new(v) for v in P]); f.material_index, f.smooth = M[m], mjuk
                for h, u in zip(f.loops, U): h[lag].uv = u
                nor += N
            ny = bpy.data.meshes.new(me.name + "_"); [ny.materials.append(m) for m in me.materials]; bm.to_mesh(ny); bm.free(); ny.normals_split_custom_set(nor); ny.update(); o.data = ny; me = ny
        antal.append(sum(len(p.vertices) - 2 for p in me.polygons))
    for o in bpy.context.scene.objects: o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(Path(ut) / f"{namn}.fbx"), use_selection=True, object_types={"MESH", "EMPTY"}, use_custom_props=True, add_leaf_bones=False, bake_anim=False, apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE")
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(ut) / f"{namn}.blend")); print("OM", namn, antal, flush=True)


if __name__ == "__main__":                                                                      # blender -b --factory-startup --python tools/nyahus/slitlod.py -- <ut-mapp> <fil.blend> ...
    import sys
    a = sys.argv[sys.argv.index("--") + 1:]; [om(b, a[0]) for b in a[1:]]
