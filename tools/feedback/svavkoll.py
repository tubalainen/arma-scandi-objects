r"""Letar efter väggbitar som svävar i ruinmodellerna (.xob), utan Workbench.

En bit räknas som buren när den står på något (minst 5 x 5 cm) eller sitter fast i sidan på något buret (minst 10 cm högt).
Kontakt i bara en kant eller ett hörn räknas inte: så såg de svävande bitarna i stationens ruin ut (ärende 80).

    python tools\feedback\svavkoll.py [fil.xob ...]        (utan filer: alla *_Ruin*.xob i modden)
"""
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import xobgeo
ROOT = Path(__file__).resolve().parents[2]; E = .02


def bitar(b):
    G = xobgeo.geo(b, 0); T = np.concatenate([p[t] for _, p, t in G]); par = list(range(len(T))); d = {}
    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]; i = par[i]
        return i
    for i, t in enumerate(np.round(T * 500).astype(int)):
        for v in t:
            j = d.setdefault(tuple(v), i); par[f(i)] = f(j)
    C = defaultdict(list)
    for i in range(len(T)):
        C[f(i)].append(i)
    P = [T[c].reshape(-1, 3) for c in C.values()]
    return np.array([p.min(0) for p in P]), np.array([p.max(0) for p in P])


def svavar(b):
    """[(lägsta hörn, högsta hörn)] för det som inte bärs av något som når marken"""
    lo, hi = bitar(b); ok = lo[:, 1] < .35; ko = list(np.flatnonzero(ok))
    while ko:
        j = ko.pop(); o = np.minimum(hi, hi[j]) - np.maximum(lo, lo[j])       # överlapp per axel
        pa = (o[:, 0] > .05) & (o[:, 2] > .05) & (o[:, 1] > -E)
        sid = (o[:, 1] > .1) & ((o[:, 0] > -E) & (o[:, 2] > .05) | (o[:, 2] > -E) & (o[:, 0] > .05))
        ny = np.flatnonzero((pa | sid) & ~ok); ok[ny] = True; ko += list(ny)
    return [(lo[i], hi[i]) for i in np.flatnonzero(~ok)]


if __name__ == "__main__":
    for f in [Path(a) for a in sys.argv[1:]] or sorted((ROOT / "mod").rglob("*_Ruin*.xob")):
        try:
            S = svavar(f.read_bytes())
        except Exception as e:
            print(f"{f.name}: kan inte läsas ({e})"[:120]); continue
        S = [s for s in S if (s[1] - s[0]).max() > .15]
        print(f"{f.name}: {len(S)} svävar", *[f"\n   {a.round(2).tolist()} till {b.round(2).tolist()}" for a, b in S[:12]])
