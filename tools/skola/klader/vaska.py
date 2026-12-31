r"""Mönsterdelar till skolans väskor, samma filformat som monster.py: fram- och ryggstycke, kil runt om, ytterficka och axelremmar. Sömmarna delar punkter.
    python tools\skola\klader\vaska.py <utmapp>
Del i UV: 0 fram, 1 rygg, 3 kil, 4 ficka fram, 5 fickans kil, 6 och 7 remmar (längs, tvärs)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
from matplotlib.path import Path as Stig
STEG = .0095
VASKA = {"Ryggsack": dict(b=.150, h=.41, d=.135, rt=.115, rb=.045, fb=.118, fz=(-.385, -.185), fd=.042, frt=.05, sma=1.0), "Ryggsack2": dict(b=.142, h=.39, d=.120, rt=.075, rb=.035, fb=.120, fz=(-.370, -.215), fd=.034, frt=.03, sma=1.0)}


def ram(b, z0, z1, rt, rb, steg=STEG):
    """Rundad rektangel, jämna steg, börjar mitt i överkanten och går medurs sett framifrån."""
    P = [(0, z1)]
    for cx, cz, r, a0 in ((b - rt, z1 - rt, rt, 90), (b - rb, z0 + rb, rb, 0), (-b + rb, z0 + rb, rb, -90), (-b + rt, z1 - rt, rt, -180)): P += [(cx + r * np.cos(np.radians(a)), cz + r * np.sin(np.radians(a))) for a in np.linspace(a0, a0 - 90, 10)]
    P = np.array(P + [(0, z1)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = 2 * round(s[-1] / steg / 2); t = np.linspace(0, s[-1], n + 1)[:-1]; return np.stack([np.interp(t, s, P[:, k]) for k in (0, 1)], 1), s[-1]


def gor(p, rnd):
    V, T, UV = [], [], []; G = {}

    def in_(q): V.append(tuple(q)); return len(V) - 1
    def yta(H, hid, y, d, vand, extra=None, buk=0., hal=None):
        """Trianglad yta med givna kantpunkter och ev. inre ring."""
        m = Stig(np.vstack([H, H[:1]])); lo, hi = H.min(0), H.max(0); g = np.array([(x + (STEG / 2 if j % 2 else 0), z) for j, z in enumerate(np.arange(lo[1], hi[1], STEG * .866)) for x in np.arange(lo[0], hi[0], STEG)]); g += rnd.uniform(-.001, .001, g.shape); K = H if extra is None else np.vstack([H, extra[0]])
        g = g[m.contains_points(g) & (np.sqrt(((g[:, None] - K[None]) ** 2).sum(-1)).min(1) > STEG * .62)]; dk = np.sqrt(((g[:, None] - H[None]) ** 2).sum(-1)).min(1); ids = list(hid) + ([] if extra is None else list(extra[1])) + [in_((x, y + buk * min(1, q / .06) ** .5, z)) for (x, z), q in zip(g, dk)]; Q = np.vstack([K, g]); t = Delaunay(Q).simplices; t = t[m.contains_points(Q[t].mean(1))]
        e, f = Q[t[:, 1]] - Q[t[:, 0]], Q[t[:, 2]] - Q[t[:, 0]]; ar = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; t, ar = t[np.abs(ar) > 1e-8], ar[np.abs(ar) > 1e-8]; t = np.where(((ar > 0) == vand)[:, None], t[:, ::-1], t)      # framsidan mot +y
        for q in t: T.append([ids[k] for k in q]); UV.append([(Q[k][0], Q[k][1], d) for k in q])
    def kil(H, a, b, L, dj, d):
        """Remsa mellan två ringar."""
        n, rad = len(H), max(2, round(dj / STEG)); R = [a]
        A, B = np.array([V[i] for i in a]), np.array([V[i] for i in b])
        for r in range(1, rad): R.append([in_(q) for q in A + (B - A) * r / rad])
        R.append(b)
        for r in range(rad):
            for k in range(n):
                j = (k + 1) % n; u0, u1, v0, v1 = k / n * L, (k + 1) / n * L, r / rad * dj, (r + 1) / rad * dj; T.extend([[R[r][k], R[r][j], R[r + 1][j]], [R[r][k], R[r + 1][j], R[r + 1][k]]]); UV.extend([[(u0, v0, d), (u1, v0, d), (u1, v1, d)], [(u0, v0, d), (u1, v1, d), (u0, v1, d)]])
    H, L = ram(p["b"], -p["h"], 0, p["rt"], p["rb"]); y0, y1 = .02, .02 + p["d"]; bak, fram = [in_((x, y0, z)) for x, z in H], [in_((x, y1, z)) for x, z in H]
    F, Lf = ram(p["fb"], *p["fz"], p["frt"], .03); fi, fy = [in_((x, y1 + .012, z)) for x, z in F], [in_((x, y1 + .012 + p["fd"], z)) for x, z in F]
    yta(H, bak, y0, 1, True, buk=-.004), yta(H, fram, y1, 0, False, (F, fi), .012), yta(F, fy, y1 + .012 + p["fd"], 4, False, buk=.010), kil(H, bak, fram, L, p["d"], 3), kil(F, fi, fy, Lf, p["fd"], 5)
    V0 = np.array(V); G["hank"] = [i for i in bak if abs(V0[i][0]) < .022 and V0[i][2] > -.001]
    for k, s in enumerate((-1, 1)):                                                            # vadderad axelrem som smalnar av till ett band
        S = np.array([(s * .050, .016, -.030), (s * .085, -.004, -.055), (s * .185, .010, -.15), (s * .205, .020, -.27), (s * .165, .018, -.365), (s * (p["b"] - .02), .020, -p["h"] + .045)]); t = np.linspace(0, 1, 60); u = np.linspace(0, 1, len(S)); from_ = [np.interp(t, u, S[:, j]) for j in range(3)]; C = np.stack(from_, 1)
        for _ in range(12): C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        dd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = round(dd[-1] / STEG); t = np.linspace(0, dd[-1], n + 1); C = np.stack([np.interp(t, dd, C[:, j]) for j in range(3)], 1); tg = np.gradient(C, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; sid = np.cross(tg, [0, 1, 0]); sid /= np.linalg.norm(sid, axis=1)[:, None]; br = np.where(t < dd[-1] * .62, .031, .012); br = np.convolve(np.pad(br, 3, "edge"), np.ones(7) / 7, "valid"); Rg = []
        for i in range(n + 1): nn = np.cross(sid[i], tg[i]); tj = .006 if t[i] < dd[-1] * .62 else .0012; Rg.append([in_(C[i] + sid[i] * br[i] * a + nn * tj * b) for a, b in ((-1, 0), (-.6, 1), (0, 1), (.6, 1), (1, 0), (.6, -1), (0, -1), (-.6, -1))])
        for i in range(n):
            for j in range(8): q = (j + 1) % 8; a, b = (j / 8, (j + 1) / 8); T.extend([[Rg[i][j], Rg[i + 1][q], Rg[i][q]], [Rg[i][j], Rg[i + 1][j], Rg[i + 1][q]]]); UV.extend([[(t[i], a, 6 + k), (t[i + 1], b, 6 + k), (t[i], b, 6 + k)], [(t[i], a, 6 + k), (t[i + 1], a, 6 + k), (t[i + 1], b, 6 + k)]])
        G["hank"] += Rg[0]; G.setdefault("remfast", []).append([Rg[-1], int(np.argmin(np.linalg.norm(np.array([V[i] for i in bak]) - C[-1], axis=1)))])
    G["remfast"] = [[a, bak[b]] for a, b in G["remfast"]]; return np.array(V), np.array(T), np.array(UV), G


KUDDE = {"Pennfodral": dict(b=.112, h=.088, r=.016, hang="golv", tj=.012), "Gympapase": dict(b=.155, h=.42, r=.03, hang="pase", tj=.05)}


def kudde(p, rnd):
    """Två stycken sydda runt om: pennfodral (ligger, z är höjden) och gympapåse (hänger i sitt snöre, rynkad upptill)."""
    H, L = ram(p["b"], -p["h"], 0, p["r"], p["r"], .006 if p["hang"] == "golv" else STEG); st = .006 if p["hang"] == "golv" else STEG; V = [(x, .03, z) for x, z in H]; T, UV = [], []; m = Stig(np.vstack([H, H[:1]]))
    for d in (0, 1):
        lo, hi = H.min(0), H.max(0); g = np.array([(x + (st / 2 if j % 2 else 0), z) for j, z in enumerate(np.arange(lo[1], hi[1], st * .866)) for x in np.arange(lo[0], hi[0], st)]) + 0; g += rnd.uniform(-.0008, .0008, g.shape); dk = np.sqrt(((g[:, None] - H[None]) ** 2).sum(-1)).min(1); v = m.contains_points(g) & (dk > st * .62); g, dk = g[v], dk[v]; ids = list(range(len(H))) + list(range(len(V), len(V) + len(g))); V += [(x, .03 + (1 - 2 * d) * p["tj"] * min(1, q / .03) ** .5, z) for (x, z), q in zip(g, dk)]; Q = np.vstack([H, g]); t = Delaunay(Q).simplices; t = t[m.contains_points(Q[t].mean(1))]; e, f = Q[t[:, 1]] - Q[t[:, 0]], Q[t[:, 2]] - Q[t[:, 0]]; ar = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; t, ar = t[np.abs(ar) > 1e-9], ar[np.abs(ar) > 1e-9]; t = np.where(((ar > 0) == (d == 0))[:, None], t[:, ::-1], t)
        for q in t: T.append([ids[k] for k in q]); UV.append([(Q[k][0], Q[k][1], d) for k in q])
    V = np.array(V); G = {"hank": []}
    if p["hang"] == "golv": V = np.stack([V[:, 0], V[:, 2], V[:, 1]], 1); T = [q[::-1] for q in T]; UV = [u[::-1] for u in UV]
    else:                                                                                      # snörningen: överkanten hopdragen till ett knippe
        v = np.clip(1 + V[:, 2] / .10, 0, 1); V[:, 0] *= 1 - .80 * v ** 1.5; V[:, 1] = .03 + (V[:, 1] - .03) + .016 * v * np.sin(np.arange(len(V)) * 2.4); V[:, 1] = np.maximum(V[:, 1], .014); G["hank"] = [int(i) for i in np.where(V[:, 2] > -.012)[0]]
    return V, np.array(T), np.array(UV), G


if __name__ == "__main__":
    ut = Path(sys.argv[1])
    for i, (n, p) in enumerate(VASKA.items()): V, T, UV, G = gor(p, np.random.default_rng(70 + i)); np.savez(ut / f"{n}.npz", V=V, T=T, UV=UV, G=json.dumps(G), p=json.dumps({**p, "hang": "vaska", "luva": 0})); print(n, len(V), len(T), "hank", len(G["hank"]))
    for i, (n, p) in enumerate(KUDDE.items()): V, T, UV, G = kudde(p, np.random.default_rng(80 + i)); np.savez(ut / f"{n}.npz", V=V, T=T, UV=UV, G=json.dumps(G), p=json.dumps({**p, "luva": 0})); print(n, len(V), len(T), "hank", len(G["hank"]))
