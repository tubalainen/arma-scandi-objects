r"""Hittar lösa delar som svävar: varje sammanhängande del av modellen ska röra marken eller något som i sin tur står på marken.

    blender -b --factory-startup -P tools/miljo/svavar.py -- original.blend a.fbx+b.fbx
Filer med + emellan hör till samma föremål. Mäter LOD0.
Mät helst originalets .blend: spelmodellen saknar ytor som ingen ser, och det ger falska mellanrum. Mellanrum under TAL räknas som kontakt."""
import bpy, json, re, sys
import numpy as np
from mathutils.bvhtree import BVHTree
TAL = .004
NED = re.compile(r"gravljus|sjomansminne")
EJ = re.compile(r"mark|himmel|vatten|matt_|person|^lov|^barr", re.I)                       # bildens mark och bakgrund i .blend-filerna


def delar(f):
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.type == "MESH" and (not o.hide_render and not EJ.search(o.name + " " + " ".join(m.name for m in o.data.materials if m)) if ".blend" in f else "LOD0" in o.name.upper())]:
        me = o.evaluated_get(dg).to_mesh()
        if not me.polygons:
            continue
        P = np.array([o.matrix_world @ v.co for v in me.vertices])
        _, w = np.unique(P.round(4), axis=0, return_inverse=True)             # svetsa ihop hörn som delats av textur och kanter
        w = w.ravel()
        far = np.arange(w.max() + 1)

        def rot(a):
            while far[a] != a:
                far[a] = far[far[a]]
                a = far[a]
            return a
        for e in me.edges:
            a, b = rot(w[e.vertices[0]]), rot(w[e.vertices[1]])
            far[a] = b
        R = np.array([rot(a) for a in w])
        grupp = {}
        for p in me.polygons:
            grupp.setdefault(R[p.vertices[0]], []).append(tuple(p.vertices))
        for F in grupp.values():
            i = sorted({x for q in F for x in q})
            m = {x: k for k, x in enumerate(i)}
            yield o.name, P[i], [tuple(m[x] for x in q) for q in F]


for grp in sys.argv[sys.argv.index("--") + 1:]:
    if grp.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=grp)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for f in grp.split("+"):
            bpy.ops.import_scene.fbx(filepath=f)
    D = list(delar(grp))
    T = [BVHTree.FromPolygons([tuple(p) for p in P], F) for _, P, F in D]
    lo, hi = np.array([P.min(0) for _, P, _ in D]), np.array([P.max(0) for _, P, _ in D])
    klar = {i for i in range(len(D)) if lo[i][2] <= TAL}
    ko = list(klar)

    def nara(i, j):
        if T[i].overlap(T[j]):
            return True
        for a, b in ((i, j), (j, i)):
            P = D[a][1]
            P = P[((P > lo[b] - TAL) & (P < hi[b] + TAL)).all(1)]
            if any(T[b].find_nearest(tuple(p), TAL)[0] is not None for p in P):
                return True
        return False
    while ko:
        i = ko.pop()
        for j in np.nonzero(((lo < hi[i] + TAL) & (hi > lo[i] - TAL)).all(1))[0]:
            if j not in klar and nara(i, int(j)):
                klar.add(int(j))
                ko.append(int(j))
    los = [i for i in range(len(D)) if i not in klar]
    print("SVAVAR", grp.replace("\\", "/").split("/")[-1], "delar", len(D), "lösa", len(los), "modellens botten", lo[:, 2].min().round(3) if len(D) else "-", flush=True)
    if not grp.endswith(".blend") or not los:
        for i in los[:12]:
            print("   del", D[i][0], "mitt", ((lo[i] + hi[i]) / 2).round(3), "mått", (hi[i] - lo[i]).round(3), flush=True)
        continue
    # lösa delar som rör varandra flyttas ihop, kortaste vägen till något som står fast (rakt ned i NED), närmast först
    kvar, fl = set(los), {}
    bitar = []
    while kvar:
        b, ko = [], [kvar.pop()]
        while ko:
            i = ko.pop()
            b.append(i)
            for j in [j for j in kvar if ((lo[j] < hi[i] + TAL) & (hi[j] > lo[i] - TAL)).all()]:
                if nara(i, j):
                    kvar.discard(j)
                    ko.append(j)
        bitar.append(b)
    fast = [j for j in klar]
    ned = bool(NED.search(grp))

    def vag(b):
        V = np.concatenate([D[i][1] for i in b])
        V = V[:: max(1, len(V) // 400)]
        a, c = V.min(0), V.max(0)
        bast = (a[2], np.array([0, 0, -a[2] - .002])) if a[2] < .15 and not ned else (9, None)      # marken
        for j in fast:
            if ned:
                if (lo[j][:2] < c[:2]).all() and (hi[j][:2] > a[:2]).all():
                    for p in V[V[:, 2] < a[2] + .003]:
                        h = T[j].ray_cast(tuple(p), (0, 0, -1), .2)
                        if h[0] is not None and h[3] < bast[0]:
                            bast = (h[3], np.array([0, 0, -h[3] - .0005]))
            elif ((lo[j] < c + min(bast[0], .15)) & (hi[j] > a - min(bast[0], .15))).all():
                for p in V:
                    h = T[j].find_nearest(tuple(p), min(bast[0], .15))
                    if h[0] is not None and h[3] < bast[0]:
                        d = np.array(h[0]) - p
                        bast = (h[3], d * (1 + .002 / max(h[3], 1e-6)))      # 2 mm in, så att det sitter
                for i in b:                                                  # och åt andra hållet: ett hörn på det som står fast mot delens yta
                    Q = D[j][1]
                    Q = Q[((Q > lo[i] - min(bast[0], .15)) & (Q < hi[i] + min(bast[0], .15))).all(1)]
                    for p in Q[:: max(1, len(Q) // 400)]:
                        h = T[i].find_nearest(tuple(p), min(bast[0], .15))
                        if h[0] is not None and h[3] < bast[0]:
                            d = p - np.array(h[0])
                            bast = (h[3], d * (1 + .002 / max(h[3], 1e-6)))
        return bast
    if "kiosk" in grp:                                                       # skåpluckorna ska ha springa, och luckan med disken hör ihop: bara konsolerna ska in till väggen
        bitar = [b for b in bitar if not any(D[i][0].startswith(("varor_l", "varor_s", "oppen", "l.", "skrap")) for i in b)]
        for i in [i for i in los if D[i][0].startswith("oppen_snitt")]:
            fl[i] = np.array([0, .0233, 0])
            D[i] = (D[i][0], D[i][1] + fl[i], D[i][2])
    for v, b in sorted(((vag(b), b) for b in bitar), key=lambda x: x[0][0]):
        v = vag(b)                                                           # på nytt: något som just flyttats in kan ligga närmare
        if v[1] is None:
            print("   INGET NÄRA", [D[i][0] for i in b][:4], lo[b[0]].round(3), flush=True)
            continue
        for i in b:
            fl[i] = v[1]
            D[i] = (D[i][0], D[i][1] + v[1], D[i][2])
            T[i] = BVHTree.FromPolygons([tuple(p) for p in D[i][1]], D[i][2])
            lo[i], hi[i] = D[i][1].min(0), D[i][1].max(0)
            fast.append(i)
        if np.abs(v[1]).max() > .012 or len(b) > 1:
            print("   flytt", sorted({D[i][0] for i in b})[:5], "st", len(b), "mitt", ((lo[b].min(0) + hi[b].max(0)) / 2).round(2), "väg", v[1].round(4), flush=True)
    P, F, W, n = [], [], [], 0
    for i, v in fl.items():                                                  # ursprungligt läge + flytten, för flytta_fbx.py
        P.append(D[i][1] - v), F.extend(tuple(x + n for x in q) for q in D[i][2]), W.extend([v] * len(D[i][2]))
        n += len(D[i][1])
    ut = grp[:-6] + "_svavar.json"
    json.dump(dict(P=np.concatenate(P).round(5).tolist(), F=F, W=np.array(W).round(5).tolist()), open(ut, "w"))
    print("   flyttade", len(fl), "längsta väg", round(max(np.linalg.norm(v) for v in fl.values()), 3), ut, flush=True)
