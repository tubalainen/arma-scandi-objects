r"""Låga lösa saker som står i vägen när man går (ärende 53, B52), utan Workbench.
    python tools\feedback\ivagen.py [hus,hus]
För varje låg sak på golvet: rutnät 5 cm, kropp med 0,45 m radie. Saken är i vägen om gången 90 cm bred bryts lokalt (2,5 m runt om) när den står där."""
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import matt_alla as M
D, R, F = .05, .45, 2.5
EJ = ("Matta", "Carpet", "Rug", "Door", "door", "Dorr", "dorr", "Curtain", "Gardin", "Slit", "Skugga")


def rutor(T, I):
    """Alla ytor prickade i rutor om 5 cm: (x, y, z, del), unika."""
    ut = []; k = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.maximum(np.linalg.norm(T[:, 2] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1)))
    m = np.minimum(256, 2 ** np.ceil(np.log2(np.maximum(1, k / (D * .8))))).astype(int)
    for q in np.unique(m):
        u, v = np.meshgrid(np.arange(q + 1) / q, np.arange(q + 1) / q); w = u + v <= 1.0001; u, v = u[w][None, :, None], v[w][None, :, None]
        J = np.flatnonzero(m == q); st = max(1, 400000 // u.size)
        for a in range(0, len(J), st):
            t = T[J[a:a + st]]; P = t[:, None, 0] + u * (t[:, None, 1] - t[:, None, 0]) + v * (t[:, None, 2] - t[:, None, 0])
            c = np.floor(P / D).astype(np.int32).reshape(-1, 3); ut.append(np.unique(np.column_stack([c, np.repeat(I[J[a:a + st]], u.size).astype(np.int32)]), axis=0))
    return np.unique(np.concatenate(ut), axis=0)


def en(h):
    from scipy.ndimage import distance_transform_edt as edt, label
    ut = []
    try:
        d = M.hus(h); T, I = M.varld(h); ok = np.isfinite(T).all((1, 2)); T, I = T[ok].astype(np.float32), I[ok]; C = rutor(T, I); lo, hi = T.min(1), T.max(1); br = {}
        nm = [M.namn(x) for x in d]; ej = np.array([any(e in n for e in EJ) for n in nm]); C = C[~ej[C[:, 3]]]
        for i in np.unique(I):
            q = I == i; br[i] = (lo[q].min(0), hi[q].max(0))
        N = int(2 * (F + 1) / D); yy, xx = np.mgrid[:N, :N]; nara = np.hypot(yy - N / 2, xx - N / 2) * D < F
        for i, (a, b) in br.items():
            s = b - a
            if ej[i] or not .04 < s[1] < .75 or max(s[0], s[2]) > .9 or np.abs(d[i]["t"]).sum() < .01: continue
            c = (a + b) / 2; o = np.floor(c / D).astype(int); g = int(np.floor((a[1] + .01) / D))
            K = C[(np.abs(C[:, 0] - o[0]) < N // 2) & (np.abs(C[:, 2] - o[2]) < N // 2) & (C[:, 1] >= g - 3) & (C[:, 1] < g + 36)]
            f = K[(np.abs(K[:, 0] - o[0]) < 2) & (np.abs(K[:, 2] - o[2]) < 2) & (K[:, 3] != i)]
            if not (np.abs(f[:, 1] - g) <= 1).any(): continue                    # står inte på något
            gol = np.zeros((N, N), bool); q = K[(K[:, 1] <= g + 1) & (K[:, 3] != i)]; gol[q[:, 0] - o[0] + N // 2, q[:, 2] - o[2] + N // 2] = True
            if gol[N // 2 - 25:N // 2 + 25, N // 2 - 25:N // 2 + 25].mean() < .3: continue           # på en hylla eller ett bord
            G = [np.zeros((N, N), bool) for _ in range(2)]; K = K[K[:, 1] >= g + 2]
            for e in (0, 1):
                q = K[(K[:, 3] == i) == bool(e)]; G[e][q[:, 0] - o[0] + N // 2, q[:, 2] - o[2] + N // 2] = True
            G[0] |= ~gol; fri = [(edt(~q) * D > R) & nara for q in (G[0], G[0] | G[1])]
            L, n0 = label(fri[0]); bryts = 0.
            for k in range(1, n0 + 1):
                z = L == k
                if z.sum() * D * D < .3: continue
                L2, n2 = label(z & fri[1]); y = sorted((np.sum(L2 == j) * D * D for j in range(1, n2 + 1)), reverse=True)
                if len(y) > 1: bryts = max(bryts, sum(y[1:]))
                elif not y: bryts = max(bryts, z.sum() * D * D)
            if bryts > .10: ut.append((bryts, f"{nm[i]} vid {np.round(c, 2).tolist()} {np.round(s, 2).tolist()}: skiljer av {bryts:.2f} m2"))
    except Exception as e:
        ut.append((9, repr(e)[:160]))
    return h, sorted(ut, reverse=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); L = sys.argv[1].split(",") if len(sys.argv) > 1 else sorted(set(M.P.HUS + M.EXTRA))
    with ProcessPoolExecutor(3) as ex:
        for q in as_completed([ex.submit(en, h) for h in L]):
            h, r = q.result(); print("#", h, len(r))
            for _, t in r: print("   ", t, flush=True)
