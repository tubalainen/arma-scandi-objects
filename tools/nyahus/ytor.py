"""python tools\nyahus\ytor.py <npz> [minsta area]   Husets stora plan: axel, läge, riktning, utsträckning, material. Underlag för klädsel och möblering."""
import collections, json, sys
import numpy as np
d = np.load(sys.argv[1]); P, F, M = d["P"], d["F"], d["M"]; mats = json.loads(str(d["mats"])); mn = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n, axis=1) / 2; n = n / np.maximum(A, 1e-9)[:, None] / 2; G = collections.defaultdict(list)
for i in np.where(A > 1e-5)[0]:
    a = int(np.argmax(abs(n[i])))
    if abs(n[i][a]) > .995: G[a, round(float(T[i][:, a].mean()), 2), int(np.sign(n[i][a])), int(M[i])].append(i)
    else: G["lut", tuple(np.round(n[i], 1).tolist()), 0, int(M[i])].append(i)
for (a, c, s, m), ix in sorted(G.items(), key=lambda q: (str(q[0][0]), str(q[0][1]))):
    ar = A[ix].sum()
    if ar < mn: continue
    q = T[ix].reshape(-1, 3); lo, hi = q.min(0), q.max(0); print("xyz"[a] if a != "lut" else "lut", c, "+-"[s < 0] if s else "", f"area {ar:.1f}", " ".join(f"{'xyz'[k]} {lo[k]:.2f}..{hi[k]:.2f}" for k in range(3) if k != a), mats[m][0][:32] if m < len(mats) else m)
