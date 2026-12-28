r"""Gör LOD1 av inredningen: niva >= 1, hopsvetsat per material och förenklat (Decimate, UV följer med).
    blender.exe -b --factory-startup --python tools\kioskinrede\lod.py -- <mapp med inredning.npz> [andel]
-> tools\kioskinrede\inredning.npz: P U N M L S KOL som från baka.py, L = 0 (LOD0), 1 (LOD1), 2 (LOD2); varje nivå ligger färdig för sig."""
import math, sys
from pathlib import Path
import bmesh, bpy, numpy as np
ARG = sys.argv[sys.argv.index("--") + 1:]
D = np.load(Path(ARG[0]) / "inredning.npz")
ANDEL = float(ARG[1]) if len(ARG) > 1 else .34
P, U, N, M, L, S = (D[k] for k in "PUNMLS")
B = np.concatenate([[0], np.cumsum(S.astype(np.int64))])
ut = {k: [] for k in "PUNMLS"}


def lagg(p, u, n, m, l):
    for k, v in zip("PUNMLS", (p, u, n, m, l, len(p))):
        ut[k].extend(v) if k in "PUN" else ut[k].append(v)


for niva, val in ((0, L >= 0), (2, (L == 2) | (M == "InredC")), (1, (L >= 1) & ((M == "InredGrafik") | (M == "InredLjus") | (M == "Glas") | (L == 3)))):
    for i in np.nonzero(val)[0]:
        a, b = B[i], B[i + 1]
        lagg(P[a:b], U[a:b], N[a:b], M[i], niva)
bpy.ops.wm.read_factory_settings(use_empty=True)
for mat in ("InredA", "InredB"):
    bm = bmesh.new()
    lag = bm.loops.layers.uv.new("UVMap")
    for i in np.nonzero((L >= 1) & (L < 3) & (M == mat))[0]:
        a, b = B[i], B[i + 1]
        f = bm.faces.new([bm.verts.new(p) for p in P[a:b].tolist()])
        for l, q in zip(f.loops, U[a:b].tolist()):
            l[lag].uv = q
    n0 = sum(len(f.verts) - 2 for f in bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    me = bpy.data.meshes.new(mat)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(mat, me)
    bpy.context.scene.collection.objects.link(o)
    q = o.modifiers.new("d", "DECIMATE")
    q.ratio, q.use_collapse_triangulate = ANDEL, True
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(40))
    uv = me.uv_layers[0].data
    nor = me.corner_normals
    k = 0
    for p in me.polygons:
        if p.area > 1e-9:
            lagg([tuple(me.vertices[v].co) for v in p.vertices], [tuple(uv[j].uv) for j in p.loop_indices], [tuple(nor[j].vector) for j in p.loop_indices], mat, 1)
            k += len(p.vertices) - 2
    print(mat, "LOD1", n0, "->", k)
np.savez_compressed(Path(__file__).with_name("inredning.npz"), P=np.array(ut["P"], np.float32), U=np.array(ut["U"], np.float32), N=np.array(ut["N"], np.float32),
                    M=np.array(ut["M"]), L=np.array(ut["L"], np.int8), S=np.array(ut["S"], np.int16), KOL=D["KOL"])
for n in (0, 1, 2):
    print("LOD", n, sum(s - 2 for s, l in zip(ut["S"], ut["L"]) if l == n))
print("LOD OK")
