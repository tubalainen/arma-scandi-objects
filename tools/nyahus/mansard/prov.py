r"""python tools\nyahus\mansard\prov.py   Mäter möbleringen: krockar mellan saker, saker i väggar, dörrar och trappa, och fri väg (0,5 m bred) till alla rum."""
import glob, json, math, os, re, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
H = Path(__file__).resolve().parent; W = H.parents[2] / ".tmp/nyahus"; sys.path.insert(0, str(H)); sys.stdout.reconfigure(encoding="utf-8")
import plan as P
INFO = {}
for f in sorted([*glob.glob(str(W / "fbx/info*.json")), *glob.glob("Q:/Claude/skandinaviska objekt/.tmp/forskola/fbx/*.json")], key=os.path.getmtime):
    d = json.loads(Path(f).read_text()); INFO.update({k: v["bounds"] for k, v in d.items() if isinstance(v, dict) and "bounds" in v})
PY = json.loads((W / "pynt.json").read_text()); MJUK = ("Trasmatta", "Matta_", "Gardin", "Golvlek")


def lada(n, x, y, z, yaw):
    if n.endswith(".et"):
        Q = [np.load(o["npz"])["P"] @ np.array(o["R"]).T + o["p"] for o in PY.get(n, []) if o.get("npz")]
        if not Q: return None
        Q = np.vstack(Q); lo, hi = Q.min(0), Q.max(0)
    else:
        k = n if n.split("_")[0] in ("Bst", "Fsk", "Sta", "Nat", "Fyr", "Verk") else "Man_" + n; b = INFO.get(k) or INFO.get(k.replace("Fsk_", ""))
        if not b or k.startswith("Man_"): return None                    # våra gardiner och plafonder sitter i fönster och tak
        lo, hi = np.array(b[:3]), np.array(b[3:])
    a = math.radians(yaw); c, s = math.cos(a), math.sin(a); X = [(u * c + w * s, -u * s + w * c) for u in (lo[0], hi[0]) for w in (lo[2], hi[2])]; X = np.array(X)
    return np.array((x + X[:, 0].min(), y + lo[1], z + X[:, 1].min())), np.array((x + X[:, 0].max(), y + hi[1], z + X[:, 1].max()))


S, fel = [], 0
for n, *p in [*P.INNE, *P.PYNT]:
    b = lada(n, *p)
    if b is None:
        if not n.startswith(("Gardin", "Plafond")): print("utan mått:", n)
        continue
    S.append((n.split("/")[-1], *b))
RUM = {k: v for k, v in P.RUM.items()}
for n, lo, hi in S:                                                        # står den inne i sitt rum?
    m = (lo + hi) / 2; m[0] = min(max(m[0], -P.IX), P.IX); m[2] = min(max(m[2], -P.IZ), P.IZ); r = next((k for k, v in RUM.items() if v[0] <= m[0] <= v[1] and v[2] <= m[2] <= v[3] and v[4] - .1 <= m[1] <= v[5]), None)
    if r is None: print("UTANFÖR RUM", n, m.round(2)); fel += 1; continue
    v = RUM[r]; ut = max(v[0] - lo[0], hi[0] - v[1], v[2] - lo[2], hi[2] - v[3], v[4] - lo[1], hi[1] - v[5])
    if ut > (.25 if any(q in n for q in ("Pelargon", "Saintpaulia", "lilja")) else .09 if "Sink" in n or "Faucet" in n else .045): print(f"I VÄGG {n} {r} {ut:.2f}"); fel += 1
for i, (a, l0, h0) in enumerate(S):
    for b, l1, h1 in S[i + 1:]:
        if any(q in a or q in b for q in MJUK): continue
        d = np.minimum(h0, h1) - np.maximum(l0, l1)
        if d.min() > .03 and not {"Sta_Sang_B Fsk_Nalle", "Sta_Sang_A Fsk_Ampellilja_01", "Desk_01_short.et ChairOffice_01.et"} & {f"{a} {b}"}: print(f"KROCK? {a} / {b}  {d.round(2)}"); fel += 1
O = [(ax, c, m, y, P.IB, P.IH) for ax, c, m, y in P.IN] + [("z" if r in "ns" else "x", {"n": P.NZ, "s": -P.NZ, "o": P.BX, "v": -P.BX}[r], c, y, P.DB, P.DH) for r, c, y, s in P.UT if s in "db"]
for ax, c, m, y, w, h in O:                                                # dörröppningen och 0,75 m på var sida
    lo, hi = ((c - .75, y + .05, m - w / 2 + .05), (c + .75, y + h, m + w / 2 - .05)) if ax == "x" else ((m - w / 2 + .05, y + .05, c - .75), (m + w / 2 - .05, y + h, c + .75))
    for n, l0, h0 in S:
        d = np.minimum(h0, hi) - np.maximum(l0, lo)
        if d.min() > .03 and not any(q in n for q in MJUK): print(f"FÖR DÖRR {n} vid {ax}{c:.2f}/{m:.2f} {d.round(2)}"); fel += 1
ST = .05
for y0, start in ((P.F0, (0, 3.5)), (P.F1, (.5, -1.8))):                    # framkomlighet: golvet minus möbler och väggar, krympt med 0,25 m
    X, Z = np.meshgrid(np.arange(-5.4, 5.4, ST), np.arange(-4.2, 4.2, ST), indexing="ij"); fri = np.zeros(X.shape, bool)
    for k, v in RUM.items():
        if v[4] == y0: fri |= (X > v[0]) & (X < v[1]) & (Z > v[2]) & (Z < v[3])
    for ax, c, m, y, w, h in O[:len(P.IN)]:
        if y == y0: u, q = (X, Z) if ax == "x" else (Z, X); fri |= (abs(u - c) < .12) & (abs(q - m) < w / 2 - .02)
    T = P.TR; fri &= ~((X > T["x0"] - .1) & (X < T["x1"] + .05) & (Z > T["z1"]) & (Z < (T["z0"] if y0 == P.F0 else T["hal"])))
    for n, l0, h0 in S:
        if h0[1] > y0 + .12 and l0[1] < y0 + 1.7: fri &= ~((X > l0[0]) & (X < h0[0]) & (Z > l0[2]) & (Z < h0[2]))
    for n, v in (("mur", (1.37, 2.07, .10, .82)),): fri &= ~((X > v[0]) & (X < v[1]) & (Z > v[2]) & (Z < v[3]))
    K = nd.binary_erosion(fri, nd.generate_binary_structure(2, 1), 5); L, _ = nd.label(K); i = tuple(int(round((a + b) / ST)) for a, b in zip(start, (5.4, 4.2))); s = L[i]
    for k, v in RUM.items():
        if v[4] == y0: q = (X > v[0]) & (X < v[1]) & (Z > v[2]) & (Z < v[3]); ok = s and (L[q] == s).sum() * ST * ST; print(f"  {k}: {ok:.1f} m2 nåbart"); fel += ok < .5
print("PROV", "FEL" if fel else "OK", fel, len(S), "saker")
