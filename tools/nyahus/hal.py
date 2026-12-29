r"""python tools\nyahus\hal.py <npz> <axel x|z> <läge> <riktning +|-> [tol] [materialdel]   Öppningar i en vägg: rastrerar ytorna i planet (2 cm) och skriver tomma rektanglar (a0 a1 y0 y1)."""
import json, sys
import numpy as np
from scipy import ndimage as nd
d = np.load(sys.argv[1]); P, F, M = d["P"], d["F"], d["M"]; mats = json.loads(str(d["mats"])); ax = "xyz".index(sys.argv[2]); c = float(sys.argv[3]); s = 1 if sys.argv[4] == "+" else -1; tol = float(sys.argv[5]) if len(sys.argv) > 5 else .06; mk = sys.argv[6] if len(sys.argv) > 6 else ""
T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
q = (abs(n[:, ax]) > .97) & (np.sign(n[:, ax]) == s) & (abs(T[:, :, ax] - c).max(1) < tol) & np.array([mk.lower() in mats[m][0].lower() for m in M]); b = 2 - ax; T = T[q][:, :, [b, 1]]
S = .02; lo = T.reshape(-1, 2).min(0); hi = T.reshape(-1, 2).max(0); N = np.ceil((hi - lo) / S).astype(int); G = np.zeros(N, bool)
for t in T:
    i0, i1 = np.floor((t.min(0) - lo) / S).astype(int), np.ceil((t.max(0) - lo) / S).astype(int) + 1; X, Y = np.meshgrid(np.arange(max(i0[0], 0), min(i1[0], N[0])), np.arange(max(i0[1], 0), min(i1[1], N[1])), indexing="ij"); p = np.stack([X, Y], -1) * S + lo + S / 2; e = []
    for k in range(3):
        a, w = t[k], t[(k + 1) % 3] - t[k]; e.append(w[0] * (p[..., 1] - a[1]) - w[1] * (p[..., 0] - a[0]))
    e = np.stack(e); G[X, Y] |= (e >= -1e-6).all(0) | (e <= 1e-6).all(0)
print("vägg", "zyx"[ax] if ax != 1 else "", (lo).round(2), hi.round(2)); L, k = nd.label(~G)
for i, sl in enumerate(nd.find_objects(L)):
    a = (L[sl] == i + 1).sum() * S * S
    if a > .1: print(f"  hål {lo[0] + sl[0].start * S:.2f} {lo[0] + sl[0].stop * S:.2f}  y {lo[1] + sl[1].start * S:.2f} {lo[1] + sl[1].stop * S:.2f}  yta {a:.2f} fyllt {a / ((sl[0].stop - sl[0].start) * (sl[1].stop - sl[1].start) * S * S):.2f}")
