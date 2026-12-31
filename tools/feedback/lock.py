r"""Letar trasiga lock i alla byggda FBX (ärende 53): lock vars kant korsar sig själv ritas som en vikt yta med hål.

    blender.exe -b --factory-startup --python tools\feedback\lock.py -- <ut.txt> <fil.fbx> [...]
Per LOD0: KORSAR = plan yta där grannytor i samma plan är vända åt olika håll (cm2)."""
import sys
from collections import defaultdict
import bpy, numpy as np

ut, filer = (lambda a: (a[0], a[1:]))(sys.argv[sys.argv.index("--") + 1:])
rader = []
for f in filer:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.import_scene.fbx(filepath=f)
    except Exception as e:
        rader.append(f"FEL {f} {e!r}"[:200]); continue
    for x in bpy.data.objects:
        N = x.name.upper()
        if x.type != "MESH" or N.startswith(("UTM_", "UCX_", "UBX_", "USP_", "UCS_", "UCL_")) or "_LOD" in N and "_LOD0" not in N:
            continue
        m = x.data; m.calc_loop_triangles(); V = np.array([x.matrix_world @ v.co for v in m.vertices])
        if not len(m.loop_triangles): continue
        T = np.array([t.vertices[:] for t in m.loop_triangles]); G = np.array([t.material_index for t in m.loop_triangles])
        _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.ravel(); T2 = w[T]
        P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(n, axis=1); ok = A > 2e-6
        n = n / np.maximum(A, 1e-12)[:, None]; kant = defaultdict(list)
        for i in np.nonzero(ok)[0]:
            for a, b in ((0, 1), (1, 2), (2, 0)):
                kant[min(T2[i, a], T2[i, b]), max(T2[i, a], T2[i, b])].append(i)
        S = defaultdict(float); L = {}; PL = {}
        for k, I in kant.items():
            if len(I) != 2 or G[I[0]] != G[I[1]]: continue
            i, j = I
            if n[i] @ n[j] > -.9995: continue
            # vikt yta: grannens tredje hörn på samma sida om kanten
            e0, e1 = V[T[i]][[q for q in range(3) if T2[i, q] == k[0]][0]], V[T[i]][[q for q in range(3) if T2[i, q] == k[1]][0]]
            c = lambda t: V[T[t]][[q for q in range(3) if T2[t, q] not in k][0]] if any(T2[t, q] not in k for q in range(3)) else e0
            d = e1 - e0; d = d / max(np.linalg.norm(d), 1e-9); a, b = c(i) - e0, c(j) - e0; a, b = a - d * (a @ d), b - d * (b @ d)
            if a @ b <= 0: continue
            y = min(A[i], A[j]) / 2 * 1e4; g = (m.materials[G[i]].name if m.materials[G[i]] else "?")
            pl = (G[i], *np.round(np.abs(n[i]), 2), round(abs(float(n[i] @ V[T[i, 0]])), 3))                # dubbelsidigt blad (gardin, affisch): lika mycket yta åt båda håll i planet
            if pl not in PL:
                h = (G == G[i]) & (np.abs(n @ n[i]) > .9995) & (np.abs(P[:, 0] @ n[i] - n[i] @ V[T[i, 0]]) < 5e-4)
                r = (A * (n @ n[i] > 0))[h].sum() / max(A[h].sum(), 1e-9); PL[pl] = abs(r - .5) < .01
            if PL[pl]: continue
            q = (g, *np.round((e0 + e1) / 2, 1)); S[q] += y; L[q] = (e0 + e1) / 2
        for q, y in sorted(S.items(), key=lambda z: -z[1])[:12]:
            if y > .3:
                p = L[q]; rader.append(f"KORSAR {f.replace(chr(92), '/').split('/')[-1]} | {x.name} | {q[0]} | {y:.1f} cm2 | {-p[0]:.2f} {p[2]:.2f} {-p[1]:.2f}")
open(ut, "w", encoding="utf-8").write("\n".join(rader) + "\n")
