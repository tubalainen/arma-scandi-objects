r"""Flyttar lösa delar i färdiga spelmodeller enligt svavar.py, direkt i .fbx-filens hörn. Texturer, kanter och kollision rörs inte.

    blender -b --factory-startup -P tools/miljo/flytta_fbx.py -- <original_svavar.json|rund> <mapp med fbx> SO_A.fbx SO_B.fbx
Originalen har framsidan åt -Y och .fbx-filen åt +Y: (x, y, z) blir (-x, -y, z). rund = gravlyktans ljus förlängs ned till lyktans botten.
ned = små lösa stenar läggs ned på det som finns rakt under (mäts i spelmodellen själv)."""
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
if J not in ("rund", "ned"):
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
