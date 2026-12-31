"""Skiljer ytor av olika material som ligger i samma plan och tittar åt samma håll (de flimrar när man rör sig, ärende 53).
Används i modellskripten före exporten, även inne i Blender:
    isar(V, F, M, fram) -> antal flyttade, kvar        V Nx3 (ändras på plats), F lista av ytor (index), M material per yta, fram = material som alltid ligger ytterst (bilder)
Den yta som ligger bakom, eller den större av två i exakt samma plan, dras in så att det blir AVST emellan."""
from collections import defaultdict
import numpy as np
AVST, TOL = .004, .003


def klipp(p, q):
    """Överlappande yta mellan två trianglar i 2D."""
    yta = lambda v: .5 * float(np.dot(v[:, 0], np.roll(v[:, 1], -1)) - np.dot(v[:, 1], np.roll(v[:, 0], -1)))
    q = q[::-1] if yta(q) < 0 else q; ut = list(p)
    for i in range(3):
        a, e, ny = q[i], q[(i + 1) % 3] - q[i], []
        for j in range(len(ut)):
            c, d = ut[j], ut[(j + 1) % len(ut)]; sc = e[0] * (c[1] - a[1]) - e[1] * (c[0] - a[0]); sd = e[0] * (d[1] - a[1]) - e[1] * (d[0] - a[0])
            if sc >= 0: ny.append(c)
            if (sc >= 0) != (sd >= 0): ny.append(c + (d - c) * (sc / (sc - sd)))
        ut = ny
        if len(ut) < 3: return 0.
    return abs(yta(np.array(ut)))


def delar(n, F):
    """Sammanhängande del per yta."""
    p = np.arange(n)
    def rot(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for f in F:
        a = rot(f[0])
        for b in f[1:]: p[rot(b)] = a
    return np.array([rot(f[0]) for f in F])


def par(V, F, M, D, minst):
    """[(yta, avstånd, bit a (främst), bit b)]: bit = (del, material, plan) med sina ytor."""
    T, yt = [], []
    for i, f in enumerate(F):
        for k in range(1, len(f) - 1): T.append((f[0], f[k], f[k + 1])); yt.append(i)
    T, yt = np.array(T), np.array(yt); P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(n, axis=1); ok = A > 4e-5
    P, yt, n, A = P[ok], yt[ok], n[ok] / A[ok, None], A[ok] / 2; d = (n * P[:, 0]).sum(1); nk = np.round(n, 2) + 0.; H = defaultdict(list)
    for i in range(len(P)): H[(*nk[i], int(np.floor(d[i] / TOL)))].append(i)
    lo, hi = P.min(1), P.max(1); S = defaultdict(lambda: [0., 0.]); bit = lambda i: (D[yt[i]], M[yt[i]], tuple(nk[i]), round(d[i], 4)); B = defaultdict(set); Y = defaultdict(float)
    for i in range(len(P)): B[bit(i)].add(int(yt[i])); Y[bit(i)] += A[i]
    mat = np.array([hash(M[y]) for y in yt])
    for k, I in H.items():
        J = np.array(I + H.get((*k[:3], k[3] + 1), []))
        if len(set(mat[J])) < 2: continue
        for i in I:
            for j in J[(mat[J] != mat[i]) & ((d[J] > d[i]) | (d[J] == d[i]) & (J > i)) & (lo[J] <= hi[i] + 1e-4).all(1) & (hi[J] >= lo[i] - 1e-4).all(1)]:
                if d[j] - d[i] >= TOL: continue
                a = np.argsort(np.abs(n[i]))[:2]; y = klipp(P[i][:, a], P[j][:, a]) / np.abs(n[i]).max()
                if y > 1e-6: S[bit(j), bit(i)][0] += y; S[bit(j), bit(i)][1] = d[j] - d[i]
    return [(y, a, f, b) for (f, b), (y, a) in S.items() if y > minst], B, Y


def isar(V, F, M, fram=(), minst=5e-4, varv=4):
    flytt = 0; D = delar(len(V), F); bild = lambda m: any(m.startswith(q) for q in fram); n_del = defaultdict(set)
    for v in range(varv):
        L, B, Y = par(V, F, M, D, minst); gjort = {}
        for y, a, f, b in sorted(L, key=lambda q: -q[0]):
            # f ligger ytterst. I samma plan: bilden ytterst, annars den mindre biten
            if a < 3e-4 and (bild(b[1]), -Y[b]) > (bild(f[1]), -Y[f]): f, b, a = b, f, -a
            elif bild(b[1]) and not bild(f[1]): f, b, a = b, f, -a
            if b in gjort or f in gjort: continue
            gjort[b] = AVST - a
        if not gjort: return flytt, []
        for b, s in gjort.items():
            i = sorted({q for y in B[b] for q in F[y]}); V[i] -= np.array(b[2]) / np.linalg.norm(b[2]) * s; flytt += 1
    return flytt, par(V, F, M, D, minst)[0]
