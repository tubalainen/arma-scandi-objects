r"""Letar ytor i samma plan som flimrar i spelet: blender -b --factory-startup --python tools\kioskinrede\plan.py"""
import sys, collections, inspect, math
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import kit, inredning  # noqa: E402
o0 = kit._obj


def ny(*a, **k):
    o = o0(*a, **k)
    o["f"] = "<".join(f"{f.function}{f.lineno}" for f in inspect.stack() if "inredning" in f.filename)
    return o


kit._obj = ny
inredning.bygg()
bpy.context.view_layer.update()
G = collections.defaultdict(list)
for o in kit.DEL:
    M = o.matrix_world
    R = M.to_3x3()
    for p in o.data.polygons:
        if p.area > 2e-5:
            n = (R @ p.normal).normalized()
            P = [M @ o.data.vertices[v].co for v in p.vertices]
            G[tuple(round(c, 2) + 0.0 for c in n)].append((n.dot(P[0]), P, o))


def over(A, B, i, j):
    A, B, best = [(v[i], v[j]) for v in A], [(v[i], v[j]) for v in B], 9
    for Q in (A, B):
        for a, b in zip(Q, Q[1:] + Q[:1]):
            nx, ny_ = b[1] - a[1], a[0] - b[0]
            L = math.hypot(nx, ny_)
            if L > 1e-7:
                pa, pb = [(p[0] * nx + p[1] * ny_) / L for p in A], [(p[0] * nx + p[1] * ny_) / L for p in B]
                best = min(best, min(max(pa), max(pb)) - max(min(pa), min(pb)))
    return best


H = collections.Counter()
for n, L in G.items():
    L.sort(key=lambda t: t[0])
    ax = max(range(3), key=lambda k: abs(n[k]))
    i, j = [k for k in range(3) if k != ax]
    for a, (d, P, o) in enumerate(L):
        for d2, Q, q in L[a + 1:]:
            if d2 - d > .0003:
                break
            if o is not q and over(P, Q, i, j) > .002:
                H[(o.get("f", "?")[:44], o["mat"], q.get("f", "?")[:44], q["mat"])] += 1
for k, v in H.most_common(40):
    print("PLAN", v, k)
print("PLAN OK", len(H))
