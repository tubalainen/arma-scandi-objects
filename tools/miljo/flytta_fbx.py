r"""Flyttar lösa delar i färdiga spelmodeller enligt svavar.py, direkt i .fbx-filens hörn. Texturer, kanter och kollision rörs inte.

    blender -b --factory-startup -P tools/miljo/flytta_fbx.py -- <original_svavar.json|rund|ned|golv|bort|krok> <mapp med fbx> SO_A.fbx SO_B.fbx
Originalen har framsidan åt -Y och .fbx-filen åt +Y: (x, y, z) blir (-x, -y, z). rund = gravlyktans ljus förlängs ned till lyktans botten.
ned = små lösa stenar läggs ned på det som finns rakt under (mäts i spelmodellen själv).
golv = gravlyktans botten syns också uppifrån, ljuset stod annars på marken under lyktan. Körs en gång, efter rund.
bort = trollets rottrådar: förenklingen har klippt av en del trådar, så att bitar hänger fritt. De tas bort ur alla tre nivåerna.
krok = kioskens förkläde flyttas från fönstret till väggen bredvid och får en krok. Körs en gång."""
import json, os, sys
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import addon_utils
addon_utils.enable("io_scene_fbx")
from io_scene_fbx import encode_bin, parse_fbx  # noqa: E402
J, MAPP, *FILER = sys.argv[sys.argv.index("--") + 1:]
TOL = [float(x) for x in os.environ.get("TOL", ".0025 .010 .016").split()]                # stenarna är glesare i spelet: större tal
if J not in ("rund", "ned", "golv", "bort", "krok"):
    d = json.load(open(J))
    P, F, W = np.array(d["P"]), d["F"], np.array(d["W"])
    T = BVHTree.FromPolygons([tuple(p) for p in P], F)


def skriv(e):
    """parse_fbx-träd till encode_bin-träd"""
    n = encode_bin.FBXElem(e.id)
    for v, t in zip(e.props, e.props_type):
        t = chr(t) if isinstance(t, int) else t
        {"Y": n.add_int16, "B": n.add_bool, "C": n.add_char, "Z": n.add_int8, "I": n.add_int32, "F": n.add_float32, "D": n.add_float64, "L": n.add_int64, "R": n.add_bytes, "S": n.add_string, "f": n.add_float32_array, "i": n.add_int32_array, "d": n.add_float64_array, "l": n.add_int64_array, "b": n.add_bool_array, "c": n.add_byte_array}[t](v)
    n.elems.extend(skriv(x) for x in e.elems)
    return n


def falt(o):
    L = {x.id: x for x in o.elems}
    return L, lambda lager, f: next(x for x in L[lager].elems if x.id == f)


def satt(e, a):
    g = np.array(e.props[0])
    e.props[0] = type(e.props[0])(e.props[0].typecode, np.asarray(a).astype(g.dtype))


def pa(e, a):
    satt(e, np.concatenate([np.array(e.props[0]), np.asarray(a)]))


def behall(o, tri):
    """Bara ytorna i masken tri blir kvar, trianglar eller fyrkanter (gräset). Hörn, normaler och texturlägen som ingen använder rensas också."""
    L, E = falt(o)
    ix = np.array(L[b"PolygonVertexIndex"].props[0])
    slut = np.nonzero(ix < 0)[0]
    assert len(slut) == len(tri)
    h = np.repeat(tri, np.diff(np.r_[-1, slut]))
    n = np.where(ix < 0, ~ix, ix)[h]
    u, ny = np.unique(n, return_inverse=True)
    ny = ny.ravel()
    satt(L[b"Vertices"], np.array(L[b"Vertices"].props[0]).reshape(-1, 3)[u].ravel())
    sl = ix[h] < 0
    ny[sl] = ~ny[sl]
    satt(L[b"PolygonVertexIndex"], ny)
    satt(L[b"Edges"], np.arange(len(ny)))
    for lager, data, index, d in ((b"LayerElementNormal", b"Normals", b"NormalsIndex", 3), (b"LayerElementUV", b"UV", b"UVIndex", 2)):
        u, ny = np.unique(np.array(E(lager, index).props[0])[h], return_inverse=True)
        satt(E(lager, data), np.array(E(lager, data).props[0]).reshape(-1, d)[u].ravel())
        satt(E(lager, index), ny.ravel())
    for lager, data in ((b"LayerElementSmoothing", b"Smoothing"), (b"LayerElementMaterial", b"Materials")):
        v = np.array(E(lager, data).props[0])
        assert len(v) in (1, len(tri)), (lager, len(v), len(tri))
        if len(v) > 1:
            satt(E(lager, data), v[tri])


def losa(Q, H, R, lod):
    """Delar som sticker ut och inte når något stort stycke. H = trianglar, R = del per hörn. Trianglar syns bara från ett håll, så öppna flikar räknas inte som fäste."""
    t_del = R[H[:, 0]]
    ids, inv, st = np.unique(t_del, return_inverse=True, return_counts=True)
    inv = inv.ravel()
    tal = (.004, .006, .010)[lod]
    F = [H[inv == i] for i in range(len(ids))]
    P = [Q[np.unique(f)] for f in F]
    lo, hi = np.array([p.min(0) for p in P]), np.array([p.max(0) for p in P])
    tva = np.zeros(len(ids), bool)                                         # syns delen från båda hållen? Annars ser den avklippt ut
    for i, f in enumerate(F):
        X = Q[f]
        n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
        tva[i] = np.linalg.norm(n.sum(0)) < .5 * np.linalg.norm(n, axis=1).sum()
    T = [BVHTree.FromPolygons([tuple(p) for p in Q[f].reshape(-1, 3)], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(f))]) for f in F]
    stor = (hi - lo).max(1) > .45
    klar = set(np.nonzero(stor | (lo[:, 2] < .06))[0].tolist())             # gräset och stenen står på marken
    ute = {i for i in range(len(ids)) if i not in klar and not tva[i] and max(min((T[j].find_nearest(tuple(p), .05)[3] or .05) for j in klar if (lo[j] < p + .05).all() and (hi[j] > p - .05).all()) if any((lo[j] < p + .05).all() and (hi[j] > p - .05).all() for j in klar) else .05 for p in P[i]) > .012}
    for i in list(klar):                                                   # bara direkt fäste i stam, gren, sten eller mark: en kedja av stumpar har synliga glapp
        for j in np.nonzero(((lo < hi[i] + tal) & (hi > lo[i] - tal)).all(1))[0].tolist():
            if j not in klar and j not in ute and (T[i].overlap(T[j]) or any(T[i].find_nearest(tuple(p), tal)[0] is not None for p in P[j])):
                klar.add(j)
    bort = np.array([i not in klar for i in range(len(ids))])
    return bort[inv], int(bort.sum()), len(ute)


for fil in FILER:
    vag = str(Path(MAPP) / fil)
    rot, ver = parse_fbx.parse(vag)
    namn, modell, kopp = {}, {}, {}
    for e in rot.elems:
        if e.id == b"Objects":
            obj = e
        elif e.id == b"Connections":
            for c in e.elems:
                kopp.setdefault(c.props[1], []).append(c.props[2])
    for o in obj.elems:
        if o.id == b"Model":
            modell[o.props[0]] = o.props[1].split(b"\x00")[0].decode()
    for o in obj.elems:
        if o.id != b"Geometry":
            continue
        n = next((modell[k] for k in kopp.get(o.props[0], ()) if k in modell), "?")
        if "LOD" not in n:
            continue
        lod = int(n.split("LOD")[1][0])
        v = next(x for x in o.elems if x.id == b"Vertices")
        ix = np.array(next(x for x in o.elems if x.id == b"PolygonVertexIndex").props[0])
        V = np.array(v.props[0]).reshape(-1, 3)
        sk = 1. if np.abs(V).max() < 20 else 100.                            # filens enhet
        Q = V / sk
        # delar: svetsade hörn
        _, w = np.unique(Q.round(4), axis=0, return_inverse=True)
        w = w.ravel()
        far = np.arange(w.max() + 1)

        def rota(a):
            while far[a] != a:
                far[a] = far[far[a]]
                a = far[a]
            return a
        a0 = None
        for k in ix:
            k, slut = (~k, True) if k < 0 else (k, False)
            if a0 is not None:
                far[rota(w[k])] = rota(w[a0])
            a0 = None if slut else k
        R = np.array([rota(a) for a in w])
        M = np.zeros_like(Q)
        st = 0
        if J == "bort":
            yta, ytor = [], []
            for k in ix:
                yta.append(~k if k < 0 else k)
                if k < 0:
                    ytor.append(yta)
                    yta = []
            H, ag = zip(*[((y[0], y[a], y[a + 1]), i) for i, y in enumerate(ytor) for a in range(1, len(y) - 1)])
            b_, antal, ute = losa(Q, np.array(H), R, lod)
            b = np.zeros(len(ytor), bool)
            b[np.array(ag)[b_]] = True
            behall(o, ~b)
            print("BORT", n, "delar", antal, "varav bara synliga från ett håll", ute, "trianglar", int(b.sum()), "av", len(b), flush=True)
            continue
        if J == "krok":
            assert (ix[2::3] < 0).all() and (ix < 0).sum() * 3 == len(ix), "bara trianglar"
            H = np.where(ix < 0, ~ix, ix).reshape(-1, 3)
            L, E = falt(o)
            g = [r for r in np.unique(R) if (np.ptp(Q[R == r], axis=0)[2] > .6) and Q[R == r][:, 0].max() < -1.0 and Q[R == r][:, 1].min() < -.3]
            assert len(g) == 1, g
            Q[R == g[0]] += (-.026, .655, 0)                               # från fönstret till väggen mellan fönstret och luckan
            satt(L[b"Vertices"], (Q * sk).ravel())
            X = Q[H].mean(1)                                               # den svarta ramen på väggklockan lånar ut sin färg
            ram = np.argmin(np.abs(np.hypot(X[:, 0] + .62, X[:, 2] - 2.06) - .135) + 9 * (np.abs(X[:, 0] + .62) > .2) + 9 * (X[:, 2] < 1.9) + 9 * (X[:, 1] > -.5))
            uv = np.array(E(b"LayerElementUV", b"UV").props[0]).reshape(-1, 2)[np.array(E(b"LayerElementUV", b"UVIndex").props[0]).reshape(-1, 3)[ram]].mean(0)
            c = Q[R == g[0]]
            y, z = c[c[:, 2] > c[:, 2].max() - .02][:, 1].mean(), c[:, 2].max() - .012
            BANA = [(-1.102, z), (-1.052, z), (-1.040, z + .006), (-1.034, z + .022)]                                    # rak pinne med uppböjd spets
            k_ = (10, 6, 4)[lod]
            ring = []
            for a_, (x0, z0) in enumerate(BANA):
                p0, p1 = np.array(BANA[max(a_ - 1, 0)]), np.array(BANA[min(a_ + 1, 3)])
                t = (p1 - p0) / np.linalg.norm(p1 - p0)
                ring.append([(x0 - t[1] * .0055 * np.cos(v), y + .0055 * np.sin(v), z0 + t[0] * .0055 * np.cos(v)) for v in np.arange(k_) * 2 * np.pi / k_])
            platta = [[(x, y + .018 * np.cos(v), z + .018 * np.sin(v)) for v in np.arange(k_) * 2 * np.pi / k_] for x in (-1.102, -1.096)]
            tri = []
            for rr in (ring, platta):
                for A, B_ in zip(rr, rr[1:]):
                    for i in range(k_):
                        j = (i + 1) % k_
                        tri += [(A[i], A[j], B_[j]), (A[i], B_[j], B_[i])]
                m_ = np.mean(rr[-1], axis=0)
                tri += [(rr[-1][i], rr[-1][(i + 1) % k_], tuple(m_)) for i in range(k_)]
            tri = np.array(tri)
            nm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            # utåt: från närmaste punkt på banan (pinnen) eller mitten av plattan
            bp = np.array([(x, y, z_) for (x0, z0), (x1, z1) in zip(BANA, BANA[1:]) for x, z_ in ((x0 + (x1 - x0) * f, z0 + (z1 - z0) * f) for f in np.linspace(0, .97, 12))])
            tc = tri.mean(1)
            n_pinne = (len(ring) - 1) * 2 * k_ + k_
            inne = np.array([bp[np.argmin(np.linalg.norm(bp - q, axis=1))] if i < n_pinne else (-1.1015, y, z) for i, q in enumerate(tc)])
            fel = (nm * (tc - inne)).sum(1) < 0
            tri[fel] = tri[fel][:, ::-1]
            nm[fel] *= -1
            nm /= np.linalg.norm(nm, axis=1)[:, None]
            n0, m = len(V), len(tri) * 3
            k = np.arange(n0, n0 + m)
            pa(L[b"Vertices"], (tri * sk).ravel())
            e0 = len(ix)
            pa(L[b"Edges"], np.arange(e0, e0 + m))
            k[2::3] = ~k[2::3]
            pa(L[b"PolygonVertexIndex"], k)
            N, U = E(b"LayerElementNormal", b"Normals"), E(b"LayerElementUV", b"UV")
            pa(E(b"LayerElementNormal", b"NormalsIndex"), len(N.props[0]) // 3 + np.arange(m))
            pa(N, np.repeat(nm, 3, axis=0).ravel())
            pa(E(b"LayerElementUV", b"UVIndex"), len(U.props[0]) // 2 + np.arange(m))
            pa(U, (uv + np.tile([(0, 0), (1e-4, 0), (0, 1e-4)], (m // 3, 1))).ravel())
            pa(E(b"LayerElementSmoothing", b"Smoothing"), np.ones(m // 3))
            M_ = E(b"LayerElementMaterial", b"Materials")
            if len(M_.props[0]) > 1:
                pa(M_, np.zeros(m // 3))
            print("KROK", n, "förklädet", Q[R == g[0]].min(0).round(3), Q[R == g[0]].max(0).round(3), "krok", m // 3, "trianglar, klockram vid", X[ram].round(3), flush=True)
            continue
        if J == "golv":                                                    # foten var ihålig och öppen inåt: en skål av golv, innervägg och läpp
            assert len(V) == len(ix), "hörnen ska vara egna för varje triangel"
            H = np.where(ix < 0, ~ix, ix).reshape(-1, 3)
            X = Q[H]
            assert not (np.abs(X[:, :, 2] - .0072) < 1e-5).all(1).any(), "golvet finns redan"
            L = {x.id: x for x in o.elems}
            E = lambda lager, falt: next(x for x in L[lager].elems if x.id == falt)
            U, UI = E(b"LayerElementUV", b"UV"), E(b"LayerElementUV", b"UVIndex")
            if lod == 0:                                                   # bottenplåtens läge i texturen, samma för alla tre nivåerna
                nz = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2]
                T_ = np.nonzero((X[:, :, 2] < .001).all(1) & (nz < 0))[0]
                uv = np.array(U.props[0]).reshape(-1, 2)[np.array(UI.props[0]).reshape(-1, 3)[T_]].reshape(-1, 2)
                xy = X[T_].reshape(-1, 3)[:, :2]
                K, rest, *_ = np.linalg.lstsq(np.c_[xy, np.ones(len(xy))], uv, rcond=None)
                assert np.abs(np.c_[xy, np.ones(len(xy))] @ K - uv).max() < 1e-3, "bottenplåten är inte plant utlagd"
                RMAX = np.linalg.norm(xy, axis=1).max() * .95
            PROFIL = [(0, .0072), (.0345, .0072), (.0345, .0225), (.0380, .0325), (.0392, .0340), (.0446, .0342)]      # midjan är 36 mm vid 20 mm höjd
            s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(PROFIL), axis=0).T))]
            s_ *= RMAX / s_[-1]
            n_ = (40, 20, 10)[lod]
            horn, norm, tx = [], [], []
            for a, b in zip(range(len(PROFIL) - 1), range(1, len(PROFIL))):
                (r0, z0), (r1, z1) = PROFIL[a], PROFIL[b]
                for q in range(n_):
                    t0, t1 = 2 * np.pi * q / n_, 2 * np.pi * (q + 1) / n_
                    for tri in ([(a, t0), (b, t0), (b, t1)], [(a, t0), (b, t1), (a, t1)]):
                        if a == 0 and tri[2][0] == 0:
                            continue
                        for k, t in tri:
                            horn.append((PROFIL[k][0] * np.cos(t), PROFIL[k][0] * np.sin(t), PROFIL[k][1]))
                            l_ = np.hypot(r1 - r0, z1 - z0)
                            norm.append((-(z1 - z0) / l_ * np.cos(t), -(z1 - z0) / l_ * np.sin(t), (r1 - r0) / l_))
                            tx.append(np.array([s_[k] * np.cos(t), s_[k] * np.sin(t), 1]) @ K)
            horn, norm = np.array(horn), np.array(norm)
            Y = horn.reshape(-1, 3, 3)
            assert ((np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]) * norm.reshape(-1, 3, 3).mean(1)).sum(1) > 0).all(), "fel vridning"
            n0, m = len(V), len(horn)
            k = np.arange(n0, n0 + m)
            pa(L[b"Vertices"], (horn * sk).ravel())
            pa(L[b"Edges"], k)
            k = k.copy()
            k[2::3] = ~k[2::3]
            pa(L[b"PolygonVertexIndex"], k)
            N = E(b"LayerElementNormal", b"Normals")
            pa(E(b"LayerElementNormal", b"NormalsIndex"), len(N.props[0]) // 3 + np.arange(m))
            pa(N, norm.ravel())
            pa(UI, len(U.props[0]) // 2 + np.arange(m))
            pa(U, np.array(tx).ravel())
            pa(E(b"LayerElementSmoothing", b"Smoothing"), np.ones(m // 3))
            pa(E(b"LayerElementMaterial", b"Materials"), np.full(m // 3, np.array(E(b"LayerElementMaterial", b"Materials").props[0]).reshape(-1)[(X[:, :, 2] < .002).any(1)][0]))
            print("GOLV", n, "nya trianglar", m // 3, flush=True)
            continue
        if J == "rund":                                                     # ljuset: mitt i lyktan, inte veken och inte metallen
            for r in np.unique(R):
                i = R == r
                lo, hi = Q[i].min(0), Q[i].max(0)
                if .02 < lo[2] < .045 and .055 < hi[2] < .08 and (hi - lo)[:2].max() < .05 and (hi - lo)[0] > .02 and np.abs((lo + hi)[:2]).max() < .02:
                    M[i & (Q[:, 2] < (lo[2] + hi[2]) / 2), 2] = -.0270
                    st += 1
        elif J == "ned":
            if lod == 0:
                ytor, yta = [], []
                for k in ix:
                    yta.append(~k if k < 0 else k)
                    if k < 0:
                        ytor.append(yta)
                        yta = []
                agare = [R[y[0]] for y in ytor]
                T = BVHTree.FromPolygons([tuple(q) for q in Q], ytor)         # ett träd för hela modellen, den egna delen hoppas över

                def rakt_ned(p, r):
                    o, kvar = Vector(p), .05
                    while kvar > 0:
                        q, _, f, a = T.ray_cast(o, Vector((0, 0, -1)), kvar)
                        if q is None:
                            return 9
                        if agare[f] != r:
                            return p[2] - q.z
                        o, kvar = q - Vector((0, 0, 1e-5)), kvar - a - 1e-5
                    return 9
                NED = []
                for r in np.unique(R):
                    i = np.nonzero(R == r)[0]
                    lo, hi = Q[i].min(0), Q[i].max(0)
                    if (hi - lo).max() > .08 or lo[2] < .01:
                        continue
                    nara = min((h[3] for k in i for h in T.find_nearest_range(Vector(Q[k]), .0035) if agare[h[2]] != r), default=9)
                    ner = min(rakt_ned(Q[k], r) for k in i)
                    if nara > .0035 and ner < .04:
                        NED.append(((lo + hi) / 2, ner + .002))
                print("  ned mm", [round(d * 1000, 1) for _, d in NED])
            for r in np.unique(R):
                i = R == r
                c = (Q[i].min(0) + Q[i].max(0)) / 2
                for m, d in NED:
                    if np.abs(c - m).max() < (.001, .008, .012)[lod] and np.ptp(Q[i], axis=0).max() < .09:
                        M[i, 2] = -d
                        st += 1
                        break
        else:
            B = Q * (-1, -1, 1)
            for r in np.unique(R):
                i = np.nonzero(R == r)[0]
                h = [T.find_nearest(Vector(B[k]), TOL[lod]) for k in i[:: max(1, len(i) // 200)]]
                tr = [q[2] for q in h if q[0] is not None]
                if len(tr) >= .9 * len(h):
                    vv = [tuple(W[k]) for k in tr]
                    x, y, z = max(set(vv), key=vv.count)
                    M[i] = (-x, -y, z)
                    st += 1
        v.props[0] = type(v.props[0])(v.props[0].typecode, (V + M * sk).ravel()) if hasattr(v.props[0], "typecode") else (V + M * sk).ravel()
        print("FLYTTAT", fil, n, "delar", len(np.unique(R)), "flyttade", st, "hörn", int((M != 0).any(1).sum()), "av", len(M), "enhet", sk, flush=True)
    encode_bin.write(vag, skriv(rot), ver)
