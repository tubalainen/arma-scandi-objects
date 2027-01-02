r"""Flyttar lösa delar i färdiga spelmodeller enligt svavar.py, direkt i .fbx-filens hörn. Texturer, kanter och kollision rörs inte.

    blender -b --factory-startup -P tools/miljo/flytta_fbx.py -- <original_svavar.json|rund|ned|golv|bort|krok|gras|ogla> <mapp med fbx> SO_A.fbx SO_B.fbx
Originalen har framsidan åt -Y och .fbx-filen åt +Y: (x, y, z) blir (-x, -y, z). rund = gravlyktans ljus förlängs ned till lyktans botten.
ned = små lösa stenar läggs ned på det som finns rakt under (mäts i spelmodellen själv).
golv = gravlyktans botten syns också uppifrån, ljuset stod annars på marken under lyktan. Körs en gång, efter rund.
bort = trollets rottrådar: förenklingen har klippt av en del trådar, så att bitar hänger fritt. De tas bort ur alla tre nivåerna.
krok = kioskens förkläde flyttas från fönstret till väggen bredvid och får en krok. Körs en gång.
gras = sjömansminnets grästuvor flyttas högst 9 cm och vrids tills bladen går fritt från stenarna. Blad som ändå skär in i en sten tas bort.
ogla = kräftskivelyktans lilla järnbit (Kraftkrok) krymps så att den döljs inne i kroken eller linan.
       För själva lyktorna (Kraftlykta): den söndriga trådöglan byts mot en hel, från bygeln och upp runt kroken. Sladden slutar där öglan är fäst i bygeln."""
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
if J not in ("rund", "ned", "golv", "bort", "krok", "gras", "ogla"):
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


def korsar(T, a, b, z_rot):
    """Hur många gånger ett strå a -> b går in i en sten, och om det kommer ut högt uppe ur en. Sten = slutna ytor med normalen utåt."""
    fel, p, d = 0, a, b - a
    for _ in range(8):
        L = (b - p).length
        if L < 1e-5:
            break
        h, n, _, s = T.ray_cast(p, d.normalized(), L)
        if h is None:
            break
        fel += 1 if n.dot(d) < 0 or h.z > z_rot else 0
        p = h + d.normalized() * 1e-5
    return fel


def rotkant(f):
    """Fyrkanten (4 x 3) med rotens kant först: bladet växer uppåt."""
    return f if f[:2, 2].sum() <= f[2:, 2].sum() else f[[3, 2, 1, 0]]


def bladrot(c):
    """Mitten av bladets rot. c = bladets fyrkanter, de understa har roten."""
    k = [rotkant(f)[:2].mean(0) for f in c]
    lag = min(q[2] for q in k)
    return np.mean([q for q in k if q[2] < lag + .012], axis=0)


def blad(c):
    """Linjer längs varje fyrkant, från roten mot spetsen: en fjärdedel in från kanterna och i mitten."""
    for f in map(rotkant, c):
        for u in (.25, .5, .75):
            yield Vector(f[0] + (f[1] - f[0]) * u), Vector(f[3] + (f[2] - f[3]) * u)


def grasplan(Q, ytor, gr, R):
    """LOD0: {tuvans rot: (flytt, vridning)} och rötterna till de blad som tas bort."""
    sten, n = [], np.bincount(R[[y[0] for y in ytor]], minlength=len(R))
    for y, g in zip(ytor, gr):
        if not g and n[R[y[0]]] > 20:                                      # löven är små och räknas inte
            sten += [(y[0], y[i], y[i + 1]) for i in range(1, len(y) - 1)]
    T = BVHTree.FromPolygons([tuple(p) for p in Q], sten)
    K, ordn = {}, []
    for y, g in zip(ytor, gr):
        if g:
            if R[y[0]] not in K:
                ordn.append(R[y[0]])
            K.setdefault(R[y[0]], []).append(Q[y])
    K = [K[k] for k in ordn]
    assert len(K) % 5 == 0, len(K)
    plan, fore, efter, flytt = [], 0, 0, []
    for i in range(0, len(K), 5):
        tuva = K[i:i + 5]
        p = np.mean([bladrot(c) for c in tuva], axis=0)
        def tal(v, a):
            C, S = np.cos(a), np.sin(a)
            M = np.array([[C, S, 0], [-S, C, 0], [0, 0, 1]])
            return [sum(korsar(T, a_, b_, .055) for a_, b_ in blad([(f - p) @ M + p + v for f in c])) for c in tuva]
        b = (sum(tal(np.zeros(3), 0)), 0., np.zeros(3), 0.)
        fore += b[0]
        for r_ in (0, .02, .04, .06, .09):
            for w in np.arange(1 if r_ == 0 else 12) * np.pi / 6:
                for a in np.arange(6) * np.pi / 15:
                    if b[0]:
                        v = np.array([r_ * np.cos(w), r_ * np.sin(w), 0])
                        s = sum(tal(v, a))
                        if s < b[0]:
                            b = (s, r_, v, a)
        x = tal(b[2], b[3])
        plan += [(bladrot(c), p, b[2], b[3], q > 0) for c, q in zip(tuva, x)]
        efter += sum(x)
        flytt.append(b[1])
    print("GRAS tuvor", len(K) // 5, "flyttade", sum(f > 0 for f in flytt), "längst", max(flytt), "m, blad som skär in: träffar", fore, "->", efter, "före borttagning, blad bort", sum(q[4] for q in plan), "av", len(K), flush=True)
    return plan


def lagg_till(o, tri, nm, uv, sk):
    """Nya trianglar (m x 3 x 3) med normaler per hörn. Alla får samma lilla fläck i texturen."""
    L, E = falt(o)
    n0, e0, m = len(L[b"Vertices"].props[0]) // 3, len(L[b"PolygonVertexIndex"].props[0]), len(tri) * 3
    k = np.arange(n0, n0 + m)
    k[2::3] = ~k[2::3]
    pa(L[b"Vertices"], (tri * sk).ravel()), pa(L[b"Edges"], np.arange(e0, e0 + m)), pa(L[b"PolygonVertexIndex"], k)
    N, U = E(b"LayerElementNormal", b"Normals"), E(b"LayerElementUV", b"UV")
    pa(E(b"LayerElementNormal", b"NormalsIndex"), len(N.props[0]) // 3 + np.arange(m)), pa(N, nm.ravel())
    pa(E(b"LayerElementUV", b"UVIndex"), len(U.props[0]) // 2 + np.arange(m)), pa(U, (uv + np.tile([(0, 0), (1e-4, 0), (0, 1e-4)], (m // 3, 1))).ravel())
    pa(E(b"LayerElementSmoothing", b"Smoothing"), np.ones(m // 3))
    M_ = E(b"LayerElementMaterial", b"Materials")
    if len(M_.props[0]) > 1:
        pa(M_, np.zeros(m // 3))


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
        if J == "ogla" and "lykta" in n:
            assert (ix[2::3] < 0).all() and (ix < 0).sum() * 3 == len(ix), "bara trianglar"
            H = np.where(ix < 0, ~ix, ix).reshape(-1, 3)
            L, E = falt(o)
            d = [(k, Q[R == k].min(0), Q[R == k].max(0)) for k in np.unique(R)]
            gammal = [k for k, lo, hi in d if lo[2] > -.036 and max(abs(lo[0]), abs(hi[0])) < .012]
            sladd = [k for k, lo, hi in d if hi[2] > -.008 and lo[2] < -.036 and max(abs(lo[0]), abs(hi[0])) < .03]
            bygel = [k for k, lo, hi in d if -.040 < hi[2] < -.015 and hi[2] - lo[2] < .11 and np.ptp([lo[0], hi[0]]) > .025]
            print("  ", n, "trasig ögla", len(gammal), "sladd", len(sladd), "bygel", len(bygel), flush=True)
            T_ = np.isin(R[H[:, 0]], bygel)
            topp = max([Q[R == k][:, 2].max() for k in bygel], default=-.025)
            if lod == 0:
                assert gammal and bygel, "öglan eller bygeln hittas inte"
                TOPP = topp
                x0, y0 = Q[H[T_]].reshape(-1, 3)[np.argmax(Q[H[T_]].reshape(-1, 3)[:, 2])][:2]
                UVS = np.array(E(b"LayerElementUV", b"UV").props[0]).reshape(-1, 2)[np.array(E(b"LayerElementUV", b"UVIndex").props[0]).reshape(-1, 3)[np.nonzero(T_)[0][0]]].mean(0)
            i = np.isin(R, sladd)
            Q[i, 2] = np.minimum(Q[i, 2], -.0205)
            satt(L[b"Vertices"], (Q * sk).ravel())
            behall(o, ~np.isin(R[H[:, 0]], gammal))
            bana = np.array([(0, 0, 0), (0, .0036, -.0016), (0, .0052, -.0055), (0, .0050, -.0110), (x0 * .6, y0 * .6 + .0030, TOPP * .8), (x0, y0, TOPP - .0032), (x0 * .6, y0 * .6 - .0030, TOPP * .8), (0, -.0050, -.0110), (0, -.0052, -.0055), (0, -.0036, -.0016)])
            k_, rr = (7, 5, 3)[lod], (.0010, .0011, .0013)[lod]
            G, GN = [], []
            for a_ in range(len(bana)):
                t_ = bana[(a_ + 1) % len(bana)] - bana[a_ - 1]
                t_ /= np.linalg.norm(t_)
                u_ = np.array([1., 0, 0]) - t_ * t_[0]
                u_ /= np.linalg.norm(u_)
                w_ = np.cross(t_, u_)
                GN.append([u_ * np.cos(v_) + w_ * np.sin(v_) for v_ in np.arange(k_) * 2 * np.pi / k_])
                G.append([bana[a_] + rr * q for q in GN[-1]])
            tri, nm = [], []
            for a_ in range(len(G)):
                b_ = (a_ + 1) % len(G)
                for i in range(k_):
                    j = (i + 1) % k_
                    for s_ in (((a_, i), (a_, j), (b_, j)), ((a_, i), (b_, j), (b_, i))):
                        tri.append([G[x][y] for x, y in s_])
                        nm.append([GN[x][y] for x, y in s_])
            tri, nm = np.array(tri), np.array(nm)
            fel = (np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * nm.mean(1)).sum(1) < 0
            tri[fel], nm[fel] = tri[fel][:, ::-1], nm[fel][:, ::-1]
            lagg_till(o, tri, nm, UVS, sk)
            print("OGLA", n, "bygelns topp", round(TOPP, 4), "nya trianglar", len(tri), flush=True)
            continue
        if J == "ogla":
            z = Q[:, 2]
            assert abs(np.ptp(z) - .018) < 1e-4, "redan krympt"
            Q[:] = np.c_[Q[:, 0] * .5, Q[:, 1] * .5, .5955 + (z - z.min()) / np.ptp(z) * .003]
            satt(next(x for x in o.elems if x.id == b"Vertices"), (Q * sk).ravel())
            print("OGLA", n, Q.min(0).round(4), Q.max(0).round(4), flush=True)
            continue
        if J == "gras":
            ytor = [[~k if k < 0 else k for k in y] for y in np.split(ix, np.nonzero(ix < 0)[0] + 1)[:-1]]
            mt = np.array(falt(o)[1](b"LayerElementMaterial", b"Materials").props[0])
            gr = mt == 1                                                   # andra ytmaterialet är gräset
            assert all(len(y) == 4 for y, g in zip(ytor, gr) if g)
            if lod == 0:
                PLAN = grasplan(Q, ytor, gr, R)
            rotter = np.array([q[0] for q in PLAN])
            bl, bort = {}, set()
            for y, g in zip(ytor, gr):
                if g:
                    bl.setdefault(R[y[0]], []).append(y)
            for k, yy in bl.items():
                e_ = np.linalg.norm(rotter - bladrot([Q[y] for y in yy]), axis=1)
                assert e_.min() < 1e-3, (n, e_.min())                      # samma blad i alla tre nivåerna
                _, p, v, a, b_ = PLAN[int(e_.argmin())]
                if b_:
                    bort.add(k)
                C, S = np.cos(a), np.sin(a)
                h = np.nonzero(R == k)[0]
                M[h] = (Q[h] - p) @ np.array([[C, S, 0], [-S, C, 0], [0, 0, 1]]) + p + v - Q[h]
            satt(next(x for x in o.elems if x.id == b"Vertices"), ((Q + M) * sk).ravel())
            behall(o, np.array([not (g and R[y[0]] in bort) for y, g in zip(ytor, gr)]))
            print("GRAS", n, "blad", len(bl), "bort", len(bort), flush=True)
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
