r"""Letar ytor som ligger i samma plan (flimmer), utan Workbench (ärende 53, B50).
    python tools\feedback\plan.py modeller        egna modeller, alla LOD: två olika material i samma plan (< 3 mm) som tittar åt samma håll och täcker varandra
    python tools\feedback\plan.py hus [A,B]       mellan delarna i husen (LOD0): egna delar mot allt
Svar: yta i cm2, avstånd i mm, plats."""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; MOD = ROOT / "mod/SkandinaviskaObjekt"; sys.path[:0] = [str(HERE), str(ROOT / "tools/vaggsaker")]
import xobgeo as X  # noqa: E402
TOL = .003


def klipp(p, q):
    """Överlapp mellan två trianglar i 2D (Sutherland-Hodgman) -> (area, mitt)"""
    def yta(v):
        x, y = v[:, 0], v[:, 1]; return .5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    if yta(q) < 0:
        q = q[::-1]
    ut = list(p)
    for i in range(3):
        a, b = q[i], q[(i + 1) % 3]; e = b - a; ny = []
        for j in range(len(ut)):
            c, d = ut[j], ut[(j + 1) % len(ut)]; sc = e[0] * (c[1] - a[1]) - e[1] * (c[0] - a[0]); sd = e[0] * (d[1] - a[1]) - e[1] * (d[0] - a[0])
            if sc >= 0:
                ny.append(c)
            if (sc >= 0) != (sd >= 0):
                ny.append(c + (d - c) * (sc / (sc - sd)))
        ut = ny
        if len(ut) < 3:
            return 0, None
    v = np.array(ut); return abs(yta(v)), v.mean(0)


def par(T, G, minyta=4e-4, tol=TOL):
    """T Nx3x3, G grupp per triangel -> [(g1, g2, yta, avstånd, mitt)] för trianglar i olika grupper i samma plan"""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n, axis=1); ok = A > 2e-5; T, G, n, A = T[ok], G[ok], n[ok], A[ok]; n = n / A[:, None]; dd = (n * T[:, 0]).sum(1)
    from collections import defaultdict
    H = defaultdict(list); nk = np.round(n / .02).astype(int); dk = np.floor(dd / tol).astype(int)
    for i, k in enumerate(map(tuple, np.c_[nk, dk])):
        H[k].append(i)
    ut = defaultdict(lambda: [0., 9., None])
    lo, hi = T.min(1), T.max(1)
    for k, I in H.items():
        J = np.array(I + H.get((*k[:3], k[3] + 1), [])); I = np.array(I)
        if len(set(G[J])) < 2:
            continue
        for i in I:
            m = J[(G[J] != G[i]) & (J > i if False else (dk[J] > dk[i]) | (J > i)) & (lo[J] <= hi[i] + 1e-4).all(1) & (hi[J] >= lo[i] - 1e-4).all(1)]
            if not len(m):
                continue
            a = np.argsort(np.abs(n[i]))[:2]
            for j in m:
                av = abs(dd[j] - dd[i])
                if av > tol or n[i] @ n[j] < .999:
                    continue
                f = np.abs(n[i]).max(); y, c = klipp(T[i][:, a], T[j][:, a]); y /= f
                if y > 1e-6:
                    e = ut[tuple(sorted((G[i], G[j]), key=str))]; e[0] += y; e[1] = min(e[1], av)
                    if e[2] is None or y > e[3]:
                        e[2:] = [T[i].mean(0).round(2).tolist(), y]
    return [(g[0], g[1], e[0], e[1], e[2]) for g, e in ut.items() if e[0] > minyta]


def modell(f):
    b = Path(f).read_bytes(); ut = []
    for l in range(X.antal(b)):
        try:
            g = X.geo(b, l)
        except Exception as e:
            ut.append((l, repr(e)[:60])); continue
        T = np.concatenate([p[t.astype(int)] for _, p, t in g]).astype(float); G = np.concatenate([np.full(len(t), i) for i, (_, _, t) in enumerate(g)])
        for a, c, y, av, m in par(T, G):
            ut.append((l, g[a][0], g[c][0], round(y * 1e4), round(av * 1e3, 1), m))
    return Path(f).name, ut


def hus(h):
    import matt_alla as M
    d = M.hus(h); T, I = M.varld(h); k = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 2e-4; T, I = T[k], I[k]; egen = np.array([(MOD / x["xob"]).exists() if x["xob"] else False for x in d]); ut = []
    for a, c, y, av, m in par(T, I, 1e-3):
        if egen[a] or egen[c]:
            ut.append((M.namn(d[a]), M.namn(d[c]), round(y * 1e4), round(av * 1e3, 1), m))
    return h, ut


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "modeller":
        L = sorted(map(str, MOD.rglob("*.xob")), key=lambda p: -Path(p).stat().st_size); F = modell
    else:
        import matt_alla as M
        L = sys.argv[2].split(",") if len(sys.argv) > 2 else M.P.HUS + M.EXTRA; F = hus
    with ProcessPoolExecutor(8) as ex:
        for q in as_completed([ex.submit(F, x) for x in L]):
            n, r = q.result(); print("#", n, len(r), flush=True)
            for x in r:
                print(n, *x, sep=" | ", flush=True)
